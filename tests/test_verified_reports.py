import hashlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from verified_reports import trusted, TOOLS
from reports import import_reports
from security_gate import evaluate_security
from automation import write
from core import read


class Artifacts(unittest.TestCase):
    def setUp(self):
        self.head = 'a'*40
        self.repo = 'example/repo'
        self.policy = dict(repository=self.repo, base='main', report_run=10, controller_sha='b'*40)
        self.run = dict(id=10, run_attempt=2, head_sha='b'*40, head_branch='main',
                        event='workflow_dispatch', repository=dict(full_name=self.repo),
                        head_repository=dict(full_name=self.repo), path='.github/workflows/reports.yml',
                        status='completed', conclusion='success')
        now = datetime.now(timezone.utc)
        self.item = dict(id=1, name='beesky-reports-2', expired=False, created_at=now.isoformat(),
                         expires_at=(now+timedelta(days=6)).isoformat())
        self.findings = {name:[] for name in TOOLS.values()}
        self.findings['pip-audit'] = ['high']
        self.archive()

    def archive(self):
        buf = io.BytesIO()
        with ZipFile(buf,'w') as z:
            z.writestr('summary.json',json.dumps(dict(repository=self.repo,run='10',
                                                      head=self.head,findings=self.findings)))
        self.raw=buf.getvalue()
        self.item.update(size_in_bytes=len(self.raw),digest='sha256:'+hashlib.sha256(self.raw).hexdigest())

    def fetch(self, path):
        if path.endswith('/branches/main'):
            return dict(commit=dict(sha='b'*40))
        if 'artifacts?' in path:
            return dict(total_count=1,artifacts=[self.item])
        return self.run

    def verify(self):
        return trusted(self.policy,self.head,self.fetch,lambda path:self.raw)

    def test_origin(self):
        self.assertEqual(self.verify()[1], self.findings)
        for key,bad in dict(event='pull_request',head_sha=self.head,path='fork.yml',
                            status='in_progress',conclusion='failure',run_attempt=3).items():
            with self.subTest(key=key),patch.dict(self.run,{key:bad}),self.assertRaises(ValueError):
                self.verify()
        with self.assertRaises(ValueError):
            trusted(self.policy,'d'*40,self.fetch,lambda path:self.raw)

    def test_missing_tampered_and_expired(self):
        for key,bad in dict(digest='wrong',expired=True,created_at='2000-01-01T00:00:00Z').items():
            with self.subTest(key=key),patch.dict(self.item,{key:bad}),self.assertRaises(ValueError):
                self.verify()
        del self.findings['bandit']
        self.archive()
        with self.assertRaises(ValueError):
            self.verify()

    def test_import_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)
            folder=state/'security'
            folder.mkdir()
            task=dict(id='A',author='dev',github=True)
            write(state/'task.json',task)
            write(state/'github.json',self.policy)
            audit=read(Path('templates/audit.json'))
            audit.update(id='A',head=self.head)
            path=folder/'audit.json'
            for key,section in audit['checks'].items():
                (folder/(key+'.txt')).write_bytes(b'fixture')
                section.update(completed=True,source='test',sha256=hashlib.sha256(b'fixture').hexdigest())
            write(path,audit)
            def status():
                return evaluate_security(state,task,self.head)['status']
            with patch('reports.trusted',return_value=self.verify()),patch(
                    'verified_reports.trusted',return_value=self.verify()):
                self.assertEqual(status(),'BLOCKED')
                self.assertEqual(import_reports(state,self.head)['dependencies'],1)
                self.assertEqual(status(),'FAILED')
                changed=read(path)
                changed['checks']['dependencies'].update(open_count=0,open=[])
                write(path,changed)
                self.assertEqual(status(),'BLOCKED')
            with patch('reports.trusted',side_effect=OSError):
                with self.assertRaises(OSError):
                    import_reports(state,self.head)
            self.assertFalse(read(path)['checks']['sast']['completed'])
            with patch('verified_reports.trusted',side_effect=OSError):
                self.assertEqual(status(),'BLOCKED')
