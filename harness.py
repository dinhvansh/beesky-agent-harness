"""BeeSky 0.2. Run in a configured Git workspace; no remote command input."""
import json
import os
import sys
import hashlib
import subprocess
from pathlib import Path
from security_gate import evaluate_security
from core import evaluate, inspect_repo, read, require, valid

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

def check(security_only=False):
    try:
        task = read(STATE/'task.json')
        head, paths = snapshot()
        require(valid(task['id']) and valid(task['author']), 'task')
        security=evaluate_security(STATE,task,head)
        if security_only:
            require(snapshot()==(head,paths),'Git changed')
            return dict(security, task=task['id'],head=head,human_review_required=True)
        proof=read(STATE/'proof.json')
        require(type(task['ui']) is bool, 'ui')
        require('CI' not in task['criteria'], 'CI')
        errors = evaluate(task, proof, head, paths)+security["issues"]
        if task['ui']:
            for key in ('visual','exploratory'):
                if not valid(proof['review'].get(key)):
                    errors.append('Thiếu nhận xét '+key)
            errors += ui_errors(task,head)
        require(snapshot() == (head,paths), 'Git changed')
        return {'security':security,'status':'BLOCKED' if security['status']=='BLOCKED' else ('FAILED' if errors else 'REVIEW_READY'),
                'task':task['id'],'head':head,'issues':errors,
                'ui_required':task['ui'],'human_review_required':True}
    except (ValueError, TypeError, KeyError, AttributeError, OSError, subprocess.SubprocessError) as e:
        name = Path(e.filename).name if isinstance(e,OSError) and e.filename else type(e).__name__
        if isinstance(e,KeyError):
            name = str(e)
        return {'status':'BLOCKED','issues':['Kiểm tra Git, cấu hình và bằng chứng · '+name]}

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['security','check','api','mcp','capture','demo'])
    args=parser.parse_args()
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
