"""Read one Pauly prompt and run a previously downloaded Hyperplane checkpoint."""
from contextlib import redirect_stdout
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
MODELS = ("Qwen/Qwen3-0.6B", "allenai/OLMo-2-0425-1B-Instruct")
LIMIT = 384


def revision(model_id: str) -> str:
    if model_id not in MODELS:
        raise ValueError("unsupported CPU receiver")
    manifest = ROOT / "models/hyperplane/models"
    pins = [line.split("\t", 1)[1] for line in manifest.read_text().splitlines()
            if line.startswith(model_id + "\t")]
    if len(pins) != 1 or not re.fullmatch("[0-9a-f]{40}", pins[0]):
        raise ValueError("missing or ambiguous model pin")
    return pins[0]


def _snapshot(model_id):
    pin = revision(model_id)
    store = os.environ.get("COCKSWAIN_MODEL_STORE") or str(ROOT / ".models/hyperplane")
    slug = model_id.replace("/", "_")
    folder = Path(store) / slug
    receipt = Path(store) / "receipts" / slug
    if not folder.is_dir() or folder.is_symlink() or not receipt.is_file():
        raise ValueError("missing local snapshot or receipt")
    # Match the downloader's receipt exactly. Its byte count detects truncation,
    # but is not a content digest.
    size = sum((Path(root) / name).stat().st_size
               for root, _, names in os.walk(folder) for name in names)
    expected = f"model\t{model_id}\nrevision\t{pin}\nbytes\t{size}\npath\t{store}/{slug}\n"
    if not size or receipt.read_text() != expected:
        raise ValueError("snapshot does not match pinned receipt")
    return folder.resolve()


def reply(model_id, prompt, users=None):
    folder = _snapshot(model_id)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    local = dict(local_files_only=True, trust_remote_code=False)
    tokenizer = AutoTokenizer.from_pretrained(folder, **local)
    options = {"enable_thinking": False} if model_id == MODELS[0] else {}
    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], tokenize=True, add_generation_prompt=True,
        return_tensors="pt", return_dict=True, **options)
    model = AutoModelForCausalLM.from_pretrained(
        folder, dtype=torch.float32, use_safetensors=True, **local).cpu().eval()
    length = inputs["input_ids"].shape[1]
    if length + LIMIT > model.config.max_position_embeddings:
        raise ValueError("prompt and output budget exceed context")
    eos = model.generation_config.eos_token_id
    if eos is None:
        eos = tokenizer.eos_token_id
    if isinstance(eos, int):
        eos = [eos]
    if not eos:
        raise ValueError("no end-of-sequence token")
    decoding = {}
    if users is not None:
        from guided import constraint
        decoding["prefix_allowed_tokens_fn"] = constraint(tokenizer, length, eos[0], users)
    with torch.inference_mode():
        # Greedy decoding is the temperature-zero path.
        output = model.generate(**inputs, do_sample=False, num_beams=1, max_new_tokens=LIMIT,
                                eos_token_id=eos, pad_token_id=eos[0], **decoding)
    answer = output[0, length:].tolist()
    if not answer or answer[-1] not in eos:
        raise ValueError("generation ended without EOS")
    return tokenizer.decode(answer[:-1], skip_special_tokens=True, clean_up_tokenization_spaces=False)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: cpu_receiver.py MODEL_ID [VISIBLE_USER_COUNT]")
    try:
        with redirect_stdout(sys.stderr):
            users = int(sys.argv[2]) if len(sys.argv) == 3 else None
            answer = reply(sys.argv[1], sys.stdin.buffer.read().decode("utf-8"), users)
        sys.stdout.buffer.write(answer.encode("utf-8"))
    except (ImportError, OSError, RuntimeError, ValueError) as error:
        sys.exit(f"CPU receiver: {error}")
