"""Assess committed changes and independently reviewed, external recovery evidence."""
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

from core import git, require, valid
from security_gate import independent, unique

SOURCE = set('py js jsx ts tsx mjs cjs mts cts vue svelte cs java kt go php rb rs html'.split())
WRITE = re.compile(r'\b(?:writeFile(?:Sync|Async)?|appendFile(?:Sync)?|writeJson(?:Sync)?|'
                   r'outputJson(?:Sync)?|write_text|write_bytes|writeAll(?:Text|Bytes)(?:Async)?|'
                   r'file_put_contents|createWriteStream|Files\.write(?:String)?|File\.write|'
                   r'json\.dump|to_json|fopen|open)\s*\(', re.I)
BROWSER = re.compile(r'\b(?:localStorage|sessionStorage)\s*\.\s*setItem\s*\(')
DEPLOY = re.compile(r'\b(?:docker[- ]compose\b[^\n]*\bdown\b[^\n]*(?:-v\b|--volumes\b)|'
                    r'docker\s+volume\s+(?:rm|prune)\b|prisma\s+(?:migrate\s+reset|db\s+push\s+--force-reset)\b)',re.I)
CHECKS = ('db_commit','recreate_readback','write_failure','scheduled_backup',
          'backup_alert','isolated_restore')
OUTPUTS = {'export','fixture','configuration','log','cache','non_business'}


def python_writes(text):
    """Resolve multiline calls without importing project code."""
    for call in ast.walk(ast.parse(text)):
        if not isinstance(call,ast.Call):
            continue
        if isinstance(call.func,ast.Name):
            name=call.func.id
        elif isinstance(call.func,ast.Attribute):
            name=call.func.attr
        else:
            continue
        if name in ('write_text','write_bytes','dump','to_json'):
            yield call.lineno,'file-write'
        elif name=='open':
            index=0 if isinstance(call.func,ast.Attribute) and not (
                isinstance(call.func.value,ast.Name) and call.func.value.id in ('io','builtins','gzip','bz2','lzma')
            ) else 1
            mode=next((arg.value for arg in call.keywords if arg.arg=='mode'),
                      call.args[index] if len(call.args)>index else None)
            if mode is not None and (not isinstance(mode,ast.Constant)
                    or re.search('[wax+]',str(mode.value))):
                yield call.lineno,'file-write'


def signals(path, text):
    """Flag possible sinks for review. Never include source excerpts."""
    source = Path(path).suffix.lower()[1:] in SOURCE
    if path.endswith('.py'):
        yield from python_writes(text)
        source=False
    for n,line in enumerate(text.splitlines(),1):
        if source and BROWSER.search(line):
            yield n,'browser-write'
        if source:
            for match in WRITE.finditer(line):
                if match.group().lower().startswith('open') and re.search(
                        r'''[,'"]\s*['"]?[wax][bt+]*['"]''', line[match.end():]) is None:
                    continue
                yield n,'file-write'
                break
        if DEPLOY.search(line):
            yield n,'destructive-deploy'


def inspect_changes(head, paths):
    changes=set(paths)
    found=[]
    for entry in git('ls-tree','-rz',head).split('\0'):
        if not entry:
            continue
        meta, name=entry.split('\t',1)
        if name not in changes:
            continue
        mode,kind,oid=meta.split()
        path=Path(name)
        if path.suffix.lower()[1:] not in SOURCE.union({'sh','ps1','yaml','yml','bash','cmd','bat'}) and not path.name.lower().startswith(('dockerfile','makefile')):
            continue
        require(kind=='blob' and mode in ('100644','100755'),'unsupported source')
        require(int(git('cat-file','-s',oid))<=4*1024*1024,'large source')
        text=git('cat-file','blob',oid)
        require('\0' not in text,'binary source')
        for n,rule in sorted(set(signals(name,text))):
            key=hashlib.sha256(f'{name}\0{oid}\0{n}\0{rule}'.encode()).hexdigest()
            found.append(dict(key=key,path=name,line=n,rule=rule))
    return found


def evidence(path):
    require(not path.is_symlink() and path.is_file() and 0<path.stat().st_size<=2**20,'report')
    return path.read_bytes()


def assess(state, task, head, paths):
    issues=[]
    findings=[]
    try:
        findings=inspect_changes(head,paths)
        data=json.loads(evidence(state/'persistence.json'),object_pairs_hook=unique)
        require(data['id']==task['id'] and data['head']==head
                and type(data['schema']) is int and data['schema']==1,'binding')
        require(data['approved'] is True and independent(data['reviewer'],task['author'])
                and valid(data['reason']),'review')
        require(data['scope'] in ('database','stateless'),'scope')
        decisions=data['decisions']
        require(isinstance(decisions,dict),'decisions')
        for item in findings:
            decision=decisions.get(item['key'],{})
            allowed={'isolated_test'} if item['rule']=='destructive-deploy' else OUTPUTS
            if decision.get('purpose') not in allowed or not valid(decision.get('reason')):
                issues.append('Persistence · '+item['rule']+' · '+item['key'][:12])
        if data['scope']=='database':
            folder=state/'persistence'
            require(not folder.is_symlink() and type(data['migration']) is bool,'folder')
            required=CHECKS+(('migration_retry','reconciliation') if data['migration'] else ())
            snapshot=None
            backup=None
            for key in required:
                try:
                    digest=data['reports'][key]
                    raw=evidence(folder/(key+'.json'))
                    require(hashlib.sha256(raw).hexdigest()==digest,'digest')
                    result=json.loads(raw,object_pairs_hook=unique)
                    require(result['id']==task['id'] and result['head']==head
                            and result['check']==key and result['passed'] is True
                            and valid(result['source']) and valid(result['observed']),'result')
                    if key=='write_failure':
                        require(result['save_rejected'] is True and result['file_fallback'] is False,'failure handling')
                    if key=='backup_alert':
                        require(result['failure_alert'] is True and result['stale_alert'] is True,'alert verification')
                    if key=='db_commit':
                        snapshot=result['snapshot']
                        require(re.fullmatch('[0-9a-f]{64}',snapshot),'synthetic data digest')
                    if key in ('recreate_readback','isolated_restore'):
                        require(snapshot is not None and result['snapshot']==snapshot,'data mismatch')
                    if key=='scheduled_backup':
                        backup=result['backup_id']
                        require(valid(backup) and result['encrypted'] is True and result['automatic'] is True
                                and result['independent_storage'] is True,'backup')
                    if key=='isolated_restore':
                        require(backup is not None and result['backup_id']==backup
                                and result['isolated'] is True,'restore')
                        for metric,target in [('restore_seconds','rto_seconds'),('loss_seconds','rpo_seconds')]:
                            require(type(result[metric]) is int and type(result[target]) is int
                                    and 0<=result[metric]<=result[target],'recovery target')
                except (OSError,ValueError,KeyError,TypeError,RecursionError):
                    issues.append('Persistence · '+key+' · missing or invalid evidence')
        else:
            require(data['migration'] is False and not task.get('persistent'),'scope conflict')
    except (ValueError,SyntaxError,OSError,KeyError,TypeError,AttributeError,RecursionError,subprocess.SubprocessError):
        issues.append('Persistence · incomplete scan or missing reviewed persistence.json for task/HEAD')
    return dict(status='BLOCKED' if issues else 'REVIEW_READY',issues=issues,findings=findings)
