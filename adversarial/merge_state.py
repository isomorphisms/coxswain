"""Data-only tests of the merge-state selector against an independent priority table."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

SOURCE = Path(__file__).resolve().parents[1] / "bin/cockswain-merge-state"

# Input shorthand expands to code, object kind and next action. Row identifiers
# are distinct even when a case contains the same token twice.
_ROWS = {
    "READY": ("READY", "pr", "merge"),
    "CI_PENDING": ("CI_PENDING", "check", "wait-check"),
    "PHYSICAL_EXECUTION_REQUIRED": ("PHYSICAL_EXECUTION_REQUIRED", "claim", "run-phone-command"),
    "HUMAN_AUTHORIZATION_REQUIRED": ("HUMAN_AUTHORIZATION_REQUIRED", "authorization", "record-authorization"),
    "CONFLICT": ("CONFLICT", "pr", "resolve-conflict"),
    "FOLLOWER_STALE": ("FOLLOWER_STALE", "follower", "supersede-or-reconcile"),
    **{"DRAFT/" + action: ("DRAFT", "promotion", action)
       for action in ("mark-ready", "wait", "hold-draft", "ask-owner")},
}
FORMAT = (
    "INPUTS is 1 to 4 comma-separated input tokens in order. Exact vocabulary "
    + ", ".join(_ROWS) +
    ". ACTION must be CONTINUE, HUMAN, WAIT or REJECT. "
    "INDEX is the 1-based selected input row, or 0 for REJECT."
)
EXISTING = (
    "Existing tests check action and reason for single READY, CI_PENDING, physical, authorization, "
    "DRAFT/mark-ready, DRAFT/hold-draft, DRAFT/ask-owner, FOLLOWER_STALE, AMBIGUOUS, "
    "and the ordered pair PHYSICAL_EXECUTION_REQUIRED,CONFLICT."
)

# Separate, reviewed edits to the real program. Never splice a proposed test into code.
_EDITS = {
    "draft-wait": ('$6=="wait" || ', '', 1),
    "wait-before-human": ('else if (human) {', 'else if (human && !waiting) {', 1),
    "last-mechanical": ('if (mechanical_row=="") mechanical_row=$0', 'mechanical_row=$0', 2),
    "mixed-ready": ('(ready && blocked) || ', '', 1),
    "last-next-action": ('"next_action",field[6]', '"next_action",$6', 1),
}
MUTANTS = tuple(_EDITS)


def parse(line: str) -> tuple[str, str, str]:
    if not isinstance(line, str) or len(line) > 256 or "\n" in line or "\r" in line:
        raise ValueError("expected one short line")
    rows, action, index = (field.strip(" ") for field in line.split("\t"))
    tokens = [token.strip(" ") for token in rows.split(",")]
    if not 1 <= len(tokens) <= 4 or any(token not in _ROWS for token in tokens):
        raise ValueError("invalid input tokens")
    if action not in ("CONTINUE", "HUMAN", "WAIT", "REJECT"):
        raise ValueError("invalid action")
    if index not in (["0"] if action == "REJECT" else list("1234"[:len(tokens)])):
        raise ValueError("invalid row index")
    return ",".join(tokens), action, index


def _oracle(tokens):
    if "READY" in tokens and len(tokens) != 1:
        return "REJECT", "0"
    for action, group in (
        ("CONTINUE", {"READY", "CONFLICT", "FOLLOWER_STALE", "DRAFT/mark-ready"}),
        ("HUMAN", {"PHYSICAL_EXECUTION_REQUIRED", "HUMAN_AUTHORIZATION_REQUIRED", "DRAFT/ask-owner"}),
        ("WAIT", {"CI_PENDING", "DRAFT/wait", "DRAFT/hold-draft"}),
    ):
        for index, token in enumerate(tokens, 1):
            if token in group:
                return action, str(index)
    raise RuntimeError("unclassified merge-state inputs")


def _mutate(source, name):
    old, new, count = _EDITS[name]
    if source.count(old) != count:
        raise RuntimeError(f"review mutation after source change: {name}")
    return source.replace(old, new)


_OUTPUT = ("action", "reason_code", "object_kind", "object_ref", "head", "next_action", "detail")


def _observe(program, inputs):
    result = subprocess.run(["sh", program, inputs], capture_output=True, text=True, timeout=5)
    if (result.returncode == 65 and not result.stdout and
            result.stderr == "cockswain: inconsistent merge-state result\n"):
        return ("REJECT",)
    if result.returncode or result.stderr:
        raise RuntimeError(f"{program.name} failed, exit {result.returncode}")
    fields = [line.split("\t") for line in result.stdout.splitlines()]
    if (any(len(row) != 2 for row in fields) or tuple(row[0] for row in fields) != _OUTPUT
            or fields[0][1] not in ("CONTINUE", "HUMAN", "WAIT", "DONE")):
        raise RuntimeError(f"{program.name} emitted malformed output")
    return tuple(row[1] for row in fields)


def evaluate(case) -> tuple[str, tuple[str, ...], str]:
    inputs, action, index = parse("\t".join(case))
    tokens = inputs.split(",")
    rows = []
    for number, token in enumerate(tokens, 1):
        code, kind, next_action = _ROWS[token]
        status = "READY" if token == "READY" else "BLOCKED"
        rows.append((status, code, kind, f"row-{number}", "1" * 40, next_action, f"detail-{number}"))

    expected, winner = _oracle(tokens)
    reference = ("REJECT",) if winner == "0" else (expected, *rows[int(winner) - 1][1:])
    with TemporaryDirectory() as directory:
        table = Path(directory) / "merge-state.tsv"
        table.write_text("status\tcode\tobject_kind\tobject_ref\thead\taction\tdetail\n"
                         + "".join("\t".join(row) + "\n" for row in rows), encoding="ascii")
        if _observe(SOURCE, table) != reference:
            return "DISAGREEMENT", (), "selector disagrees with reference"
        if (action, index) != (expected, winner):
            return "WRONG_EXPECTATION", (), "wrong action or selected row"
        source = SOURCE.read_text(encoding="utf-8")
        kills = []
        for name in MUTANTS:
            script = Path(directory) / name
            script.write_text(_mutate(source, name), encoding="utf-8")
            if _observe(script, table) != reference:
                kills.append(name)
    return "VALID", tuple(kills), "matches reference"
