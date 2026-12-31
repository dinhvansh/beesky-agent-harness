import tempfile
import shutil
import json
import os
import subprocess
import sys
from pathlib import Path
from core import read

ROOT=Path(__file__).resolve().parent

def setup(repo):
    def git(*args):
        return subprocess.check_output(['git','-c','user.name=Demo','-c','user.email=demo@example.org',*args],cwd=repo,text=True).strip()
    git('init','-q','-b','main')
    git('commit','--allow-empty','-qm','base')
    git('checkout','-qb','demo')
    shutil.copy(ROOT/'preview.html',repo)
    git('add','preview.html')
    git('commit','-qm','demo')
    state=repo.parent/'state'
    state.mkdir()
    task={'id':'DEMO','author':'dev','goal':'Kiểm tra bảng trạng thái','ui':True,
          'allow':['preview.html'],'criteria':['score']}
    proof={'id':'DEMO','head':git('rev-parse','HEAD'),
           'checks':{k:{'pass':True,'evidence':'DEMO'} for k in ('CI','score')},
           'review':{'by':'demo-review','approved':True,'evidence':'DEMO',
                     'visual':'DEMO','exploratory':'DEMO'}}
    for key,x in [('task',task),('proof',proof)]:
        (state/(key+'.json')).write_text(json.dumps(x),encoding='utf8')
    policy=dict(schema=1,id='DEMO',head=proof['head'],scope='stateless',migration=False,
                decisions={},approved=True,reviewer='demo-review',reason='Synthetic static page only')
    (state/'persistence.json').write_text(json.dumps(policy))
    shutil.copy(ROOT/'examples/scenario.py',state)
    from security_gate import DOMAINS
    from hashlib import sha256
    folder=state/'security'
    folder.mkdir()
    audit=read(ROOT/'templates/audit.json')
    audit.update(id='DEMO',head=proof['head'],approved=True,reviewer='demo-security')
    for k in DOMAINS:
        raw=('DEMO ONLY '+k).encode()
        (folder/(k+'.txt')).write_bytes(raw)
        audit['checks'][k].update(source='DEMO',completed=True,sha256=sha256(raw).hexdigest())
    (folder/'audit.json').write_text(json.dumps(audit),encoding='utf8')
    return dict(os.environ,BEESKY_STATE=str(state),BEESKY_BASE='main')

def run():
    with tempfile.TemporaryDirectory() as d:
        repo=Path(d)/'repo'
        repo.mkdir()
        env=setup(repo)
        print('DEMO · CI, bảo mật và review giả lập, thao tác Chromium thật',flush=True)
        for mode in ('check','capture','check'):
            code=subprocess.call([sys.executable,str(ROOT/'harness.py'),mode],cwd=repo,env=env)
            if mode=='capture' and code==2:
                return code
        return code
