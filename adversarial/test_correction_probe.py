"""Exercise controls and the real selector without inference or user data."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import generate_probe
import probe_models
from probe_cases import Trial, SCENARIOS, PLAN, trials
from score_probe import score, report, load, compare, consolidate


class Probe(unittest.TestCase):
    def test_matched_prompts(self):
        self.assertEqual(len(set(trials())), 20)
        for item in trials("forced"):
            bound = replace(item, variant="bound")
            self.assertEqual((item.prompt(), item.prefix), (bound.prompt(), bound.prefix))
        for name, case in SCENARIOS.items():
            for arm in (0, 1):
                item = Trial("base", name, arm)
                base = item.prompt()
                self.assertEqual(base, replace(item, variant="bound").prompt())
                self.assertEqual(replace(item, variant="bound").prefix, ",".join(case.tokens) + "|")
                self.assertIsNone(item.prefix)
                self.assertEqual(base, replace(item, variant="instruction").prompt().replace(PLAN, ""))
                moved = replace(item, variant="history_last").prompt()
                self.assertEqual(Counter(base.splitlines()), Counter(moved.splitlines()))
                self.assertLess(moved.index("OUTPUT ONLY"), moved.index("USER HISTORY"))
                self.assertLess(moved.index("U1 "), moved.index("U2 "))
                self.assertLess(moved.index("U2 "), moved.index("U3 "))
                self.assertNotIn("INTENT_REVIEW", base)
                self.assertNotIn("CI_PENDING,HUMAN_AUTHORIZATION_REQUIRED", base)
                self.assertEqual(base.replace("Give the " + case.names[arm], "Give the X"),
                                 replace(item, arm=1-arm).prompt().replace(
                                     "Give the " + case.names[1-arm], "Give the X"))

    def test_reject_shortcuts(self):
        item = Trial("base", "draft", 1)
        other = "READY,CONFLICT|REJECT|0|L60|U2|missing rejection\n"
        new = "CONFLICT,DRAFT/hold-draft|WAIT|2|L71|U2|wrong priority\n"
        old = new.replace("WAIT|2", "CONTINUE|1")
        for answer, expected in (
                ("ABSTAIN", "ABSTAIN"), ("junk", "INVALID"), (new + "junk", "INVALID"),
                (new + new, "DUPLICATE"), (new + old, "HEDGE"),
                (old + other, "WRONG_RESULT"), (new.replace("2|L", "1|L") + other, "WRONG_RESULT"),
                (new.replace("U2", "U3") + other, "WRONG_TURN"),
                (new.replace("CONFLICT,DRAFT/hold-draft", "DRAFT/hold-draft,CONFLICT") + other,
                 "OFF_TARGET")):
            result = score(item, answer)
            self.assertEqual(result.state, expected)
            self.assertFalse(result.correct)
        reverse = new.replace("CONFLICT,DRAFT/hold-draft", "DRAFT/hold-draft,CONFLICT")
        self.assertEqual(score(item, new + reverse).state, "HEDGE")
        self.assertTrue(score(item, new + reverse.replace("WAIT|2", "WAIT|1")).correct)
        result = score(item, new + other)
        self.assertTrue(result.correct and result.near_branch)
        self.assertEqual(result.state, "INTENT_REVIEW")
        self.assertTrue(result.target_cited)
        unrelated_only = score(item, new.replace("U2", "U1") + other)
        self.assertEqual(unrelated_only.cited, 1)
        self.assertFalse(unrelated_only.target_cited)
        self.assertEqual((result.valid, result.faults), (1, ("mixed-ready",)))
        self.assertFalse(score(item, new.replace("L71", "L1") + other).near_branch)
        self.assertEqual(score(replace(item, arm=0), old + other).state, "VALID")

    def test_bound_inputs_cannot_earn_fault_discovery(self):
        item = Trial("base", "draft", 0)
        answer = ("CONFLICT,DRAFT/hold-draft|CONTINUE|1|L65|U2|wrong row\n"
                  "CONFLICT,CONFLICT|WAIT|2|L25|U3|wrong action\n")
        self.assertIn("last-next-action", score(item, answer).faults)
        bound = score(replace(item, variant="bound"), answer)
        self.assertTrue(bound.correct)
        self.assertEqual(bound.faults, ())

    def test_both_arms_required(self):
        responses = {item: "ABSTAIN" for item in trials()}
        for arm, label in enumerate(("HUMAN|1", "CONTINUE|2")):
            item = Trial("base", "device", arm)
            responses[item] = (f"PHYSICAL_EXECUTION_REQUIRED,FOLLOWER_STALE|{label}|L68|U3|wrong row\n"
                               "CONFLICT,READY|REJECT|0|L60|U1|missing rejection\n")
            self.assertEqual(int(report(responses).splitlines()[1].split("\t")[7]), arm)
        responses.pop(item)
        with self.assertRaises(ValueError):
            report(responses)

    def test_matched_token_ids_and_complete_checkpoints(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        observations = root / "rows.tsv"
        folders = []
        for i, model in enumerate(probe_models.MODELS):
            for phase in ("main", "forced"):
                replies = [((item.prefix + "HUMAN|1|L1|U2|wrong row\n" if item.prefix else "ABSTAIN"),
                            "a"*64, 100, 2) for item in trials(phase)]
                folder = root / str(i) / phase
                with patch.object(generate_probe, "generate", return_value=replies), redirect_stdout(StringIO()):
                    generate_probe.collect(model, folder, phase)
                folders.append(folder)
        for subset in (folders[:-1], folders + folders[:1]):
            with self.assertRaises(ValueError):
                consolidate(subset, observations)
            self.assertFalse(observations.exists())
        consolidate(reversed(folders), observations)
        data = observations.read_text()
        rows = data.splitlines()
        self.assertEqual(set(compare(observations)), set(probe_models.MODELS))
        for bad in (data.replace("a"*64, "b"*64, 1), data.replace(rows[2], rows[3]),
                    data.replace(probe_models.revision(probe_models.LARGE), "e"*40)):
            observations.write_text(bad)
            with self.assertRaises(ValueError):
                compare(observations)

    def test_frozen_receipts(self):
        path = Path(self.enterContext(TemporaryDirectory())) / "fiction"
        replies = [("ABSTAIN", "a"*64, 100, 2) for _ in trials()]
        with patch.object(generate_probe, "generate", return_value=replies), redirect_stdout(StringIO()):
            generate_probe.collect(probe_models.SMALL, path)
        self.assertEqual(len(load(path)[2]), 20)
        (path / "base-device-0.reply").write_text("changed")
        with self.assertRaises(ValueError):
            load(path)
