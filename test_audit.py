import unittest
from pathlib import Path
from copy import deepcopy

from bench import load, sha
from compile_speed import LOCK
from validate import audit
from speed import trial


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.record = load('results.json')['trials']['panel']['record']

    def test_complete(self):
        self.assertEqual(audit(self.record)['wall']['median'],self.record['wall']['median'])

    def test_wrong_order(self):
        self.record['observations'].reverse()
        with self.assertRaises(ValueError): audit(self.record)

    def test_dropped_pair(self):
        self.record['observations'] = self.record['observations'][:-2]
        with self.assertRaises(ValueError): audit(self.record)

    def test_wrong_hash(self):
        self.record['observations'][1]['sha256'] = 'c' * 64
        with self.assertRaises(ValueError): audit(self.record)

    def test_changed_flags(self):
        self.record['flags'].append('--no-sao')
        with self.assertRaises(ValueError): audit(self.record)

    def test_modified_summary(self):
        self.record['cpu']['median'] += 0.1
        with self.assertRaises(ValueError): audit(self.record)

    def test_bad_times(self):
        for value in [0,-1,float('nan'),float('inf')]:
            r = deepcopy(self.record)
            r['observations'][0]['cpu'] = value
            with self.assertRaises(ValueError): audit(r)

    def test_prohibits_ranking(self):
        self.record['ranking_eligible'] = True
        with self.assertRaises(ValueError): audit(self.record)

    def test_skip_pair(self):
        self.record['observations'][3]['warmup'] = True
        with self.assertRaises(ValueError): audit(self.record)

    def test_patch_lock(self):
        for name,digest in LOCK.items():
            self.assertEqual(sha(Path('.')/(name+'.patch')),digest)

    def test_unrecognised_program(self):
        with self.assertRaises(ValueError):
            trial('../x','panel','medium',100,22,4,'bad')

    def test_release(self):
        from report import verify
        self.assertEqual(len(list(verify(load('results.json')))),7)

    def test_counts(self):
        from report import work_table
        doc = load('results.json')
        counts = load('work.json')
        work_table(doc,counts)
        counts['river']['intra'] += counts['river']['ref']
        with self.assertRaises(ValueError): work_table(doc,counts)
