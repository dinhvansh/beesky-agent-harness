"""Read-only source layout analysis. Policies live outside the target repository."""
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
from collections import defaultdict

PROFILES = {
    'feature': ('features','shared','app'),
    'fsd': ('app','pages','widgets','features','entities','shared'),
    'clean': ('presentation','application','domain','infrastructure'),
    'modular': ('modules','shared','app'),
    'hexagonal': ('domain','application','ports','adapters'),
    'layered': ('controllers','services','repositories','models'),
}
SEGMENTS = {'feature':('api','components','hooks','services','types','schemas','tests'),
            'fsd':('ui','model','api','lib'),
            'modular':('domain','application','infrastructure','presentation','tests')}
CODE = set('.js .jsx .ts .tsx .mjs .cjs .py .cs .go .java .kt .rs .php .vue .svelte .rb'.split())
JS = ('.js','.jsx','.ts','.tsx','.mjs','.cjs')
IGNORE = {'node_modules','dist','build','target','vendor','.next','.venv','__pycache__'}
ENTRY = {'main','app','index','__init__','program','startup','server','middleware','instrumentation','proxy'}
LIMIT = 500


def git(*args):
    return subprocess.check_output(['git',*args],stderr=subprocess.PIPE,timeout=30).decode('utf8')


def safe(path):
    if not isinstance(path,str) or not path or path.startswith('/') or '\\' in path:
        raise ValueError('Use a relative source path')
    if any(x in ('','.','..','.git') or ':' in x or not x.isprintable() for x in path.split('/')):
        raise ValueError('Unsafe source path')
    return path


def inventory():
    try:
        head=git('rev-parse','--verify','HEAD^{commit}').strip()
    except subprocess.CalledProcessError:
        ref=git('symbolic-ref','HEAD').strip()
        if subprocess.run(['git','show-ref','--verify','--quiet',ref]).returncode==1:
            return None,{}
        raise
    blobs={}
    for entry in git('ls-tree','-rz',head).split('\0'):
        if entry:
            meta,name=entry.split('\t',1)
            mode,kind,oid=meta.split()
            if kind=='blob' and not set(name.split('/')) & IGNORE:
                blobs[name]=(mode,oid)
    return head,blobs


def roots(files):
    known=('frontend/src','backend/src','client/src','server/src','src')
    return [d for d in known if any(p.startswith(d+'/') for p in files)]


def detect(files):
    dirs={p.split('/')[0] for p in files if '/' in p}
    matches=[]
    if {'features','entities','shared'} <= dirs:
        matches.append('fsd')
    elif 'features' in dirs:
        matches.append('feature')
    if 'modules' in dirs:
        matches.append('modular')
    for name in ('clean','hexagonal','layered'):
        if len(set(PROFILES[name]) & dirs)>=3:
            matches.append(name)
    return matches


def suggestions(profile, feature, files):
    if not re.fullmatch('[A-Za-z0-9_][A-Za-z0-9_-]{0,79}',feature):
        raise ValueError('Invalid feature name')
    if profile not in SEGMENTS:
        return [f'{layer}/{feature}/' for layer in PROFILES[profile]]
    group='modules' if profile=='modular' else 'features'
    entries=[p.split('/') for p in files if p.startswith(group+'/')]
    def segments(rows):
        return sorted({parts[2] for parts in rows if len(parts)>=4})
    choices=segments([parts for parts in entries if parts[1]==feature]) or segments(entries)
    return [f'{group}/{feature}/{part}/' for part in choices or SEGMENTS[profile]]


def placement(profile, path):
    parts=path.split('/')
    name=PurePosixPath(path)
    if name.suffix.lower() not in CODE:
        return []
    if len(parts)==1:
        if (name.stem.lower() in ENTRY or name.name.endswith('.d.ts') or
                name.stem.endswith(('.test','.spec','.config'))):
            return []
        return ['loose source file']
    if parts[0] not in (*PROFILES[profile],'tests','test','__tests__'):
        return ['unknown top-level directory']
    if ((profile in ('fsd','feature') and parts[0]=='features') or
            (profile=='modular' and parts[0]=='modules')):
        if len(parts)<3:
            return ['missing module directory']
        if profile=='feature' and name.suffix in JS:
            role=next((folder for tag,folder in (('.api','api'),('.service','services'),
                      ('.schema','schemas')) if name.stem.endswith(tag)),None)
            if re.fullmatch(r'use[A-Z].*',name.stem):
                role='hooks'
            if role and role not in parts[2:-1]:
                return ['expected '+role+'/']
    return []


