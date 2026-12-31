import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import harness
from automation import SKILLS,skill,architecture,context,checkpoint,write
from demo import setup
from core import read,git
from provenance import verify
from reports import import_reports


class Workflow(unittest.TestCase):
    def setUp(self):
        work=tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        repo=Path(work.name)/'repo'
        repo.mkdir()
        env=setup(repo)
        self.state=Path(env['BEESKY_STATE'])
        self.addCleanup(os.chdir,Path.cwd())
        os.chdir(repo)
        self.head=git('rev-parse','HEAD').strip()
        self.task=read(self.state/'task.json')
        self.task.update(ui=False)
        write(self.state/'task.json',self.task)
        p=patch.object(harness,'STATE',self.state)
        p.start()
        self.addCleanup(p.stop)
        p=patch.dict(os.environ,BEESKY_BASE='main')
        p.start()
        self.addCleanup(p.stop)

    def test_skills(self):
        for name in SKILLS:
            self.assertIn('name: beesky-'+name,skill(name))
        with self.assertRaises(ValueError):
            skill('../other')

    def test_context(self):
        (self.state/'decisions.md').write_text('ADR01')
        self.assertIn('ADR01',context(self.state)['notes']['decisions.md'])
        failure=dict(status='FAILED',issues=['layout'])
        self.assertFalse(checkpoint(self.state,failure)['stop'])
        self.assertTrue(checkpoint(self.state,failure)['stop'])
        self.assertIn('debug',context(self.state)['skills'])
        git('-c','user.name=Test','-c','user.email=test@example.org','commit','--allow-empty','-qm','next')
        self.assertTrue(context(self.state)['stale'])
        self.assertFalse(checkpoint(self.state,dict(status='REVIEW_READY',issues=[]))['stop'])

    def test_architecture(self):
        Path('ui.py').write_text('from services import api\n')
        policy={'rules':[{'glob':'*.py','deny':['services']}]}
        self.assertIn('ui.py:1',architecture(policy,['ui.py'])[0])
        policy['rules'][0]['exceptions']=[dict(file='ui.py',module='services.api',reviewer='qa',ticket='12',until='2099-01-01')]
        self.assertFalse(architecture(policy,['ui.py']))
        policy['rules'][0]['exceptions'][0]['until']='2001-01-01'
        self.assertTrue(architecture(policy,['ui.py']))
        Path('ui.py').write_text('import services_extra')
        self.assertFalse(architecture(policy,['ui.py']))

    def test_tsx(self):
        Path('view.tsx').write_text("import axios from 'axios';")
        self.assertTrue(architecture({'rules':[dict(glob='*.tsx',deny=['axios'])]},['view.tsx']))

    def test_required_config(self):
        self.assertEqual(harness.check()['status'],'REVIEW_READY')
        for k in ('architecture','github'):
            write(self.state/'task.json',{**self.task,k:True})
            self.assertEqual(harness.check()['status'],'BLOCKED')

    def test_reports(self):
        src=self.state/'incoming'
        src.mkdir()
        data=dict(head=self.head,id='DEMO',run='run42')
        tools={'bandit':{'errors':[],'results':[{'issue_severity':'MEDIUM'}],'metrics':{'_totals':{'loc':10}}},
               'pip-audit':{'dependencies':[{'vulns':[{'id':'ignored'}]}]},'gitleaks':[{'Secret':'redact-me'}]}
        for tool,report in tools.items():
            raw=json.dumps(report).encode()
            (src/(tool+'.json')).write_bytes(raw)
            data[tool]=dict(completed=True,sha256=hashlib.sha256(raw).hexdigest())
        write(src/'source.json',data)
        self.assertEqual(import_reports(self.state,self.head),dict(sast=1,dependencies=1,secrets=1))
        self.assertNotIn('redact-me',(self.state/'security/secrets.txt').read_text())
        self.assertFalse(read(self.state/'security/audit.json')['approved'])
        self.assertEqual(harness.check()['status'],'FAILED')
        path=self.state/'security/audit.json'
        write(path,dict(read(path),approved=True,reviewer='qa'))
        (src/'gitleaks.json').write_text('[]')
        with self.assertRaises(ValueError):
            import_reports(self.state,self.head)
        self.assertFalse(read(path)['approved'])
        self.assertEqual(harness.check()['status'],'BLOCKED')

    def test_ui_gate(self):
        write(self.state/'task.json',{**self.task,'ui':True,'fixture':'preview.html'})
        self.assertEqual(harness.check()['status'],'BLOCKED')

class Reviews(unittest.TestCase):
    def setUp(self):
        self.head='a'*40
        self.policy=dict(repository='demo/app',base='main',pr=3,workflow='ci.yml',reviewers=['qa'])
        repo={'full_name':'demo/app'}
        self.pr=dict(head=dict(repo=repo,sha=self.head),base=dict(repo=repo,ref='main'),user=dict(login='dev'),state='open')
        self.runs=[dict(id=12,head_sha=self.head,path='ci.yml',event='pull_request',repository=repo,
                        pull_requests=[dict(number=3)],status='completed',conclusion='success')]
        self.reviews=[dict(user=dict(login='qa',type='User'),commit_id=self.head,state='APPROVED')]

    def result(self):
        def fetch(path):
            if path.endswith('/permission'):
                return {'permission':getattr(self,'permission','write')}
            if 'reviews?' in path:
                return self.reviews
            if '/actions/' in path:
                return {'total_count':len(self.runs),'workflow_runs':self.runs}
            return self.pr
        return verify(self.policy,self.head,'qa',fetch)['issues']

    def test_ok(self):
        self.assertFalse(self.result())
    def test_revoked_permission(self):
        self.permission='read'
        self.assertTrue(self.result())
    def test_old_review(self):
        self.reviews[0]['commit_id']='old'
        self.assertTrue(self.result())
    def test_revoked(self):
        self.reviews.append(dict(self.reviews[0],state='DISMISSED'))
        self.assertTrue(self.result())
    def test_untrusted(self):
        self.policy['reviewers']=['another']
        self.assertTrue(self.result())
    def test_self(self):
        self.pr['user']['login']='QA'
        self.assertTrue(self.result())
    def test_new_failure(self):
        self.runs.append(dict(self.runs[0],id=13,conclusion='failure'))
        self.assertTrue(self.result())
    def test_wrong_workflow(self):
        self.runs[0]['path']='other'
        with self.assertRaises(ValueError):
            self.result()
