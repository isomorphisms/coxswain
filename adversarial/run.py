"""Ask Pauly Shore for independent code and user-intent regression tests."""
import argparse
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from zipfile import BadZipFile

import cpu_receiver
import merge_state

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))
import merge_models

LIMIT = 5
TABLE = ("Give 1 to {limit} distinct tests. Each line must have six fields separated by |\n"
         "INPUTS|ACTION|INDEX|LINE|USER|RISK\n" + merge_state.FORMAT
         + " No header. For example, the first three fields for one ready row are "
           "READY|CONTINUE|1. Generate different inputs.")
PROPOSAL = ("Write one complete regression test in the project's language. "
            "First line LINE|USER|RISK. Then only the proposed test source, including "
            "concrete input and an assertion. No implementation changes.")


def receiver(model):
    if model in cpu_receiver.MODELS:
        return model, cpu_receiver.revision(model), [
            sys.executable, "-B", str(ROOT / "adversarial/cpu_receiver.py"), model]
    if model not in merge_models.CHAT:
        raise ValueError("unsupported test author")
    repo, revision, _ = merge_models.catalog()[model]
    return repo, revision, [sys.executable, "-B", str(ROOT / "models/merge_models.py"), "reply", model]


class Results:
    """Track attempts and unique witnesses separately. The model never sees our oracle."""

    def __init__(self, output, task, mode, proposal):
        self.output, self.task, self.mode, self.proposal = output, task, mode, proposal
        self.counts = Counter()
        self.cases, self.caught, self.valid = set(), set(), []

    def grade(self, raw, turn):
        if raw.strip() == "ABSTAIN":
            self.counts["ABSTAIN"] += 1
            return
        rows = raw.strip().splitlines()
        if self.proposal:
            try:
                line, user, risk = (part.strip() for part in rows[0].split("|"))
                self.task.check_evidence(self.mode, line, user, risk)
                if not "".join(rows[1:]).strip():
                    raise ValueError("no test body")
            except (ValueError, IndexError):
                self.counts["INVALID"] += 1
                return
            # Deliberately inert. A caller-selected target is data, never an executable plug-in.
            (self.output / "proposal.txt").write_text(raw, encoding="utf-8")
            self.counts["UNVERIFIED"] += 1
            return
        if not 1 <= len(rows) <= self.task.limit:
            self.counts["INVALID"] += 1
            return
        records = ["row\tstatus\tinputs\taction\tindex\tline\tuser\trisk\tfaults"]
        for number, row in enumerate(rows, 1):
            try:
                tokens, action, selected, line, user, risk = (part.strip() for part in row.split("|"))
                self.task.check_evidence(self.mode, line, user, risk)
                case = merge_state.parse("\t".join((tokens, action, selected)))
            except ValueError:
                self.counts["INVALID"] += 1
                records.append(f"{number}\tINVALID" + "\t-" * 7)
                continue
            if case in self.cases:
                status, kills = "DUPLICATE", ()
            else:
                self.cases.add(case)
                status, kills, _ = merge_state.evaluate(case)
                if status == "WRONG_EXPECTATION" and self.mode == "intent":
                    # A disagreement with the policy table may be the very requirement we lost.
                    status = "INTENT_REVIEW"
            if status == "VALID":
                self.valid.append("\t".join(case))
            self.counts[status] += 1
            self.caught.update(kills)
            records.append("\t".join([str(number), status, *case, line, user, risk,
                                      ",".join(kills) or "-"]))
        (self.output / f"tests-{turn}.tsv").write_text("\n".join(records) + "\n", encoding="utf-8")

    def summary(self):
        names = ("VALID", "INVALID", "DUPLICATE", "WRONG_EXPECTATION", "DISAGREEMENT",
                 "INTENT_REVIEW", "UNVERIFIED", "ABSTAIN")
        return [self.mode, *(str(self.counts[k]) for k in names),
                "NA" if self.proposal else str(len(self.caught))]


