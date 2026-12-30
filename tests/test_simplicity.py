import os
import tempfile
import unittest
from pathlib import Path

from core import git, inspect_repo
from simplicity import review


class Simplicity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        git('init', '-q')
        git('config', 'user.name', 'Test')
        git('config', 'user.email', 'test@example.org')
        Path('old.py').write_text('if old: pass\n' * 60)
        self.base = self.commit('before')

    def commit(self, name):
        git('add', '.')
        git('commit', '-qm', name)
        return git('rev-parse', 'HEAD').strip()

    def report(self):
        self.commit('after')
        return review(self.base, *inspect_repo(self.base))

    def test_only_new_lines(self):
        Path('old.py').write_text('if old: pass\n' * 60 + 'result = True\n')
        Path('notes.md').write_text('if ignored\n' * 60)
        self.assertEqual(self.report(), dict(status='complete', warnings=[], skipped=[]))

    def test_independent_blocks_and_literal_paths(self):
        code = ''.join(f'  run_private_{i}();\n' for i in range(6))
        Path('[a].tsx').write_text(code)
        Path('b.ts').write_text('// note\n' + code.strip() + '\n')
        result = self.report()
        self.assertEqual(result['warnings'], [dict(rule='duplicate', path='b.ts', line=2,
                                                 original=dict(path='[a].tsx', line=1))])
        self.assertNotIn('run_private', str(result))

    def test_thresholds_and_overlap(self):
        Path('a.go').write_text('if ok {}\n' * 10)
        Path('b.js').write_text(''.join(f'fn({i})\n' for i in range(391)))
        self.assertEqual([w['rule'] for w in self.report()['warnings']],
                         ['branches', 'length', 'large_change'])

    def test_deleted_and_skipped(self):
        Path('old.py').unlink()
        Path('big.py').write_text('x' * 256001)
        Path('bin.js').write_bytes(b'a\x00b')
        result = self.report()
        self.assertEqual(result, dict(status='partial', warnings=[], skipped=['big.py', 'bin.js']))

    def test_invalid_base(self):
        self.assertEqual(review('missing', self.base, [])['status'], 'unavailable')

    def test_separate_functions_and_string_literals(self):
        code = 'pattern = "if for while case catch except and or && ||"\n'
        for i in range(3):
            code += f'def f{i}(x):\n'
            code += ''.join(f'    if x == {i*5+j}: return x\n' for j in range(5))
        Path('many.py').write_text(code)
        self.assertEqual(self.report()['warnings'], [])

    def test_git_inter_hunk_context_keeps_additions_separate(self):
        git('config', 'diff.interHunkContext', '30')
        middle = ''.join(f'x = {i}\n' for i in range(25))
        target = Path('example.py')
        target.write_text(middle)
        self.base = self.commit('unchanged middle')
        before = ''.join(f'if x == {i}: pass\n' for i in range(5))
        after = ''.join(f'if x == {i}: pass\n' for i in range(5, 15))
        target.write_text(before + middle + after)
        self.assertEqual(self.report()['warnings'],
                         [dict(rule='branches', path='example.py', line=40)])
