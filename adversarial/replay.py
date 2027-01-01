"""Recheck accepted merge-state cases on the current selector without a model."""
from pathlib import Path
import sys

import merge_state


def replay(path):
    cases = path.read_text(encoding="ascii").splitlines()
    if not 1 <= len(cases) <= 5:
        raise ValueError("expected one generated batch of 1 to 5 tests")
    caught = set()
    for number, line in enumerate(cases, 1):
        status, kills, _ = merge_state.evaluate(merge_state.parse(line))
        if status != "VALID":
            raise ValueError(f"case {number} failed ({status})")
        caught.update(kills)
    return len(cases), tuple(sorted(caught))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: replay.py CASES.tsv")
    count, names = replay(Path(sys.argv[1]))
    print("passed", count, "caught", len(names), *names, sep="\t")
