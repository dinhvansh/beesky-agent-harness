"""Local project context, skill routing, architecture rules and retry tracking."""
import ast
from datetime import date,timezone,datetime
from pathlib import Path
import json
import re
from core import read,git,valid,require

ROOT=Path(__file__).resolve().parent
SKILLS=('context','tdd','debug','ui','architecture','security','review','verify')

def skill(name):
    require(name in SKILLS,'unknown skill')
    return (ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')

def write(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    tmp.replace(path)

def context(state):
    task=read(state/'task.json')
    head=git('rev-parse','HEAD').strip()
    old=read(state/'session.json') if (state/'session.json').exists() else {}
    current=old.get('id')==task['id']
    route=['context','architecture','tdd']
    if task['ui']:
        route.append('ui')
    if current and old.get('status') in ('FAILED','BLOCKED'):
        route.insert(1,'debug')
    route+=['security','review','verify']
    notes={}
    for name in ('project.md','decisions.md','handoff.md'):
        f=state/name
        if f.is_file() and not f.is_symlink():
            notes[name]=f.read_text(encoding='utf8')[:3000]
    return dict(head=head,task=task,notes=notes,previous=old if current else None,
                stale=bool(old) and (not current or old.get('head')!=head),skills=route)

def checkpoint(state,result):
    ctx=context(state)
    old=ctx['previous'] or {}
    signature=[result['status'],sorted(result['issues'])]
    count=0
    if result['status']!='REVIEW_READY':
        count=1+(old.get('attempts',0) if old.get('signature')==signature else 0)
    record=dict(head=ctx['head'],id=ctx['task']['id'],signature=signature,
                attempts=count,stop=count>=2,status=result['status'])
    write(state/'session.json',record)
    return record

def imports(path):
    if path.suffix=='.py':
        for node in ast.walk(ast.parse(path.read_text(encoding='utf8'))):
            if isinstance(node,ast.Import):
                for item in node.names:
                    yield node.lineno,item.name
            if isinstance(node,ast.ImportFrom):
                base=node.module or ''
                for item in node.names:
                    yield node.lineno,(base+'.'+item.name).lstrip('.')
    elif path.suffix in ('.ts','.tsx','.js','.jsx','.mjs'):
        source=path.read_text(encoding='utf8')
        for m in re.finditer(r'''\b(?:from\s*|import\s*(?:\(\s*)?|require\s*\(\s*)["']([^"']+)["']''',source):
            yield source.count('\n',0,m.start())+1,m[1]

def architecture(policy,paths):
    errors=[]
    rules=policy['rules']
    require(isinstance(rules,list) and rules,'rules')
    today=datetime.now(timezone.utc).date()
    for rule in rules:
        require(valid(rule['glob']) and isinstance(rule['deny'],list) and rule['deny']
                and all(valid(m) for m in rule['deny']),'bad rule')
        for filename in paths:
            file=Path(filename)
            if not file.match(rule['glob']) or not file.exists():
                continue
            require(not file.is_symlink() and file.resolve().is_relative_to(Path.cwd()),'scope')
            require(file.suffix in ('.py','.ts','.tsx','.js','.jsx','.mjs'),'unsupported language')
            for line,module in imports(file):
                if not any(module==d or module.startswith((d+'.',d+'/')) for d in rule['deny']):
                    continue
                if any(e['file']==filename and e['module']==module and valid(e['ticket'])
                       and valid(e['reviewer']) and date.fromisoformat(e['until'])>=today
                       for e in rule.get('exceptions',[])):
                    continue
                errors.append(f'{filename}:{line} · forbidden import {module}')
    return errors
