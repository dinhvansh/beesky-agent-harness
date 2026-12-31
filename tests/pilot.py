"""End-to-end local trial of a UI task, without a real account or deployment."""
import json,shutil,sys,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from demo import setup
from core import read
from automation import write

def run(folder):
    repo=folder/'repo'
    repo.mkdir()
    env=setup(repo)
    state=Path(env['BEESKY_STATE'])
    shutil.copy(ROOT/'examples/request.html',repo)
    shutil.copy(ROOT/'examples/request_scenario.py',state/'scenario.py')
    def git(*args):
        return subprocess.check_output(['git','-c','user.name=QA','-c','user.email=test@example.org',*args],cwd=repo,text=True).strip()
    git('add','request.html')
    git('commit','-qm','Synthetic form')
    head=git('rev-parse','HEAD')
    for p in [state/'proof.json',state/'security/audit.json',state/'persistence.json']:
        write(p,dict(read(p),head=head))
    write(state/'task.json',dict(read(state/'task.json'),fixture='request.html',allow=['preview.html','request.html'],architecture=True))
    shutil.copy(ROOT/'examples/core-policy.json',state/'architecture.json')
    def call(mode,code):
        proc=subprocess.run([sys.executable,str(ROOT/'harness.py'),mode],cwd=repo,env=env,capture_output=True,text=True,timeout=180)
        if proc.returncode!=code:
            raise RuntimeError(mode,proc.returncode,proc.stdout,proc.stderr)
        print(mode,code,flush=True)
        return json.loads(proc.stdout) if proc.stdout else None
    # Only the two reviewed writes in the synthetic form may store test state.
    findings=call('persistence',2)['findings']
    lines=(repo/'request.html').read_text(encoding='utf8').splitlines()
    expected={"sessionStorage.setItem('lab-draft', String(Number(draft()) + 1));",
              "sessionStorage.setItem('lab-requests', JSON.stringify(rows));"}
    assert len(findings)==2
    assert all(f['path']=='request.html' and f['rule']=='browser-write' for f in findings)
    assert {lines[f['line']-1].strip() for f in findings} == expected
    path=state/'persistence.json'
    decisions={f['key']:dict(purpose='fixture',reason='Lab only, per-tab synthetic draft') for f in findings}
    write(path,dict(read(path),decisions=decisions))
    call('persistence',0)
    chrome=env.get('BEESKY_CHROME')
    env['BEESKY_CHROME']=str(folder/'missing-browser')
    call('capture',2)
    assert not (state/'ui/run.json').exists()
    env.pop('BEESKY_CHROME')
    if chrome:
        env['BEESKY_CHROME']=chrome
    call('capture',0)
    call('check',2)
    call('explore',0)
    call('check',0)
    (state/'explore/mobile-2.png').unlink()
    call('check',2)
    call('checkpoint',2)
    assert call('checkpoint',2)['stop']
    assert call('context',0)['previous']['stop']

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        run(Path(d))
