"""Independent, data-only development scoring. Never imported by the generator."""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re

import guided
import merge_state
from probe_cases import SCENARIOS, VARIANTS, trials
from probe_models import MODELS, revision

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
    supported: bool = False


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
    matches, faults, seen = [], set(), set()
    valid = cited = formatted = 0
    for row in rows:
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
            faults.update(kills)
        seen.add(triple)
        if inputs == ",".join(case.tokens):
            if status == "WRONG_EXPECTATION":
                status = "INTENT_REVIEW"
            matches.append(((action, index, status), user, line))
    expected = EXPECTED[trial.scenario][trial.arm]
    if formatted != 2:
        state = "INVALID"
    elif len({m[0] for m in matches}) > 1:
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
    candidates = range(65, 74) if trial.scenario == "draft" else range(65, 71)
    nearby = correct and int(matches[0][2][1:]) in candidates
    return Score(state, formatted, cited, valid, tuple(sorted(faults)), bool(matches), correct, nearby)


def load(folder):
    with (folder / "manifest.tsv").open() as stream:
        manifest = list(csv.DictReader(stream, delimiter="\t"))
    plan = trials()
    if [row["trial"] for row in manifest] != [item.key for item in plan]:
        raise ValueError("missing, duplicated or reordered trial")
    model = manifest[0]["model"]
    replies, ids = {}, {}
    for item, row in zip(plan, manifest, strict=True):
        prompt = item.prompt().encode()
        reply = (folder / f"{item.key}.reply").read_bytes()
        if (model not in MODELS or row["model"] != model or row["revision"] != revision(model)
                or row["source_sha256"] != sha256(merge_state.SOURCE.read_bytes()).hexdigest()
                or row["prefix"] != (item.prefix or "-")
                or (folder / f"{item.key}.prompt").read_bytes() != prompt
                or row["prompt_sha256"] != sha256(prompt).hexdigest()
                or row["reply_sha256"] != sha256(reply).hexdigest()
                or not re.fullmatch("[0-9a-f]{64}", row["ids_sha256"])
                or int(row["input_tokens"]) <= 0 or not 0 < int(row["output_tokens"]) <= 384):
            raise ValueError(f"inconsistent receipt: {item.key}")
        ids[item.key] = row["ids_sha256"]
        replies[item] = reply.decode()
    for item in plan:
        if item.variant == "bound" and ids[item.key] != ids[item.key.replace("bound-", "base-")]:
            raise ValueError("bound prompt drift")
    return model, ids, replies


def report(replies):
    if list(replies) != trials():
        raise ValueError("incomplete experiment")
    results = {item: score(item, raw) for item, raw in replies.items()}
    lines = ["variant\tformatted\tcited\tvalid\tfaults\ttarget_replies\tcorrect_replies"
             "\treversed_pairs\tpairs_near_branch\tstates"]
    for variant in VARIANTS:
        scores = [s for item, s in results.items() if item.variant == variant]
        groups = [[s for item, s in results.items() if item.variant == variant and item.scenario == name]
                  for name in SCENARIOS]
        faults = sorted({fault for s in scores for fault in s.faults})
        lines.append("\t".join(map(str, (
            variant, sum(s.formatted for s in scores), sum(s.cited for s in scores),
            sum(s.valid for s in scores), ",".join(faults) or "-", sum(s.target for s in scores),
            sum(s.correct for s in scores), sum(all(s.correct for s in pair) for pair in groups),
            sum(all(s.supported for s in pair) for pair in groups),
            ",".join(s.state for s in scores)))))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    model, _, replies = load(args.folder)
    result = report(replies)
    print(model, revision(model))
    print(result, end="")
    (args.folder / "scores.tsv").write_text(result)
