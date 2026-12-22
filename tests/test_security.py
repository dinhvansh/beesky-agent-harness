import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from security_gate import evaluate_security,DOMAINS

class Security(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.state=Path(t.name)
        self.folder=self.state/'security'
        self.folder.mkdir()
        self.file=self.folder/'audit.json'
        self.task={'id':'A','author':'dev'}
        self.data=json.loads(Path('templates/audit.json').read_text())
        self.data.update(id='A',reviewer='qa',head='hash',approved=True)
        for k in DOMAINS:
            (self.folder/(k+'.txt')).write_bytes(b'sample')
            self.data['checks'][k].update(completed=True,source='fixture',sha256=sha256(b'sample').hexdigest())
        self.section=self.data['checks']['access']
    def result(self,level=None,**extra):
        if level:
            self.section.update(open_count=1,open=[dict(id='a',severity=level,**extra)])
        self.file.write_text(json.dumps(self.data))
        return evaluate_security(self.state,self.task,'hash')['status']
    def test_good(self):
        self.assertEqual(self.result(),'REVIEW_READY')
    def test_missing(self):
        (self.folder/'secrets.txt').unlink()
        self.assertEqual(self.result(),'BLOCKED')
    def test_hash(self):
        (self.folder/'agent.txt').write_text('updated')
        self.assertEqual(self.result(),'FAILED')
    def test_head(self):
        self.data['head']='old'
        self.assertEqual(self.result(),'BLOCKED')
    def test_id(self):
        self.data['id']='other'
        self.assertEqual(self.result(),'BLOCKED')
    def test_self(self):
        self.data['reviewer']=' Dev '
        self.assertEqual(self.result(),'FAILED')
    def test_severe(self):
        for level in ('critical','high'):
            self.assertEqual(self.result(level),'FAILED')
    def test_low(self):
        self.assertEqual(self.result('low'),'REVIEW_READY')
    def test_unknown(self):
        self.assertEqual(self.result('other'),'BLOCKED')
    def test_count(self):
        self.section['open_count']=1
        self.assertEqual(self.result(),'BLOCKED')
    def test_medium(self):
        self.assertEqual(self.result('medium'),'FAILED')
        ex=dict(by='owner',reason='fixture',ticket='t1',until='2000-01-01')
        self.assertEqual(self.result('medium',exception=ex),'FAILED')
        ex['until']='2099-01-01'
        self.assertEqual(self.result('medium',exception=ex),'REVIEW_READY')
        ex['by']='dev'
        self.assertEqual(self.result('medium',exception=ex),'FAILED')
    def test_incomplete(self):
        self.section['completed']='true'
        self.assertEqual(self.result(),'BLOCKED')
    def test_bad_json(self):
        self.file.write_text('{"x":1,"x":2}')
        self.assertEqual(evaluate_security(self.state,self.task,'hash')['status'],'BLOCKED')
