"""BeeSky 0.6. Run in a configured Git workspace; no remote command input."""
import json
import os
import sys
import hashlib
import subprocess
from pathlib import Path
import layout
from automation import SKILLS,skill,context,checkpoint,architecture,write
from planning import plan_errors
from security_gate import evaluate_security
from core import git,evaluate, inspect_repo, read, require, valid
from secret_guard import scan
from persistence import assess
from simplicity import review as simplicity_review, review_gate

SIZES = {'desktop':(1440,900), 'tablet':(768,1024), 'mobile':(390,844)}
STATE = Path(os.getenv('BEESKY_STATE','beesky/state')).resolve()

def snapshot():
    return inspect_repo(os.getenv('BEESKY_BASE','origin/main'))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def ui_errors(task, head):
    folder = STATE/'ui'
    manifest = read(folder/'run.json')
    if manifest['head'] != head or manifest['id'] != task['id']:
        return ['UI · bằng chứng cũ hoặc sai việc']
    errors = []
    for device, size in SIZES.items():
        record = manifest['runs'][device]
        if (record['passed'] is not True or record['size'] != list(size)
            or not isinstance(record['actions'],list) or not record['actions']
            or not all(valid(x) for x in record['actions'])):
            errors.append('UI · '+device+' chưa đạt')
        for suffix in ('png','zip'):
            f = folder/(device+'.'+suffix)
            if not f.stat().st_size or digest(f) != record[suffix]:
                errors.append('UI · tệp đã thay đổi '+f.name)
    return errors

def fixture(task):
    path=Path(task['fixture'])
    require(task['ui'] is True and path.suffix=='.html' and not path.is_absolute()
            and path.resolve().is_relative_to(Path.cwd()) and not path.is_symlink()
            and path.as_posix() in git('ls-files','-z').split('\0'),'fixture')
    return path

def run_exploration():
    dest=STATE/'explore'
    record=dest/'exploration.json'
    record.unlink(missing_ok=True)
    head,paths=snapshot()
    task=read(STATE/'task.json')
    path=fixture(task)
    sha=digest(path)
    env={k:v for k,v in os.environ.items() if k in {
        'PATH','HOME','SYSTEMROOT','TEMP','TMP','PLAYWRIGHT_BROWSERS_PATH','BEESKY_CHROME','LANG'}}
    result=subprocess.run([sys.executable,str(Path(__file__).with_name('worker.py')),str(path),str(dest)],
        timeout=120,env=env,stderr=subprocess.PIPE)
    require(result.returncode in (0,1) and snapshot()==(head,paths),'worker')
    data=read(record)
    require(data['source']==sha==digest(path),'source changed')
    data.update(head=head,id=task['id'])
    for device,r in data['runs'].items():
        r['images']={name:digest(dest/name) for name in r['shots']}
    write(record,data)
    return data

def exploration_errors(task,head):
    folder=STATE/'explore'
    data=read(folder/'exploration.json')
    require(data['head']==head and data['id']==task['id']
            and data['source']==digest(fixture(task)),'stale exploration')
    errors=[]
    for device in SIZES:
        r=data['runs'][device]
        require(len(r['actions'])>=2 and r['shots'] and isinstance(r['issues'],list),'coverage')
        for name in r['shots']:
            require(Path(name).name==name and name.startswith(device+'-') and name.endswith('.png')
                    and r['images'][name]==digest(folder/name),'image')
        errors.extend(device+' · '+issue for issue in r['issues'])
    if data['status']!='REVIEW_READY' and not errors:
        errors.append('Exploration failed')
    return errors

