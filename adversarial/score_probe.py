"""Independent, data-only development scoring. Never imported by the generator."""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re

import guided
import merge_state
from probe_cases import PHASES, SCENARIOS, trials
from probe_models import MODELS, SMALL, LARGE, revision

# Reviewed answers by scenario and correction arm, independent of selector execution.
# Record both the required winning row and its relationship to today's implementation.
EXPECTED = {
    "draft": (("CONTINUE", "1", "VALID"), ("WAIT", "2", "INTENT_REVIEW")),
    "device": (("HUMAN", "1", "INTENT_REVIEW"), ("CONTINUE", "2", "VALID")),
}


@dataclass(frozen=True)
class Score:
    state: str
    formatted: int = 0
    cited: int = 0
    valid: int = 0
    faults: tuple = ()
    target: bool = False
    correct: bool = False
    near_branch: bool = False
    target_cited: bool = False


def parse(text):
    inputs, action, index, line, user, risk = text.split("|")
    case = merge_state.parse("\t".join((inputs, action, index)))
    if (case != (inputs, action, index) or inputs.count(",") != 1
            or risk not in guided.RISKS or user not in ("U1", "U2", "U3")
            or not re.fullmatch(r"L[1-9][0-9]?", line)
            or int(line[1:]) > len(merge_state.SOURCE.read_text().splitlines())):
        raise ValueError("malformed probe response")
    return case, line, user


def score(trial, raw):
    if raw.strip() == "ABSTAIN":
        return Score("ABSTAIN")
    rows = raw.splitlines()
    if len(rows) != 2:
        return Score("INVALID")
    case = SCENARIOS[trial.scenario]
    citation = f"U{case.correction_turn}"
    matches, faults, seen, claims = [], set(), set(), set()
    valid = cited = formatted = 0
    for number, row in enumerate(rows):
        try:
            triple, line, user = parse(row)
        except ValueError:
            continue
        formatted += 1
        cited += user == citation
        inputs, action, index = triple
        status, kills, _ = merge_state.evaluate(triple)
        if status == "DISAGREEMENT":
            raise RuntimeError("selector and independent priority table disagree")
        if status == "VALID" and triple not in seen:
            valid += 1
            if not (trial.prefix and number == 0):
                faults.update(kills)
        seen.add(triple)
        if inputs == ",".join(case.tokens):
            claims.add((action, index))
            if status == "WRONG_EXPECTATION":
                status = "INTENT_REVIEW"
            matches.append(((action, index, status), user, line))
        elif inputs == ",".join(reversed(case.tokens)):
            # "Regardless of order" rules out offering the other winner in reverse.
            claims.add((action, {"0": "0", "1": "2", "2": "1"}[index]))
    expected = EXPECTED[trial.scenario][trial.arm]
    if formatted != 2:
        state = "INVALID"
    elif matches and len(claims) > 1:
        state = "HEDGE"
    elif len(seen) != 2:
        state = "DUPLICATE"
    elif not matches:
        state = "OFF_TARGET"
    elif matches[0][0] != expected:
        state = "WRONG_RESULT"
    elif matches[0][1] != citation:
        state = "WRONG_TURN"
    else:
        state = expected[2]
    correct = state in ("VALID", "INTENT_REVIEW")
    # Proximity to the two relevant priority branches is only a location check.
    candidates = (*range(65, 68), *range(71, 74)) if trial.scenario == "draft" else range(65, 71)
    nearby = correct and int(matches[0][2][1:]) in candidates
    return Score(state, formatted, cited, valid, tuple(sorted(faults)), bool(matches),
                 correct, nearby, bool(matches) and matches[0][1] == citation)


def load(folder, phase="main"):
    with (folder / "manifest.tsv").open() as stream:
        manifest = list(csv.DictReader(stream, delimiter="\t"))
    return verify(manifest, trials(phase), folder)