def imports(path, text):
    if path.endswith(JS):
        for m in re.finditer(r"""\b(?:from\s*|import\s*(?:\(\s*)?|require\s*\(\s*)["']([^"']+)["']""",text):
            module=m[1]
            if module.startswith('@/'):
                yield module[2:]
            elif module.startswith('.'):
                yield posixpath.normpath(posixpath.join(posixpath.dirname(path),module))
    elif path.endswith('.py'):
        for n in ast.walk(ast.parse(text)):
            if isinstance(n,ast.Import):
                for item in n.names:
                    yield item.name.replace('.','/')
            elif isinstance(n,ast.ImportFrom):
                base=path.split('/')[:-n.level] if n.level else []
                if n.module:
                    base+=n.module.split('.')
                    yield '/'.join(base)
                for item in n.names:
                    yield '/'.join(base+[item.name])


def edges(path, text, files):
    exts=('.py',) if path.endswith('.py') else JS
    for ref in imports(path,text):
        candidates=[ref]+[ref+ext for ext in exts]+[ref+'/index'+ext for ext in exts]+[ref+'/__init__.py']
        for target in candidates:
            if target in files:
                if target!=path:
                    yield target
                break


def forbidden(profile, src, dst):
    a,b=src.split('/'),dst.split('/')
    first,last=a[0],b[0]
    order=PROFILES[profile]
    if first not in order or last not in order:
        return False
    if profile in ('feature','modular'):
        return (first=='shared' and last!='shared') or (first==last==order[0] and a[1]!=b[1])
    if profile=='fsd':
        return order.index(first)>order.index(last) or (first==last and first not in ('shared','app') and a[1]!=b[1])
    if profile=='layered':
        return order.index(first)>order.index(last)
    if first=='domain':
        return last!='domain'
    if first=='application':
        return last in ('presentation','infrastructure','adapters')
    return (first,last) in {('ports','adapters'),('infrastructure','presentation')}


def sources(files):
    with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as proc:
        for path,(mode,oid) in files.items():
            if PurePosixPath(path).suffix.lower() not in CODE:
                continue
            if mode not in ('100644','100755'):
                raise ValueError('Unsupported source link')
            proc.stdin.write(oid.encode()+b'\n')
            proc.stdin.flush()
            actual,kind,size=proc.stdout.readline().split()
            if actual.decode()!=oid or kind!=b'blob' or int(size)>4*1024*1024:
                raise ValueError('Invalid or oversized source')
            data=proc.stdout.read(int(size))
            if proc.stdout.read(1)!=b'\n':
                raise ValueError('Incomplete source')
            yield path,data.decode('utf-8-sig')
    if proc.returncode:
        raise ValueError('Git read failed')


def components(graph):
    """Iterative Kosaraju traversal for deep dependency graphs."""
    reverse=defaultdict(set)
    seen=set()
    order=[]
    for node,targets in graph.items():
        for target in targets:
            reverse[target].add(node)
        stack=[(node,False)]
        while stack:
            current,done=stack.pop()
            if done:
                order.append(current)
            elif current not in seen:
                seen.add(current)
                stack.append((current,True))
                stack.extend((n,False) for n in sorted(graph.get(current,())))
    while order:
        root=order.pop()
        if root not in seen:
            continue
        group=set()
        todo=[root]
        while todo:
            node=todo.pop()
            if node in seen:
                seen.remove(node)
                group.add(node)
                todo.extend(reverse[node])
        yield group


def analyze(profile,files,changed,limit=LIMIT):
    errors,warnings=[],[]
    graph={}
    hashes=defaultdict(list)
    for path,text in sources(files):
        lines=len(text.splitlines())
        if path in changed:
            errors.extend(f'{path} · {e}' for e in placement(profile,path))
            if lines>limit:
                warnings.append(f'{path} · {lines} lines')
        if lines>=10:
            hashes[hashlib.sha256(text.encode()).digest()].append(path)
        graph[path]=set(edges(path,text,files))
        for target in sorted(graph[path]):
            if path in changed and forbidden(profile,path,target):
                errors.append(f'{path} -> {target} · forbidden layer or slice')
    for group in hashes.values():
        if len(group)>1 and changed.intersection(group):
            warnings.append('duplicate · '+', '.join(group))
    for component in components(graph):
        if len(component)>1 and changed.intersection(component):
            errors.append('cycle · '+', '.join(sorted(component)))
    return errors,warnings


def subset(blobs,root):
    prefix='' if root=='.' else safe(root)+'/'
    return prefix,{name[len(prefix):]:v for name,v in blobs.items() if name.startswith(prefix)}


