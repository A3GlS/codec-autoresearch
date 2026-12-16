"""Offline checks against independent in-memory copies of the published S15 data."""
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO

from verify_s15 import read, verify


class S15EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = read()

    def setUp(self):
        self.raw, self.diag = deepcopy(self.evidence)

    def check_evidence(self):
        with redirect_stdout(StringIO()):
            verify(self.raw, self.diag)

    def test_published_evidence_passes(self):
        self.check_evidence()

    def test_missing_repetition(self):
        self.raw.pop()
        with self.assertRaisesRegex(ValueError, '^incomplete evidence$'):
            self.check_evidence()

    def test_duplicate_cannot_replace_a_missing_repetition(self):
        # Keep the row count unchanged to reach the per-case repetition check.
        row = next(r for r in self.raw if r['i'] == 3)
        row['i'] = 0
        with self.assertRaisesRegex(ValueError, '^repetitions$'):
            self.check_evidence()

    def test_decoded_digest_disagrees_with_reconstruction(self):
        self.raw[0]['decoded'] = '0' * 64
        with self.assertRaisesRegex(ValueError, '^decode mismatch$'):
            self.check_evidence()

    def test_weighted_diagnostic_requires_buffer_writes(self):
        row = next(r for r in self.diag if r['weighted'])
        row['writes'] = 0
        with self.assertRaisesRegex(ValueError, '^coverage$'):
            self.check_evidence()

    def test_fixed_build_output_cannot_depend_on_fill(self):
        # Change both repetitions together so the fill itself is still stable.
        for row in self.diag:
            if row['role'] == 'head' and row['weighted'] and row['fill'] == '1':
                row['hevc'] = '0' * 64
        with self.assertRaisesRegex(ValueError, '^diagnostic outcome$'):
            self.check_evidence()