def run(args, harness):
    if bool(args.archive) != bool(args.conversation):
        raise ValueError("supply an archive and a conversation together")
    if args.tests and not args.source:
        raise ValueError("--tests requires an explicit --source")
    if not args.grease.is_absolute() or not args.grease.is_file():
        raise ValueError("supply the absolute path of Grease")
    repo, pin, command = receiver(args.model)
    source = (args.source or merge_state.SOURCE).read_bytes()
    coverage = (args.tests.read_bytes() if args.tests else b"") if args.source else merge_state.EXISTING.encode()
    if not source.strip():
        raise ValueError("empty source")
    history = harness.History.load(args.archive, args.conversation) if args.archive else None
    modes = (["plain"] if args.control else []) + ["logic"] + (["intent"] if history else [])
    guided = getattr(args, "guided", False)
    schema = PROPOSAL if args.source else TABLE
    if guided:
        if args.source or args.model not in cpu_receiver.MODELS:
            raise ValueError("guided decoding requires a local CPU author and the built-in selector")
        from guided import RISKS
        schema = ("Write two distinct tests. Each must combine two ordered tokens. "
                  "Cover the requested combination first if specified. "
                  "Predict ACTION and INDEX before choosing the most relevant source line. "
                  "Use this exact format for each test, without a header.\n"
                  "TOKEN,TOKEN|ACTION|INDEX|LINE|USER|RISK\n" + merge_state.FORMAT.replace("1 to 4", "exactly 2")
                  + " Choose RISK from " + ", ".join(RISKS) + ".")
    task = harness.Task(source.decode(), coverage.decode(), schema, 2 if guided else LIMIT,
                        args.budget, history)
    # Refuse an oversized intent packet before sending anything, including the logic control.
    prompts = {mode: task.prompt(mode) for mode in modes}
    output = args.output.resolve()
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    if history:
        (output / "sources.tsv").write_text(history.receipt(), encoding="utf-8")
    (output / "run.tsv").write_text(
        f"decoding\t{'guided' if guided else 'free'}\nmodel\t{repo}\nconfigured_revision\t{pin}\nsource_sha256\t{sha256(source).hexdigest()}\n"
        f"coverage_sha256\t{sha256(coverage).hexdigest()}\nbudget\t{args.budget}\n"
        f"intent\t{'REQUESTED' if history else 'NOT_RUN'}\n", encoding="utf-8")
    summary = ["mode\tvalid\tinvalid\tduplicate\twrong\tdisagreement\tintent_review\tunverified\tabstain\tfaults"]
    for mode, data in prompts.items():
        folder = output / mode
        folder.mkdir(mode=0o700)
        result = Results(folder, task, mode, bool(args.source))
        visible = len(history.turns) if mode == "intent" else 0
        delivery = [*command, str(visible)] if guided else command
        for turn in range(1, 3):
            reply = harness.deliver(args.grease, folder, turn, args.budget, data, delivery)
            result.grade(reply, turn)
            if turn == 2 or set(result.counts) != {"INVALID"}:
                break
            # One format repair, never pass raw replies, successful cases or solutions back.
            try:
                data = task.prompt(mode, "Invalid format or reference. Return one correctly formatted test.")
            except ValueError:
                break  # No room for a repair without dropping evidence.
        if result.valid:
            (folder / "cases.tsv").write_text("\n".join(result.valid) + "\n", encoding="ascii")
        summary.append("\t".join(result.summary()))
    report = "\n".join(summary) + "\n"
    (output / "summary.tsv").write_text(report, encoding="utf-8")
    print(report, end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pauly", type=Path, required=True, help="trusted Pauly Shore checkout")
    parser.add_argument("--grease", type=Path, required=True)
    parser.add_argument("--model", choices=(*merge_models.CHAT, *cpu_receiver.MODELS), required=True)
    parser.add_argument("--output", type=Path, required=True, help="fresh private directory")
    parser.add_argument("--source", type=Path, help="other source or diff, for review-only proposals")
    parser.add_argument("--tests", type=Path, help="optional existing tests for that source")
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--conversation")
    parser.add_argument("--control", action="store_true", help="add a plain prompt on the same model")
    parser.add_argument("--guided", action="store_true",
                        help="constrain CPU decoding to two syntactically complete selector tests")
    parser.add_argument("--budget", type=int, default=16384)
    args = parser.parse_args()
    os.umask(0o077)
    sys.path.insert(0, str(args.pauly.resolve() / "adversarial"))
    import pauly_harness
    run(args, pauly_harness)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, BadZipFile, subprocess.SubprocessError, ImportError) as error:
        # Keep paths, prompts, invalid UTF-8 and subprocess arguments private.
        sys.exit(f"adversarial run stopped ({type(error).__name__}), check local inputs and private attempt logs")
