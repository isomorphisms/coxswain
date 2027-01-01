import unittest

import guided
from merge_state import SOURCE, _ROWS


class Characters:
    def encode(self, text, *, add_special_tokens):
        if add_special_tokens:
            raise AssertionError("unexpected chat tokens in a field")
        return list(text.encode("ascii"))


class Guided(unittest.TestCase):
    prompt = [5, 6, 7]
    eos = 0
    row = "CI_PENDING,CONFLICT|CONTINUE|2|L1|U2|wrong action\n"

    def setUp(self):
        self.allowed = guided.constraint(Characters(), len(self.prompt), self.eos, users=2)

    def after(self, text):
        return self.allowed(0, self.prompt + list(text.encode("ascii")))

    def test_every_ordered_pair_has_the_same_answer_choices(self):
        for first in _ROWS:
            for second in _ROWS:
                prefix = f"{first},{second}|"
                self.assertEqual(set(self.after(prefix)), set(b"CHWR"))
                for action in ("CONTINUE", "HUMAN", "WAIT", "REJECT"):
                    options = self.after(prefix + action + "|")
                    self.assertEqual(set(options), set(b"0" if action == "REJECT" else b"12"))

    def test_two_rows_or_abstain(self):
        wrong = self.row.replace("CONTINUE|2", "WAIT|1").replace("U2", "U1")
        for text in ("ABSTAIN", self.row + wrong, wrong + self.row):
            for offset, token in enumerate(text.encode("ascii")):
                options = self.after(text[:offset])
                self.assertIn(token, options)
                self.assertNotIn(self.eos, options)
            self.assertEqual(self.after(text), [self.eos])
        self.assertNotIn(ord("A"), self.after(self.row))

    def test_only_available_references(self):
        start = "READY,CONFLICT|REJECT|0|"
        self.assertEqual(self.after(start), [ord("L")])
        self.assertNotIn(ord("0"), self.after(start + "L"))
        lines = len(SOURCE.read_text().splitlines())
        self.assertEqual(self.after(start + f"L{lines}|"), [ord("U")])
        with self.assertRaises(KeyError):
            self.after(start + f"L{lines + 1}|")
        self.assertEqual(set(self.after(start + "L1|U")), set(b"12"))
        self.allowed = guided.constraint(Characters(), len(self.prompt), self.eos, users=0)
        self.assertEqual(self.after(start + "L1|"), [ord("-")])
        for risk in guided.RISKS:
            self.assertEqual(self.after(start + "L1|-|" + risk), [ord("\n")])
