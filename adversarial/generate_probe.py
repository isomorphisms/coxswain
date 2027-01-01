"""Generate once, retain every response, and leave scoring to a separate process."""
import argparse
from hashlib import sha256
from pathlib import Path

from merge_state import SOURCE
from probe_cases import PHASES, trials
from probe_cpu import generate
from probe_models import MODELS, revision


def collect(model, output, phase="main"):
    plan = trials(phase)
    prompts = [item.prompt() for item in plan]
    output.mkdir(parents=True, exist_ok=False)
    for item, prompt in zip(plan, prompts, strict=True):
        (output / f"{item.key}.prompt").write_bytes(prompt.encode())
    with (output / "manifest.tsv").open("x", encoding="ascii") as stream:
        print("trial", "model", "revision", "source_sha256", "prompt_sha256", "ids_sha256",
              "input_tokens", "output_tokens", "prefix", "reply_sha256", sep="\t", file=stream)
        replies = generate(model, prompts, [item.prefix for item in plan], force=phase == "forced")
        for item, prompt, (reply, ids, count, length) in zip(plan, prompts, replies, strict=True):
            (output / f"{item.key}.reply").write_bytes(reply.encode())
            print(item.key, model, revision(model), sha256(SOURCE.read_bytes()).hexdigest(),
                  sha256(prompt.encode()).hexdigest(), ids, count, length, item.prefix or "-",
                  sha256(reply.encode()).hexdigest(), sep="\t", file=stream, flush=True)
            print(item.key, ids, count, length, repr(reply), sep="\t", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--phase", choices=PHASES, default="main")
    args = parser.parse_args()
    collect(args.model, args.output, args.phase)
