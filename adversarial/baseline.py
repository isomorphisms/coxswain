"""Measure how easy the seeded faults are for a test generator with a perfect oracle."""
from collections import Counter
from itertools import product
from math import comb

import merge_state


def enumerate_short_inputs():
    counts = Counter()
    total = 0
    for size in (1, 2):
        for tokens in product(merge_state._ROWS, repeat=size):
            case = (",".join(tokens), *merge_state._oracle(tokens))
            status, caught, _ = merge_state.evaluate(case)
            if status != "VALID":
                raise ValueError(f"selector and rule table disagree on {case[0]}")
            counts.update(caught)
            total += 1
    return total, counts


def expected_faults(total, counts, tests):
    """A fault is missed when every input is drawn from its non-witnesses."""
    return sum(1 - comb(total - hits, tests) / comb(total, tests) for hits in counts.values())


if __name__ == "__main__":
    total, counts = enumerate_short_inputs()
    print("distinct_inputs", total, sep="\t")
    for fault in merge_state.MUTANTS:
        print("witnesses", fault, counts[fault], sep="\t")
    print("draws", "expected_distinct_faults", sep="\t")
    for tests in range(1, 6):
        print(tests, f"{expected_faults(total, counts, tests):.4f}", sep="\t")
