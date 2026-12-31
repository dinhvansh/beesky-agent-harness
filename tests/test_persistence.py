import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import harness
from core import git
from demo import setup
from persistence import CHECKS, assess, signals


class Persistence(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        repo=self.root/'repo'
        repo.mkdir()
        env=setup(repo)
        self.state=Path(env['BEESKY_STATE'])
        self.addCleanup(os.chdir,Path.cwd())
        os.chdir(repo)
        self.task=json.loads((self.state/'task.json').read_text())
        self.task['ui']=False
        self.head=git('rev-parse','HEAD').strip()
        self.paths=['preview.html']
        self.file=self.state/'persistence.json'
        self.doc=json.loads(self.file.read_text())
        self.folder=self.state/'persistence'
        self.folder.mkdir()

    def result(self):
        self.file.write_text(json.dumps(self.doc))
        return assess(self.state,self.task,self.head,self.paths)

    def report(self,key,**overrides):
        item=dict(id=self.task['id'],head=self.head,check=key,passed=True,
                  source='synthetic-test',observed='fixture verified',
                  snapshot=self.digest,backup_id='backup-1',isolated=True,
                  automatic=True,independent_storage=True,restore_seconds=3,
                  encrypted=True,save_rejected=True,file_fallback=False,
                  failure_alert=True,stale_alert=True,
                  rto_seconds=10,loss_seconds=0,rpo_seconds=0)
        item.update(overrides)
        raw=json.dumps(item).encode()
        (self.folder/(key+'.json')).write_bytes(raw)
        self.doc['reports'][key]=hashlib.sha256(raw).hexdigest()

    def complete(self):
        self.digest=hashlib.sha256(b'synthetic data').hexdigest()
        self.doc.update(scope='database',reports={})
        for key in CHECKS:
            self.report(key)

    def test_regression_json_store_blocks_both_gates(self):
        Path('save.py').write_text('from pathlib import Path\nPath("customers.json").write_text("fixture-value")')
        git('add','save.py')
        git('-c','user.name=Demo','-c','user.email=test@example.org','commit','-qm','synthetic')
        self.head=git('rev-parse','HEAD').strip()
        self.task.update(allow=['preview.html','save.py'],goal='Save customer')
        (self.state/'task.json').write_text(json.dumps(self.task))
        for name in ['proof.json','security/audit.json','persistence.json']:
            path=self.state/name
            path.write_text(json.dumps(dict(json.loads(path.read_text()),head=self.head)))
        with patch.object(harness,'STATE',self.state),patch.dict(os.environ,BEESKY_BASE='main'):
            for mode in (False,True):
                result=harness.check(mode)
                self.assertEqual(result['status'],'BLOCKED')
                self.assertIn('file-write',str(result['issues']))
                self.assertNotIn('fixture-value',str(result))

    def test_detectors(self):
        for path,line in [('a.ts','fs.writeFileSync("a.json", data)'),
                          ('b.py','with open("a.json","w") as stream: pass'),
                          ('s.js','localStorage.setItem("orders",data)'),
                          ('x.cs','File.WriteAllText("a.json", rows);'),
                          ('deploy.yml','run: docker compose down -v'),
                          ('reset.sh','npx prisma migrate reset')]:
            with self.subTest(path=path):
                self.assertTrue(list(signals(path,line)))
        self.assertFalse(list(signals('app.py','json.dumps(row)\nopen("config.json","r")')))

    def test_multiline_open_and_alerts(self):
        self.assertTrue(list(signals('save.py','open(\n  path,\n  mode="w"\n)')))
        for key,change in [('write_failure',dict(file_fallback=True)),
                           ('scheduled_backup',dict(encrypted=False)),
                           ('backup_alert',dict(stale_alert=False))]:
            self.complete()
            self.report(key,**change)
            self.assertEqual(self.result()['status'],'BLOCKED')

    def test_explanation_required_for_export(self):
        Path('export.js').write_text('fs.writeFile("report.json", data)')
        git('add','export.js')
        git('-c','user.name=Demo','-c','user.email=test@example.org','commit','-qm','export')
        self.head=git('rev-parse','HEAD').strip()
        self.paths.append('export.js')
        self.doc.update(head=self.head)
        item=self.result()['findings'][0]
        self.assertEqual(self.result()['status'],'BLOCKED')
        self.doc['decisions'][item['key']]=dict(purpose='export',reason='derived download')
        self.assertEqual(self.result()['issues'],[])

    def test_missing_stale_self_review_and_stateless(self):
        self.file.unlink()
        self.assertEqual(assess(self.state,self.task,self.head,self.paths)['status'],'BLOCKED')
        for field,value in [('reviewer',self.task['author']),('approved',False),('head','old'),('scope','')]:
            with patch.dict(self.doc,{field:value}):
                self.assertEqual(self.result()['status'],'BLOCKED')
        self.task['persistent']=True
        self.assertEqual(self.result()['status'],'BLOCKED')

    def test_missing_checks_and_migration(self):
        self.complete()
        self.assertEqual(self.result()['issues'],[])
        for key in CHECKS:
            with patch.dict(self.doc['reports'],{key:''}):
                self.assertEqual(self.result()['status'],'BLOCKED')
        self.doc.update(migration=True)
        self.assertEqual(len(self.result()['issues']),2)
        for key in ('migration_retry','reconciliation'):
            self.report(key)
        self.assertEqual(self.result()['issues'],[])

    def test_tampering_and_recovery_failures(self):
        self.complete()
        for changes in [dict(passed=False),dict(head='old'),dict(backup_id='wrong'),
                        dict(isolated=False),dict(snapshot='a'*64),dict(restore_seconds=11),dict(loss_seconds=1)]:
            self.report('isolated_restore',**changes)
            self.assertEqual(self.result()['status'],'BLOCKED')
        self.report('isolated_restore')
        (self.folder/'db_commit.json').write_text('{}')
        self.assertEqual(self.result()['status'],'BLOCKED')

    def test_real_sqlite_readback_and_restore(self):
        self.complete()
        db=self.root/'app.db'
        con=sqlite3.connect(db)
        con.execute('CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT)')
        con.execute("INSERT INTO customers VALUES (1, 'test')")
        con.execute("UPDATE customers SET name='updated' WHERE id=1")
        con.commit()
        con.close()

        def digest(path):
            data=subprocess.check_output([sys.executable,'-c',
                'import sqlite3,sys;print(sqlite3.connect(sys.argv[1]).execute("SELECT * FROM customers ORDER BY id").fetchall())',str(path)])
            return hashlib.sha256(data).hexdigest()

        self.digest=digest(db)
        self.report('db_commit')
        self.report('recreate_readback',snapshot=digest(db))
        restored=self.root/'isolated.db'
        src=sqlite3.connect(db)
        dst=sqlite3.connect(restored)
        src.backup(dst)
        src.close()
        dst.close()
        self.report('isolated_restore',snapshot=digest(restored))
        self.assertEqual(self.result()['issues'],[])
        dst=sqlite3.connect(restored)
        dst.execute('DELETE FROM customers')
        dst.commit()
        dst.close()
        self.report('isolated_restore',snapshot=digest(restored))
        self.assertEqual(self.result()['status'],'BLOCKED')
