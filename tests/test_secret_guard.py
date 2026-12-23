import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import secret_guard as guard


class Guard(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir,Path.cwd())
        os.chdir(tmp.name)
        guard.git('init','-q','-b','main')
        guard.git('config','user.name','QA')
        guard.git('config','user.email','qa@example.org')
        self.stage('readme','public')
        guard.git('commit','-qm','start')

    def stage(self,name,text):
        Path(name).write_text(text)
        guard.git('add',name)

    def test_index_not_worktree(self):
        self.stage('pw-output.json','{}')
        Path('pw-output.json').unlink()
        self.assertIn('generated-report',guard.scan('staged')[0])

    def test_mcp_and_redaction(self):
        value='eyJ'+'A'*20+'.eyJ'+'B'*24+'.'+'C'*20
        self.stage('export.json',value)
        self.assertEqual(guard.scan('staged'),['credential · index'])
        self.stage('export.json','{"SERVICE_PAT":"'+'x'*30+'"}')
        self.assertEqual(guard.scan('staged'),['credential · index'])

    def test_environment(self):
        self.stage('playwright.qa.config.ts','webServer: {env: {...process.env}}')
        self.assertIn('playwright-environment',guard.scan('staged')[0])
        self.stage('playwright.qa.config.ts','env: {PORT: process.env.PORT}')
        self.assertEqual(guard.scan('staged'),[])
        self.stage('other.json','{"config":{"webServer":{"env":{}}},"suites":[]}')
        self.assertIn('report-env',guard.scan('staged')[0])

    def test_deleted(self):
        base=guard.git('rev-parse','HEAD').decode().strip()
        self.stage('pw-output.json','{}')
        guard.git('commit','-qm','add')
        guard.git('rm','-q','pw-output.json')
        guard.git('commit','-qm','remove')
        head=guard.git('rev-parse','HEAD').decode().strip()
        for result in [guard.scan('history'),guard.scan('range',[base+'..'+head])]:
            self.assertIn('generated-report',result[0])

    def test_hook_conflict(self):
        hook=Path('.git/hooks/pre-push')
        hook.write_text('existing')
        with self.assertRaises(ValueError):
            guard.install()
        self.assertEqual(hook.read_text(),'existing')
        self.assertFalse(Path('.git/hooks/pre-commit').exists())

    def test_tool_unavailable(self):
        original=subprocess.run
        def run(cmd,**kwargs):
            if cmd[0]=='gitleaks':
                raise FileNotFoundError
            return original(cmd,**kwargs)
        with patch.object(subprocess,'run',run):
            self.assertEqual(guard.scan('history'),['scan-incomplete'])

    def test_gitleaks_rules(self):
        self.stage('sample.txt','gh'+'p_'+'aB01cD23eF45'*3)
        self.assertEqual(guard.scan('staged'),['gitleaks'])

    def test_branch_history(self):
        guard.git('switch','-qc','other')
        self.stage('.env','foo')
        guard.git('commit','-qm','private')
        guard.git('switch','-q','main')
        self.assertIn('generated-report',guard.scan('history')[0])

    def test_history_gitleaks(self):
        self.stage('sample.txt','gh'+'p_'+'aB01cD23eF45'*3)
        guard.git('commit','-qm','add')
        guard.git('rm','-q','sample.txt')
        guard.git('commit','-qm','remove')
        self.assertEqual(guard.scan('history'),['gitleaks'])

    def test_tool_reports_error_with_success_exit(self):
        original=subprocess.run
        def run(cmd,**kwargs):
            if cmd[0]=='gitleaks':
                return subprocess.CompletedProcess(cmd,0,stderr=b'scan failed')
            return original(cmd,**kwargs)
        with patch.object(subprocess,'run',run):
            self.assertEqual(guard.scan('history'),['scan-incomplete'])