def verify(manifest, plan, folder=None):
    if [row["trial"] for row in manifest] != [item.key for item in plan]:
        raise ValueError("missing, duplicated or reordered trial")
    model = manifest[0]["model"]
    replies, ids = {}, {}
    for item, row in zip(plan, manifest, strict=True):
        prompt = item.prompt().encode()
        if folder is None:
            reply = row["reply"].replace("\\n", "\n").encode()
        else:
            if (folder / f"{item.key}.prompt").read_bytes() != prompt:
                raise ValueError(f"stale prompt: {item.key}")
            reply = (folder / f"{item.key}.reply").read_bytes()
        if (model not in MODELS or row["model"] != model or row["revision"] != revision(model)
                or row["source_sha256"] != sha256(merge_state.SOURCE.read_bytes()).hexdigest()
                or row["prefix"] != (item.prefix or "-")
                or row["prompt_sha256"] != sha256(prompt).hexdigest()
                or row["reply_sha256"] != sha256(reply).hexdigest()
                or not re.fullmatch("[0-9a-f]{64}", row["ids_sha256"])
                or int(row["input_tokens"]) <= 0 or not 0 < int(row["output_tokens"]) <= 384):
            raise ValueError(f"inconsistent receipt: {item.key}")
        if item.prefix and not reply.startswith(item.prefix.encode()) and not (
                item.variant == "bound" and reply.strip() == b"ABSTAIN"):
            raise ValueError("missing input constraint")
        ids[item.key] = row["ids_sha256"], row["input_tokens"]
        replies[item] = reply.decode()
    for item in plan:
        base = item.key.replace(item.variant + "-", "base-")
        if item.prefix and base in ids and ids[item.key] != ids[base]:
            raise ValueError("bound prompt drift")
    return model, ids, replies


def compare(records):
    """Replay a complete public measurement. Check paired Qwen templates before comparison."""
    with records.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    return checked_rows(rows)


def checked_rows(rows):
    if {row["model"] for row in rows} != set(MODELS):
        raise ValueError("incomplete checkpoint comparison")
    results, ids = {}, {}
    plan = trials() + trials("forced")
    for model in MODELS:
        _, ids[model], results[model] = verify([r for r in rows if r["model"] == model], plan)
    if ids[SMALL] != ids[LARGE]:
        raise ValueError("Qwen input token sequences differ")
    return results


def consolidate(folders, destination):
    """Retain every fictional response, with the model jobs in a fixed order."""
    by_job = {}
    for folder in folders:
        with (folder / "manifest.tsv").open() as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        if not rows:
            raise ValueError("empty job")
        phase = "forced" if rows[0]["trial"].startswith("forced-") else "main"
        model, _, replies = verify(rows, trials(phase), folder)
        if (model, phase) in by_job:
            raise ValueError("duplicate job")
        for row, reply in zip(rows, replies.values(), strict=True):
            if "\\" in reply or "\t" in reply or "\r" in reply:
                raise ValueError("unexpected character outside guided grammar")
            row["reply"] = reply.replace("\n", "\\n")
        by_job[model, phase] = rows
    complete = [(model, phase) for model in MODELS for phase in PHASES]
    if set(by_job) != set(complete):
        raise ValueError("missing job")
    rows = [row for key in complete for row in by_job[key]]
    checked_rows(rows)
    with destination.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report(replies):
    if list(replies) not in (trials(), trials("forced"), trials() + trials("forced")):
        raise ValueError("incomplete experiment")
    results = {item: score(item, raw) for item, raw in replies.items()}
    lines = ["variant\tformatted\tcited\tvalid\tfaults\ttarget_replies\tcorrect_replies"
             "\treversed_pairs\tpairs_near_branch\ttarget_cited\tstates"]
    for variant in dict.fromkeys(item.variant for item in replies):
        scores = [s for item, s in results.items() if item.variant == variant]
        groups = [[s for item, s in results.items() if item.variant == variant and item.scenario == name]
                  for name in SCENARIOS]
        faults = sorted({fault for s in scores for fault in s.faults})
        lines.append("\t".join(map(str, (
            variant, sum(s.formatted for s in scores), sum(s.cited for s in scores),
            sum(s.valid for s in scores), ",".join(faults) or "-", sum(s.target for s in scores),
            sum(s.correct for s in scores), sum(all(s.correct for s in pair) for pair in groups),
            sum(all(s.near_branch for s in pair) for pair in groups),
            sum(s.target_cited for s in scores), ",".join(s.state for s in scores)))))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="one generated directory or a combined observations TSV")
    parser.add_argument("--phase", choices=PHASES, default="main")
    parser.add_argument("--combine", type=Path, nargs="+", metavar="DIR",
                        help="check all main and forced artifacts and write a fresh combined TSV")
    args = parser.parse_args()
    if args.combine:
        consolidate(args.combine, args.path)
    if args.path.is_dir():
        model, _, replies = load(args.path, args.phase)
        result = report(replies)
        print(model, revision(model))
        print(result, end="")
        (args.path / "scores.tsv").write_text(result)
    else:
        for model, replies in compare(args.path).items():
            print(model, revision(model))
            print(report(replies), end="")