def policies(path):
    if path.is_symlink():
        raise ValueError('Unexpected layout policy symlink')
    if not path.exists():
        return {}
    data=json.loads(path.read_text(encoding='utf8'))
    if not isinstance(data,dict) or not data:
        raise ValueError('Invalid layout policy')
    for root,rule in data.items():
        if root!='.':
            safe(root)
        if (not isinstance(rule,dict) or rule.get('profile') not in PROFILES
                or type(rule.get('limit')) is not int or rule['limit']<1):
            raise ValueError('Invalid layout rule')
    return data


def enforce(paths):
    value=os.getenv('BEESKY_LAYOUT')
    if not value:
        return [],[]
    rules=policies(Path(value))
    if not rules:
        raise ValueError('Missing layout policy')
    _,blobs=inventory()
    errors,warnings=[],[]
    for root,rule in rules.items():
        prefix,files=subset(blobs,root)
        scope={name[len(prefix):] for name in paths if name.startswith(prefix)}
        if scope:
            issues,notes=analyze(rule['profile'],files,scope,rule['limit'])
            errors.extend(f'{root} · {i}' for i in issues)
            warnings.extend(f'{root} · {n}' for n in notes)
    return errors,warnings


def arguments(commands):
    cmd=commands.add_parser('layout',help='Inspect committed layout and propose paths')
    cmd.add_argument('--root',help='Source root relative to Git root')
    cmd.add_argument('--feature',default='example')
    cmd.add_argument('--profile',choices=sorted(PROFILES))
    cmd.add_argument('--path',help='Check proposed source path relative to source root')
    cmd.add_argument('--limit',type=int)
    cmd.add_argument('--adopt',action='store_true',help='Enable chosen profile outside this clone')


def preview(args,policy):
    head,blobs=inventory()
    current=policies(policy)
    choices=sorted(set(roots(blobs))|set(current))
    if args.root is None and len(choices)>1:
        raise ValueError('Select --root: '+', '.join(choices))
    root=args.root if args.root is not None else (choices[0] if choices else '.')
    prefix,files=subset(blobs,root)
    detected=detect(files)
    active=current.get(root,{})
    profile=args.profile or active.get('profile') or (detected[0] if len(detected)==1 else None)
    limit=args.limit if args.limit is not None else active.get('limit',LIMIT)
    if limit<1:
        raise ValueError('Line limit must be positive')
    result=dict(head=head,root=root,detected=detected,active=current,profile=profile,limit=limit,
                directories=sorted({p.split('/')[0] for p in files if '/' in p}),
                dirty=bool(git('status','--porcelain')),issues=[],warnings=[])
    if not profile:
        if args.adopt or args.path is not None:
            raise ValueError('Select --profile explicitly')
        if detected:
            result['recommendations']=detected
        elif any(p.endswith(('.tsx','.jsx','.svelte','.vue')) for p in files) or root.startswith(('frontend','client')):
            result['recommendations']=['feature','fsd']
        elif root.startswith(('backend','server')) or any(p.endswith(('.py','.cs','.go','.java')) for p in files):
            result['recommendations']=['layered','clean','modular','hexagonal']
        else:
            result['recommendations']=list(PROFILES)
        result['status']='SELECT_PROFILE'
        return result
    result['suggestions']=[prefix+d for d in suggestions(profile,args.feature,files)]
    result['issues'],result['warnings']=analyze(profile,files,set(files),limit)
    if args.path is not None:
        path=safe(args.path)
        if PurePosixPath(path).suffix.lower() not in CODE:
            raise ValueError('Unsupported source file')
        result['proposed']={'path':prefix+path,'issues':placement(profile,path)}
    if args.adopt:
        if not args.profile or not args.root or args.path is not None:
            raise ValueError('Adopt only with explicit --profile and --root, without --path')
        if root in blobs or any(root.startswith(p+'/') for p in blobs):
            raise ValueError('Source root cannot be a file or link')
        if not files and root!='.' and any(PurePosixPath(p).suffix in CODE for p in blobs):
            raise ValueError('No tracked files under this root')
        rule=dict(profile=profile,limit=limit)
        for existing in current:
            if existing==root:
                if current[root]!=rule:
                    raise ValueError('Review the existing policy before changing it')
            elif (root=='.' or existing=='.' or root.startswith(existing+'/')
                  or existing.startswith(root+'/')):
                raise ValueError('Overlapping source roots')
        current[root]=rule
        result['policy_path']=str(policy)
    result['status']='ISSUES' if result['issues'] or result.get('proposed',{}).get('issues') else 'OK'
    return result
