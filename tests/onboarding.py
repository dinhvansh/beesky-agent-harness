"""Black-box tests against the installed beesky entrypoint, outside its source tree."""
import asyncio
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

CLI=shutil.which('beesky')

class Installed(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/'ui sample'
        self.root.mkdir()
        self.env=dict(os.environ,BEESKY_HOME=str(Path(tmp.name)/'state'),PYTHONUTF8='1')
        self.git('init','-q','-b','main')
        self.git('config','user.name','dev')
        self.git('config','user.email','test@example.org')
        (self.root/'frontend').mkdir()
        (self.root/'frontend/package.json').write_text('{}')
        (self.root/'AGENTS.md').write_bytes(b'Keep my rules\r\n')
        (self.root/'.codex').mkdir()
        (self.root/'.codex/config.toml').write_bytes(b'[mcp_servers.other]\ncommand = "example"\n')
        self.commit()

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,text=True).strip()

    def commit(self):
        self.git('add','.')
        self.git('commit','-qm','fixture')

    def cli(self,*args,code=0,sub=False):
        p=subprocess.run([CLI,*args],cwd=self.root/'frontend' if sub else self.root,env=self.env,
                         text=True,capture_output=True,timeout=45)
        self.assertEqual(p.returncode,code,(args,p.stdout,p.stderr))
        return p.stdout.strip()

    def start(self,name='UI-1',code=0):
        return json.loads(self.cli('start',name,'--goal','<script>example</script>',
                        '--allow','frontend/','--criterion','Mobile 390',code=code))

    def test_init(self):
        preview=json.loads(self.cli('init','--dry-run','--claude',sub=True))
        self.assertEqual(self.git('status','--porcelain'),'')
        self.assertEqual(preview['config']['stack'],['Node'])
        self.assertEqual(len(preview['files']),4)
        self.cli('init','--claude')
        self.assertTrue((self.root/'AGENTS.md').read_bytes().startswith(b'Keep my rules\r\n'))
        self.assertTrue((self.root/'CLAUDE.md').exists())
        doc=tomllib.loads((self.root/'.codex/config.toml').read_text())
        self.assertEqual(doc['mcp_servers']['other']['command'],'example')
        self.assertEqual(doc['mcp_servers']['beesky']['args'],['mcp'])
        self.assertFalse(json.loads(self.cli('init','--claude'))['files'])
        self.assertEqual(json.loads(self.cli('doctor'))['status'],'CONFIGURED')

    def test_mcp_conflict(self):
        file=self.root/'.codex/config.toml'
        file.write_text('[mcp_servers.beesky]\ncommand="keep"')
        self.commit()
        self.cli('init',code=2)
        self.assertFalse(self.git('status','--porcelain'))
        self.cli('init','--no-mcp')
        self.assertIn('keep',file.read_text())

    def test_malformed(self):
        (self.root/'AGENTS.md').write_text('<!-- beesky:begin -->')
        self.commit()
        self.cli('init',code=2)
        self.assertFalse(self.git('status','--porcelain'))

    @unittest.skipIf(os.name=='nt','Windows symlink privilege varies')
    def test_symlink(self):
        file=self.root/'AGENTS.md'
        file.unlink()
        file.symlink_to(self.root/'frontend/package.json')
        self.cli('init',code=2)
        self.assertEqual((self.root/'frontend/package.json').read_text(),'{}')

    def test_branch(self):
        self.cli('init')
        self.commit()
        self.git('switch','-qc','feature')
        task=self.start()
        self.start(code=2)
        self.start('../unsafe',code=2)
        self.assertNotIn(str(self.root),task['state'])
        self.assertIn('ui',json.loads(self.cli('context',sub=True))['skills'])
        self.assertEqual(self.git('status','--porcelain'),'')
        self.git('switch','-qc','second')
        self.cli('context',code=2)
        self.start('UI-2')
        self.git('switch','-q','feature')
        self.assertEqual(json.loads(self.cli('doctor'))['active'],'UI-1')
        self.cli('use','UI-2')
        self.assertEqual(json.loads(self.cli('context'))['task']['id'],'UI-2')

    def test_blocked_report(self):
        self.cli('init')
        self.commit()
        self.git('switch','-qc','ui')
        self.start()
        (self.root/'frontend/header.js').write_text('export default 1')
        self.commit()
        self.assertEqual(json.loads(self.cli('check',code=2))['status'],'BLOCKED')
        file=Path(self.cli('report',code=2))
        self.assertIn('BLOCKED',file.read_text())
        self.assertNotIn('<script>',file.read_text())
        self.assertIn('Mobile 390',file.read_text())
        self.assertFalse(self.git('status','--porcelain'))

    def test_prepare(self):
        self.cli('init')
        self.commit()
        self.git('switch','-qc','ui')
        state=Path(self.start()['state'])
        self.assertTrue(json.loads(self.cli('prepare'))['reset'])
        proof=state/'proof.json'
        doc=json.loads(proof.read_text())
        doc['review']['approved']=True
        proof.write_text(json.dumps(doc))
        self.assertFalse(json.loads(self.cli('prepare'))['reset'])
        self.assertTrue(json.loads(proof.read_text())['review']['approved'])
        (self.root/'frontend/app.js').write_text('1')
        self.cli('prepare',code=2)
        self.commit()
        self.assertTrue(json.loads(self.cli('prepare'))['reset'])
        self.assertFalse(json.loads(proof.read_text())['review']['approved'])
        self.assertEqual(json.loads(proof.read_text())['head'],self.git('rev-parse','HEAD'))
        self.assertTrue(any(json.loads(p.read_text())['review']['approved'] for p in state.glob('previous-*/proof.json')))

    def test_layout(self):
        self.cli('init')
        self.commit()
        before=self.git('status','--porcelain')
        self.assertEqual(json.loads(self.cli('layout'))['status'],'SELECT_PROFILE')
        result=json.loads(self.cli('layout','--profile','feature','--root','frontend/src',
                                   '--feature','customers','--path','features/customers/hooks/useSave.ts'))
        self.assertIn('frontend/src/features/customers/hooks/',result['suggestions'])
        self.assertEqual(self.git('status','--porcelain'),before)
        self.cli('layout','--root','../app','--profile','clean',code=2)
        self.cli('layout','--root','frontend/src','--profile','feature','--adopt')
        self.cli('layout','--root','frontend','--profile','modular','--adopt',code=2)
        self.cli('layout','--root','frontend/src','--profile','clean','--adopt',code=2)
        self.git('switch','-qc','customer')
        self.start()
        self.assertEqual(json.loads(self.cli('context'))['layout']['frontend/src']['profile'],'feature')
        dest=self.root/'frontend/src'
        dest.mkdir()
        (dest/'loose.ts').write_text('export const x=1')
        self.commit()
        self.assertIn('loose source',self.cli('architecture',code=1))
        self.cli('layout','--path','features/customers/ui/useSave.ts',code=1)
        (dest/'features/customers/hooks').mkdir(parents=True)
        (dest/'loose.ts').rename(dest/'features/customers/hooks/useSave.ts')
        self.commit()
        self.assertEqual(json.loads(self.cli('architecture'))['issues'],[])

    def test_pack_and_plan(self):
        from zipfile import ZipFile
        self.cli('init')
        self.commit()
        archive=self.root.parent/'pack.zip'
        with ZipFile(archive,'w') as z:
            z.writestr('activity/SKILL.md','---\nname: activity\ndescription: Test\n---\nSample')
        self.cli('pack',str(archive))
        self.assertIn('Sample',self.cli('skills','--name','local-activity'))
        self.cli('start','WORK','--goal','approval workflow','--allow','src/','--criterion','Submit','--require-plan')
        self.assertIn('local-activity',json.loads(self.cli('context'))['skills'])
        plan=json.loads(self.cli('plan'))
        self.assertEqual(plan['cases'],2)
        self.assertEqual(plan['status'],'DRAFT')
        file=Path(plan['file'])
        data=json.loads(file.read_text())
        data['confirmed']=['example']
        for case in data['cases']:
            case.update(actor='tester',given='before',when='click',then='after')
        file.write_text(json.dumps(data))
        self.assertEqual(json.loads(self.cli('plan'))['status'],'SPEC_READY')
        self.assertFalse(self.git('status','--porcelain'))

    def test_live_mcp(self):
        self.cli('init')
        self.commit()
        self.git('switch','-qc','ui')
        async def check():
            params=StdioServerParameters(command=CLI,args=['mcp'],cwd=self.root,env=self.env)
            async with stdio_client(params) as pipes:
                async with ClientSession(*pipes) as client:
                    await client.initialize()
                    self.assertIn('beesky-ui',(await client.call_tool('beesky_skill',{'name':'ui'})).content[0].text)
                    async def status():
                        return json.loads((await client.call_tool('beesky_check',{})).content[0].text)
                    self.assertEqual((await status())['status'],'BLOCKED')
                    self.start()
                    names=(await client.call_tool('beesky_route',{})).content
                    self.assertIn('scenarios',str(names))
                    (self.root/'frontend/one.js').write_text('1')
                    self.commit()
                    self.assertEqual((await status())['task'],'UI-1')
                    self.start('UI-2')
                    self.assertEqual((await status())['task'],'UI-2')
        asyncio.run(check())

if __name__=='__main__':
    unittest.main()
