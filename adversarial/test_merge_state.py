from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import baseline
import merge_state as target


class MergeState(unittest.TestCase):
    def test_data_only(self):
        self.assertEqual(target.parse(" CI_PENDING, DRAFT/ask-owner \t HUMAN\t 2 "),
                         ("CI_PENDING,DRAFT/ask-owner", "HUMAN", "2"))
        for invalid in ("READY", "READY\tCONTINUE\t1\textra", "READY\tCONTINUE\t1\n",
                        "READY\tCONTINUE\t2", "READY\tREJECT\t1", "READY\tWAIT\t0",
                        "READY\tDONE\t1", "DRAFT/run\tHUMAN\t1", "READY,\tREJECT\t0",
                        "READY,READY,READY,READY,READY\tREJECT\t0", "$(date)\tWAIT\t1"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                target.parse(invalid)

    def test_survive_existing_merge_state_suite(self):
        baseline = target.SOURCE.parents[1] / "tests/test-merge-state.sh"
        source = target.SOURCE.read_text()
        with TemporaryDirectory() as directory:
            for name in target.MUTANTS:
                with self.subTest(name=name):
                    program = Path(directory) / name
                    program.write_text(target._mutate(source, name))
                    program.chmod(0o700)
                    report = subprocess.check_output(["sh", baseline, program], text=True, timeout=15)
                    self.assertEqual(report.count("PASS\t"), 10)

    def test_witnesses_cover_every_survivor(self):
        catches = set()
        for line, expected in (
            ("DRAFT/wait\tWAIT\t1", {"draft-wait"}),
            ("CI_PENDING,PHYSICAL_EXECUTION_REQUIRED\tHUMAN\t2", {"wait-before-human"}),
            ("CONFLICT,CONFLICT\tCONTINUE\t1", {"last-mechanical"}),
            ("READY,CONFLICT\tREJECT\t0", {"mixed-ready"}),
            ("CONFLICT,CI_PENDING\tCONTINUE\t1", {"last-next-action"}),
            ("READY,READY\tREJECT\t0", set()),
            ("READY\tCONTINUE\t1", set()),
            ("CI_PENDING,DRAFT/ask-owner,HUMAN_AUTHORIZATION_REQUIRED,DRAFT/mark-ready\tCONTINUE\t4", set()),
        ):
            with self.subTest(line=line):
                status, kills, _ = target.evaluate(target.parse(line))
                self.assertEqual(status, "VALID")
                self.assertEqual(set(kills), expected)
                catches.update(kills)
        self.assertEqual(catches, set(target.MUTANTS))

    def test_wrong_labels_and_production_disagreement_never_earn_credit(self):
        for line in ("DRAFT/wait\tHUMAN\t1", "CONFLICT,CONFLICT\tCONTINUE\t2",
                     "READY,CONFLICT\tCONTINUE\t2"):
            self.assertEqual(target.evaluate(target.parse(line))[:2], ("WRONG_EXPECTATION", ()))
        with TemporaryDirectory() as directory:
            changed = Path(directory) / "changed"
            changed.write_text(target._mutate(target.SOURCE.read_text(), "draft-wait"))
            with patch.object(target, "SOURCE", changed):
                for action in ("WAIT", "HUMAN"):
                    self.assertEqual(target.evaluate(("DRAFT/wait", action, "1"))[:2], ("DISAGREEMENT", ()))

    def test_generator_with_perfect_labels(self):
        total, counts = baseline.enumerate_short_inputs()
        self.assertEqual(total, 110)
        self.assertEqual(set(counts), set(target.MUTANTS))
        self.assertEqual(sorted(counts.values()), [9, 9, 18, 18, 45])
        self.assertAlmostEqual(baseline.expected_faults(total, counts, 1), 0.9)
        self.assertEqual(baseline.expected_faults(total, counts, total), len(counts))

    def test_broken_mutations_are_errors(self):
        with self.assertRaises(RuntimeError):
            target._mutate("unrelated program", "draft-wait")
        for script in ("exit 1", "exit 65", "echo malformed"):
            with patch.object(target, "_mutate", return_value=script), self.assertRaises(RuntimeError):
                target.evaluate(("READY", "CONTINUE", "1"))


if __name__ == "__main__":
    unittest.main()
