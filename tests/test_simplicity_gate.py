import unittest

from simplicity import review_gate


class SimplicityGate(unittest.TestCase):
    def setUp(self):
        self.report = dict(status='partial',
                           warnings=[dict(rule='length', path='a.py', line=51)],
                           skipped=['large.ts'])
        self.review = dict(by='reviewer')
        self.head = 'a' * 40

    def gate(self, base='base', head=None, task='TASK'):
        return review_gate(self.report, base, head or self.head, task, self.review)

    def accept(self):
        self.review['simplicity'] = dict(
            report_digest=self.gate()['report_digest'],
            decisions=[dict(decision='accepted', reason='Necessary for current requirement',
                            evidence='Reviewed call sites and test result'),
                       dict(decision='accepted', reason='Manually inspected skipped source',
                            evidence='Compared complete diff')])

    def test_clean_no_new_record_required(self):
        self.report = dict(status='complete', warnings=[], skipped=[])
        self.assertEqual(self.gate()['status'], 'PASS')
        self.assertIsNone(self.gate()['receipt'])

    def test_warning_and_skipped_need_disposition(self):
        self.assertEqual(self.gate()['status'], 'BLOCKED')
        self.accept()
        self.assertEqual(self.gate()['status'], 'PASS')
        self.assertTrue(self.gate()['receipt'])
        self.review['simplicity']['decisions'].pop()
        self.assertEqual(self.gate()['status'], 'BLOCKED')

    def test_confirmed_defect_fails_missing_evidence_blocks(self):
        self.accept()
        decision = self.review['simplicity']['decisions'][0]
        decision['decision'] = 'changes_required'
        self.assertEqual(self.gate()['status'], 'FAILED')
        self.assertIsNone(self.gate()['receipt'])
        decision['evidence'] = ' '
        self.assertEqual(self.gate()['status'], 'BLOCKED')

    def test_stale_review_cannot_pass(self):
        self.accept()
        self.assertEqual(self.gate(base='new-base')['status'], 'BLOCKED')
        self.assertEqual(self.gate(head='b'*40)['status'], 'BLOCKED')
        self.assertEqual(self.gate(task='OTHER')['status'], 'BLOCKED')
        self.report['warnings'][0]['line'] += 1
        self.assertEqual(self.gate()['status'], 'BLOCKED')

    def test_unavailable_cannot_be_overridden(self):
        self.report['status'] = 'unavailable'
        self.accept()
        self.assertEqual(self.gate()['status'], 'BLOCKED')

    def test_receipt_changes_with_reason_or_reviewer(self):
        self.accept()
        original = self.gate()['receipt']
        self.review['simplicity']['decisions'][0]['reason'] = 'Different justification'
        self.assertNotEqual(original, self.gate()['receipt'])
        changed = self.gate()['receipt']
        self.review['by'] = 'another'
        self.assertNotEqual(changed, self.gate()['receipt'])

