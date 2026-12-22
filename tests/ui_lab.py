import sys
from pathlib import Path
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from explorer import explore,report

def lab(output):
    good=ROOT/'examples/request.html'
    output.mkdir(parents=True,exist_ok=True)
    bad=output/'broken.html'
    bad.write_bytes(good.read_bytes().replace(b'</style>',(ROOT/'examples/mobile-regression.css').read_bytes()+b'</style>'))
    before=explore(bad,output/'before')
    after=explore(good,output/'after')
    print(before['runs']['mobile'],after['runs']['mobile'],flush=True)
    report([('Trước khi sửa',output/'before',before),('Sau khi sửa',output/'after',after)],output/'BeeSky-UI-QA.html')
    assert before['status']=='FAILED' and any('outside viewport' in x for x in before['runs']['mobile']['issues'])
    assert all(not before['runs'][d]['issues'] for d in ('tablet','desktop'))
    assert after['status']=='REVIEW_READY',after
    assert all('Escape 0' in r['actions'] and len(r['actions'])>=6 for r in after['runs'].values())

if __name__=='__main__':
    if len(sys.argv)>1:
        lab(Path(sys.argv[1]))
    else:
        with tempfile.TemporaryDirectory() as d:
            lab(Path(d))
