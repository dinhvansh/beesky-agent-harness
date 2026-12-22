"""Run the security gate against disposable fixtures. No network or credentials."""
import json,subprocess,sys,tempfile
from pathlib import Path
from demo import ROOT,setup

def demo():
    with tempfile.TemporaryDirectory() as d:
        repo=Path(d)/'repo'
        repo.mkdir()
        env=setup(repo)
        path=Path(env['BEESKY_STATE'])/'security/audit.json'
        original=path.read_bytes()
        def check(title,code):
            p=subprocess.run([sys.executable,str(ROOT/'harness.py'),'security'],cwd=repo,
                             env=env,capture_output=True,text=True,encoding='utf8')
            result=json.loads(p.stdout)
            print(result['status'], '·',title)
            if p.returncode!=code:
                raise RuntimeError(title)
        print('Dữ liệu giả lập · không quét dự án')
        path.unlink()
        check('Thiếu hồ sơ',2)
        data=json.loads(original)
        data['head']='old'
        path.write_text(json.dumps(data))
        check('Sai commit',2)
        for level,code in [('critical',1),('high',1),('medium',1),('low',0)]:
            data=json.loads(original)
            data['checks']['agent'].update(open_count=1,open=[dict(id='test',severity=level)])
            path.write_text(json.dumps(data))
            check(level.upper(),code)
        path.write_bytes(original)
        check('Đủ hồ sơ, chờ người duyệt',0)

if __name__=='__main__':
    demo()
