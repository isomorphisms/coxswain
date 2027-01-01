"""Verify the diagnostic's input clamp without loading weights."""
import unittest

from probe_cpu import _constraint
from test_guided import Characters


class BatchGrammar(unittest.TestCase):
    def setUp(self):
        self.pair = "CONFLICT,CI_PENDING|"
        self.allowed = _constraint(Characters(), 3, 0, [self.pair, None])

    def after(self, text, batch=0):
        return set(self.allowed(batch, [0, 1, 2] + list(text.encode("ascii"))))

    def test_first_input_only(self):
        self.assertIn(ord("R"), self.after("", batch=1))
        self.assertEqual(self.after(""), set(b"CA"))
        for i in range(1, len(self.pair)):
            self.assertEqual(self.after(self.pair[:i]), {ord(self.pair[i])})
        self.assertEqual(self.after(self.pair), set(b"CHWR"))
        self.assertEqual(self.after(self.pair + "HUMAN|"), set(b"12"))
        self.assertEqual(self.after(self.pair + "HUMAN|1|L1|U"), set(b"123"))
        self.assertIn(ord("R"), self.after(self.pair + "HUMAN|1|L1|U3|wrong row\n"))

    def test_required_case_keeps_every_outcome(self):
        self.allowed = _constraint(Characters(), 3, 0, [self.pair], force=True)
        for i in range(len(self.pair)):
            self.assertEqual(self.after(self.pair[:i]), {ord(self.pair[i])})
        self.assertEqual(self.after(self.pair), set(b"CHWR"))
        self.assertEqual(self.after(self.pair + "HUMAN|"), set(b"12"))

    def test_abstention_and_finished_batch(self):
        for i, token in enumerate(b"ABSTAIN"):
            self.assertIn(token, self.after("ABSTAIN"[:i]))
        for pads in range(4):
            self.assertEqual(self.after("ABSTAIN" + "\x00" * pads), {0})

    def test_no_outcome_or_partial_pair_in_prefix(self):
        for prefix in ("READY", "READY,CONFLICT", "BAD,READY|", self.pair + "HUMAN|"):
            with self.assertRaises(ValueError):
                _constraint(Characters(), 1, 0, [prefix])
