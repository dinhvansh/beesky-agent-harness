import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from planning import draft,gaps,plan_errors,render
from skill_catalog import BUILTINS,library,load,show,route

TASK={'id':'A','goal':'Duyệt phiếu qua API','ui':True,'criteria':['Chỉ duyệt một lần','Kiểm tra vai trò'],'require_plan':True}

def filled():
    doc=draft(TASK)
    doc['confirmed']=['Synthetic approval rules, fixture A']
    for case in doc['cases']:
        case.update(actor='QA',given='fixture',when='Submit',then='1 record')
    return doc

class Plan(unittest.TestCase):
    def test_coverage(self):
        doc=draft(TASK)
        self.assertEqual(len(doc['cases']),4)
        self.assertTrue(gaps(TASK,doc))
        self.assertFalse(gaps(TASK,filled()))
        self.assertIn('AC2-exception',render(TASK,filled()))
    def test_missing_question(self):
        doc=filled()
        doc['questions']=['Can applicant approve?']
        self.assertTrue(gaps(TASK,doc))
    def test_stale(self):
        self.assertTrue(gaps(dict(TASK,goal='new'),filled()))
        self.assertTrue(gaps(dict(TASK,criteria=['Changed']),filled()))
    def test_duplicate(self):
        doc=filled()
        doc['cases'][0]=doc['cases'][1]
        self.assertTrue(gaps(TASK,doc))
    def test_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(plan_errors(tmp,{}))
            with self.assertRaises(FileNotFoundError):
                plan_errors(tmp,TASK)
            (Path(tmp)/'plan.json').write_text(json.dumps(draft(TASK)))
            self.assertTrue(plan_errors(tmp,TASK))

class Skills(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d=Path(t.name)
        self.path=self.d/'private.zip'
    def build(self,extra=None):
        with ZipFile(self.path,'w') as z:
            z.writestr('sample/SKILL.md','---\nname: sample\ndescription: fixture\n---\nRead example.')
            z.writestr('sample/references/help.md','help')
            if extra:
                z.writestr(*extra)
        (self.d/'private.sha256').write_text(hashlib.sha256(self.path.read_bytes()).hexdigest())
    def test_import(self):
        self.build(('sample/script.sh','exit 1'))
        self.assertIn('Read example.',show(self.d,'local-sample'))
        self.assertEqual(show(self.d,'local-sample','references/help.md'),'help')
        with self.assertRaises(ValueError):
            show(self.d,'local-sample','script.sh')
        self.assertFalse((self.d/'sample').exists())
    def test_collision(self):
        self.build(('sample/skill.md','collision'))
        with self.assertRaises(ValueError):
            load(self.path)
    def test_bad_path(self):
        self.build(('../outside','data'))
        with self.assertRaises(ValueError):
            load(self.path)
    def test_bad_metadata(self):
        self.build(('other/SKILL.md','no metadata'))
        with self.assertRaises(ValueError):
            load(self.path)
    def test_modified(self):
        self.build()
        with ZipFile(self.path,'a') as z:
            z.writestr('sample/change.md','drift')
        with self.assertRaises(ValueError):
            library(self.d)
    def test_router(self):
        available=['local-activity','local-bpmn','local-state','local-sequence','local-erd']
        names=route(TASK,available)
        self.assertTrue({'local-state','local-activity','local-sequence','access','process','ux'}<=set(names))
        self.assertNotIn('local-erd',names)
        self.assertNotIn('ux',route(dict(TASK,ui=False)))
        self.assertIn('local-bpmn',route(dict(TASK,goal='BPMN'),available))
        self.assertEqual(len(BUILTINS),len(set(BUILTINS)))
