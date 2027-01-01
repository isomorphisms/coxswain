"""Only the fictional probe may load the additional size. Never fetch on inference."""
import argparse
from hashlib import file_digest
from pathlib import Path

import cpu_receiver

SMALL, OLMO = cpu_receiver.MODELS
LARGE = "Qwen/Qwen3-1.7B"
MODELS = (SMALL, OLMO, LARGE)

# Published safetensor digests. Use the shared Hugging Face snapshot cache offline.
WEIGHTS = {
    SMALL: {"model.safetensors": "f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b"},
    OLMO: {"model.safetensors": "36d044c73655bb904f822915e6294ba3dae8e6e1af5e703e9d452f2d6a3a294f"},
    LARGE: {
        "model-00001-of-00002.safetensors": "169ad53ec313c3a34b06c0809216e4fc072cce444a5d4ff2b59690d064130ed5",
        "model-00002-of-00002.safetensors": "912becff8d60672aa8628ef08c05898d9adf17c2ad4ae3caf99b065622fdeff9",
    },
}


def revision(model):
    if model == LARGE:
        return "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
    return cpu_receiver.revision(model)


def snapshot(model, *, acquire=False):
    from huggingface_hub import snapshot_download

    pin = revision(model)
    files = [*WEIGHTS[model], "*.json", "*.jinja", "merges.txt", "*.model"]
    path = Path(snapshot_download(model, revision=pin, allow_patterns=files,
                                  local_files_only=not acquire))
    if path.name != pin or {p.name for p in path.glob("*.safetensors")} != WEIGHTS[model].keys():
        raise ValueError("incomplete or unexpected snapshot")
    for name, digest in WEIGHTS[model].items():
        with (path / name).open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"weight mismatch: {model}/{name}")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    args = parser.parse_args()
    snapshot(args.model, acquire=True)
    print(args.model, revision(args.model), "verified")
