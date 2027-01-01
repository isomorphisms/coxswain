from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

import replay
import run


class AuthorTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.task = Mock(limit=5)

    def test_replay_open_model_witnesses(self):
        cases = Path(__file__).with_name("model-witnesses.tsv")
        self.assertEqual(replay.replay(cases), (2, ("last-next-action", "mixed-ready")))
        # Catch a silent swap of the two authors' attributions.
        for row, fault in zip(cases.read_text().splitlines(), ("last-next-action", "mixed-ready"), strict=True):
            status, caught, _ = run.merge_state.evaluate(run.merge_state.parse(row))
            self.assertEqual((status, caught), ("VALID", (fault,)))

    def test_earns_credit_only_for_verified_rows(self):
        batch = run.Results(self.folder, self.task, "logic", False)
        good = "CONFLICT,CI_PENDING|CONTINUE|1|L63|-|next action may come from last row"
        batch.grade("\n".join((good, good, "READY|WAIT|1|L1|-|wrong action", "bad")), 1)
        self.assertEqual(batch.counts, dict(VALID=1, DUPLICATE=1, WRONG_EXPECTATION=1, INVALID=1))
        self.assertEqual(batch.caught, {"last-next-action"})
        path = self.folder / "cases.tsv"
        path.write_text("\n".join(batch.valid))
        self.assertEqual(replay.replay(path), (1, ("last-next-action",)))
        path.write_text("CONFLICT,CI_PENDING\tWAIT\t2")
        with self.assertRaises(ValueError):
            replay.replay(path)

    def test_conflict_with_intent_is_visible_and_unscored(self):
        batch = run.Results(self.folder, self.task, "intent", False)
        batch.grade("CONFLICT,CONFLICT|CONTINUE|2|L55|U2|newest is required", 1)
        self.assertEqual(batch.counts, {"INTENT_REVIEW": 1})
        self.assertFalse(batch.valid or batch.caught)
        self.assertIn("newest is required", (self.folder / "tests-1.tsv").read_text())

    def test_arbitrary_code_stays_inert_and_unverified(self):
        batch = run.Results(self.folder, self.task, "intent", True)
        marker = self.folder / "ran"
        batch.grade(f"L8|U3|an off by one\nopen({str(marker)!r}, 'w')", 1)
        self.assertEqual(batch.counts, {"UNVERIFIED": 1})
        self.assertFalse(marker.exists())
        self.assertTrue((self.folder / "proposal.txt").exists())

    def test_refusal_and_budget(self):
        batch = run.Results(self.folder, self.task, "logic", False)
        batch.grade("ABSTAIN", 1)
        batch.grade("READY|CONTINUE|1|L1|-|long\n" * 6, 2)
        self.assertEqual(batch.counts, {"ABSTAIN": 1, "INVALID": 1})

    def test_model_routing(self):
        for model in (*run.merge_models.CHAT, *run.cpu_receiver.MODELS):
            repo, pin, argv = run.receiver(model)
            self.assertRegex(pin, "^[a-f0-9]{40}$")
            self.assertIn("/", repo)
            self.assertEqual(argv[-1], model)
            self.assertTrue(Path(argv[2]).is_absolute())
        with self.assertRaises(ValueError):
            run.receiver("merge-decision-4b")
