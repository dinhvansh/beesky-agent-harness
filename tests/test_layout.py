import os
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import layout
import harness
from core import git
from demo import setup


class Rules(unittest.TestCase):
    def test_existing_and_ambiguous(self):
        files=['features/orders/views/Form.tsx','features/orders/data/save.ts']
        self.assertEqual(layout.detect(files),['feature'])
        self.assertEqual(layout.suggestions('feature','customers',files),
                         ['features/customers/data/','features/customers/views/'])
        self.assertEqual(layout.detect(files+['entities/item/id.ts','shared/v.ts']),['fsd'])
        self.assertEqual(set(layout.detect(files+['modules/x/app.py'])),{'feature','modular'})
        self.assertEqual(layout.detect([]),[])

    def test_rules(self):
        self.assertTrue(layout.placement('feature','features/x/ui/useSave.ts'))
        self.assertFalse(layout.placement('feature','features/x/hooks/useSave.ts'))
        self.assertTrue(layout.placement('feature','customers.ts'))
        self.assertFalse(layout.placement('feature','main.ts'))
        self.assertTrue(layout.forbidden('clean','domain/u.py','infrastructure/db.py'))
        self.assertTrue(layout.forbidden('modular','modules/a/a.ts','modules/b/b.ts'))
        self.assertTrue(layout.forbidden('fsd','features/a/a.ts','features/b/b.ts'))
        self.assertFalse(layout.forbidden('fsd','features/a/a.ts','entities/b/b.ts'))
        self.assertTrue(layout.forbidden('hexagonal','ports/a.py','adapters/b.py'))
        self.assertTrue(layout.forbidden('layered','models/x.py','controllers/c.py'))

    def test_imports(self):
        self.assertIn('services/x.py',layout.edges('models/b.py','from services import x',{'services/x.py'}))
        self.assertIn('src/a.py',layout.edges('src/b.py','from . import a',{'src/a.py'}))
        self.assertIn('app/user.ts',layout.edges('shared/a.ts',"export {b} from '@/app/user'",{'app/user.ts'}))

    def test_long_chain(self):
        graph={str(i):{str(i+1)} for i in range(2000)}
        graph['2000']={'1999'}
        self.assertEqual([c for c in layout.components(graph) if len(c)>1],[{'1999','2000'}])

    def test_unborn_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            old=Path.cwd()
            try:
                os.chdir(tmp)
                git('init','-q','-b','main')
                self.assertEqual(layout.inventory(),(None,{}))
            finally:
                os.chdir(old)

    def test_invalid(self):
        for p in ('','../','/tmp','a/../b','x\\y','a/.git/x'):
            with self.assertRaises(ValueError):
                layout.safe(p)
        with self.assertRaises(ValueError):
            layout.suggestions('feature','../customers',[])


class ChangeGate(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        repo=self.root/'repo'
        repo.mkdir()
        env=setup(repo)
        self.addCleanup(os.chdir,Path.cwd())
        os.chdir(repo)
        self.policy=self.root/'layout.json'
        self.policy.write_text(json.dumps({'src':{'profile':'feature','limit':10}}))
        self.state=Path(env['BEESKY_STATE'])
        self.enterContext(patch.dict(os.environ,BEESKY_LAYOUT=str(self.policy),BEESKY_BASE='main'))
        self.enterContext(patch.object(harness,'STATE',self.state))

    def commit(self, files):
        for name,source in files.items():
            p=Path('src')/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(source)
        git('add','src')
        git('-c','user.name=Test','-c','user.email=demo@example.org','commit','-qm','fixture')

    def test_changed_cycle_and_duplicate(self):
        code="import './b'\n"+'// sample\n'*11
        self.commit({'features/x/a.ts':code,'features/x/b.ts':"import './a'",
                     'features/y/c.ts':code,'bad.ts':'export {}'})
        issues,notes=layout.enforce(['src/features/x/b.ts'])
        self.assertEqual(len(issues),1)
        self.assertIn('cycle',issues[0])
        self.assertFalse(notes)
        issues,notes=layout.enforce(['src/features/x/a.ts'])
        self.assertIn('duplicate',str(notes))
        self.assertIn('12 lines',str(notes))
        self.assertNotIn('bad.ts',str(issues))

    def test_check_blocks(self):
        self.commit({'features/x/api/save.ts':'export const save=1',
                     'shared/u.ts':"import {save} from '../features/x/api/save'"})
        names=['proof.json','security/audit.json','task.json']
        if (self.state/'persistence.json').exists():
            names.append('persistence.json')
        for name in names:
            path=self.state/name
            doc=json.loads(path.read_text())
            doc.update(head=git('rev-parse','HEAD').strip())
            if name=='task.json':
                doc.update(ui=False,allow=['preview.html','src/'])
            path.write_text(json.dumps(doc))
        result=harness.check()
        self.assertEqual(result['status'],'FAILED',result)
        self.assertIn('forbidden layer',str(result['issues']))
        self.policy.write_text('{}')
        self.assertEqual(harness.check()['status'],'BLOCKED')
        self.policy.unlink()
        self.assertEqual(harness.check()['status'],'BLOCKED')
