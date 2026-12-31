import unittest
import tempfile
import subprocess
import os
from pathlib import Path
import core as h

class Tests(unittest.TestCase):
    def setUp(self):
        self.t=h.read('examples/task.json')
        self.p=h.read('examples/proof.json')
    def check(self, path='frontend/requests/a.ts'):
        return h.evaluate(self.t,self.p,'demo123',[path])
    def test_ok(self):
        self.assertFalse(self.check())
    def test_scope(self):
        self.assertTrue(self.check('frontend/requests2/a.ts'))
    def test_stale(self):
        self.p['head']='old'
        self.assertTrue(self.check())
    def test_review(self):
        self.p['review']['by']=' Dev-01 '
        self.assertTrue(self.check())
    def test_github_review_does_not_require_local_approval(self):
        self.p['review'].update(by='',approved=False,evidence='')
        self.assertFalse(h.evaluate(self.t,self.p,'demo123',['frontend/requests/a.ts'],github_review=True))
        self.assertTrue(self.check())
    def test_missing(self):
        del self.p['checks']['Thao tác ở 390px']
        self.assertTrue(self.check())
    def test_ci(self):
        self.p['checks']['CI']['pass']='true'
        self.assertTrue(self.check())
    def test_no_evidence(self):
        self.p['checks']['CI']['evidence']=' '
        self.assertTrue(self.check())
    def test_git(self):
        cwd=os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            try:
                os.chdir(d)
                h.git('init','-q','-b','main')
                def commit():
                    h.git('add','.')
                    h.git('-c','user.name=Test','-c','user.email=test@example.org','commit','-qm','test')
                Path('backend').write_text('a')
                commit()
                h.git('checkout','-qb','ui')
                Path('backend').rename('frontend')
                commit()
                head,paths=h.inspect_repo('main')
                self.assertEqual(set(paths),{'backend','frontend'})
                Path('dirty').touch()
                with self.assertRaises(ValueError):
                    h.inspect_repo('main')
            finally:
                os.chdir(cwd)