def check(security_only=False):
    binding={}
    errors=[]
    try:
        task = read(STATE/'task.json')
        head, paths = snapshot()
        require(valid(task['id']) and valid(task['author']), 'task')
        binding=dict(task=task['id'],head=head,human_review_required=False)
        security=evaluate_security(STATE,task,head)
        base=git('rev-parse','--verify','--end-of-options',
                 os.getenv('BEESKY_BASE','origin/main')+'^{commit}').strip()
        findings=scan('range',[base+'..'+head])
        policy=assess(STATE,task,head,paths)
        findings.extend(policy['issues'])
        if findings:
            security['status']='BLOCKED'
            security['issues'].extend(findings)
        if security_only:
            require(snapshot()==(head,paths),'Git changed')
            return dict(security, task=task['id'],head=head,human_review_required=True)
        errors.extend(findings)
        proof=read(STATE/'proof.json')
        require(type(task['ui']) is bool, 'ui')
        require('CI' not in task['criteria'], 'CI')
        github_enabled = task.get('github',False) is not False or (STATE/'github.json').exists()
        errors = evaluate(task, proof, head, paths, github_review=github_enabled)+security["issues"]
        errors.extend(plan_errors(STATE,task))
        simplicity = simplicity_review(base, head, paths)
        simplicity_gate = review_gate(simplicity, base, head, task['id'], proof['review'])
        errors.extend(simplicity_gate['issues'])
        origin=None
        if github_enabled:
            from provenance import verify
            require(git('merge-base',base,head).strip()==base,'base chưa cập nhật')
            origin=verify(read(STATE/'github.json'),head,base_sha=base)
            errors.extend(origin['issues'])
        if task.get('architecture',False) is not False or (STATE/'architecture.json').exists():
            errors.extend(architecture(read(STATE/'architecture.json'),paths))
        layout_errors,layout_warnings=layout.enforce(paths)
        errors.extend(layout_errors)
        if 'fixture' in task:
            errors.extend(exploration_errors(task,head))
        if task['ui']:
            for key in ('visual','exploratory'):
                if not valid(proof['review'].get(key)):
                    errors.append('Thiếu nhận xét '+key)
            errors += ui_errors(task,head)
        require(snapshot() == (head,paths), 'Git changed')
        return {'simplicity':simplicity,'simplicity_gate':simplicity_gate,'github':origin,'security':security,'layout_warnings':layout_warnings,'status':'BLOCKED' if security['status']=='BLOCKED' or simplicity_gate['status']=='BLOCKED' else ('FAILED' if errors else 'REVIEW_READY'),
                'task':task['id'],'head':head,'issues':errors,
                'ui_required':task['ui'],'human_review_required':False}
    except (SyntaxError,RecursionError,ValueError, TypeError, KeyError, AttributeError, OSError, subprocess.SubprocessError) as e:
        name = Path(e.filename).name if isinstance(e,OSError) and e.filename else type(e).__name__
        if isinstance(e,KeyError):
            name = str(e)
        if name=='run.json':
            name='Thiếu ảnh và bản ghi UI. Chạy capture với kịch bản đã duyệt.'
        return {**binding,'status':'BLOCKED','issues':errors+['Kiểm tra Git, cấu hình và bằng chứng · '+name]}

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['persistence','lab','context','checkpoint','skills','explore','architecture','import-reports','security','check','api','mcp','capture','demo'])
    parser.add_argument('--name',choices=SKILLS)
    args=parser.parse_args()
    if args.mode=='lab':
        root=Path(__file__).resolve().parent
        dest=STATE/'lab'
        dest.mkdir(parents=True,exist_ok=True)
        report=dest/'BeeSky-UI-QA.html'
        report.unlink(missing_ok=True)
        try:
            subprocess.run([sys.executable,str(root/'tests/ui_lab.py'),str(dest)],
                           check=True,timeout=240)
        except (OSError,subprocess.SubprocessError):
            print('BLOCKED · Browser lab did not complete successfully')
            return 2
        print(report)
        return 0
    if args.mode in ('persistence','skills','context','checkpoint','architecture','explore','import-reports'):
        try:
            code=0
            if args.mode=='skills':
                print(skill(args.name) if args.name else '\n'.join(SKILLS))
                return 0
            if args.mode=='persistence':
                head,paths=snapshot()
                result=assess(STATE,read(STATE/'task.json'),head,paths)
                require(snapshot()==(head,paths),'Git changed')
                code=2 if result['issues'] else 0
            elif args.mode=='context':
                result=context(STATE)
            elif args.mode=='checkpoint':
                state=STATE/'session.json'
                task=read(STATE/'task.json')
                old=read(state) if state.exists() else {}
                if old.get('id')==task['id'] and old.get('stop') and old.get('head')==git('rev-parse','HEAD').strip():
                    result=old
                    code=2
                else:
                    result=checkpoint(STATE,check())
                    code=2 if result['stop'] or result['status']=='BLOCKED' else int(result['status']=='FAILED')
            elif args.mode=='explore':
                result=run_exploration()
                code=int(result['status']!='REVIEW_READY')
            elif args.mode=='import-reports':
                from reports import import_reports
                result=import_reports(STATE,snapshot()[0])
                code=int(any(result.values()))
            else:
                head,paths=snapshot()
                errors,warnings=layout.enforce(paths)
                if (STATE/'architecture.json').exists() or not os.getenv('BEESKY_LAYOUT') or read(STATE/'task.json').get('architecture'):
                    errors.extend(architecture(read(STATE/'architecture.json'),paths))
                require(snapshot()==(head,paths),'Git changed')
                result={'issues':errors,'warnings':warnings}
                code=int(bool(errors))
            print(json.dumps(result,ensure_ascii=False))
            return code
        except (ValueError,TypeError,KeyError,AttributeError,OSError,subprocess.SubprocessError,SyntaxError,RecursionError) as exc:
            print(json.dumps({'status':'BLOCKED','step':args.mode,'error':type(exc).__name__}))
            return 2
    if args.mode in ('security','check'):
        result=check(args.mode=='security')
        print(json.dumps(result,ensure_ascii=False))
        return {'REVIEW_READY':0,'FAILED':1,'BLOCKED':2}[result['status']]
    if args.mode=='demo':
        from demo import run
        return run()
    if args.mode=='capture':
        from browser import capture
        return capture()
    from services import serve
    serve(args.mode)
    return 0

if __name__=='__main__':
    sys.modules['harness']=sys.modules[__name__]
    sys.exit(main())
