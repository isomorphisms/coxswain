"""Constrain the syntax of two merge-state tests without predicting their answers."""
from merge_state import SOURCE, _ROWS

RISKS = ("wrong priority", "wrong row", "wrong action", "unexpected rejection", "missing rejection")


def constraint(tokenizer, prompt_length: int, eos_id: int, users: int):
    """Return a Transformers prefix callback. Reuse each following field across all choices."""
    if prompt_length < 0 or users < 0:
        raise ValueError("invalid prompt or user count")

    def field(strings, tail, root=None):
        if root is None:
            root = {}
        for text in strings:
            tokens = tokenizer.encode(text, add_special_tokens=False)
            if not tokens or eos_id in tokens:
                raise ValueError("invalid field encoding")
            branch = root
            for token in tokens[:-1]:
                branch = branch.setdefault(token, {})
            branch[tokens[-1]] = tail
        return root

    lines = len(SOURCE.read_text(encoding="utf-8").splitlines())
    end = {eos_id: {}}
    start = end
    # Each delimited field is prefix-free. Build back to front to share suffixes.
    for _ in range(2):
        risk = field((name + "\n" for name in RISKS), start)
        refs = (f"U{i}|" for i in range(1, users + 1)) if users else ("-|",)
        user = field(refs, risk)
        line = field((f"L{i}|" for i in range(1, lines + 1)), user)
        result = field(("CONTINUE|", "HUMAN|", "WAIT|"), field(("1|", "2|"), line))
        field(("REJECT|",), field(("0|",), line), result)
        second = field((name + "|" for name in _ROWS), result)
        start = field((name + "," for name in _ROWS), second)
    field(("ABSTAIN",), end, start)

    def allowed(batch_id, input_ids) -> list[int]:
        branch = start
        for token in input_ids[prompt_length:]:
            branch = branch[int(token)]
        return list(branch)

    return allowed
