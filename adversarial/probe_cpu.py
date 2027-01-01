"""Batch independent fictional prompts on one pinned offline CPU checkpoint."""
from hashlib import sha256
import os

import cpu_receiver
import guided
from merge_state import _ROWS


def _constraint(tokenizer, length, eos, prefixes, force=False):
    grammar = guided.constraint(tokenizer, length, eos, 3)

    def encode(text):
        return tokenizer.encode(text, add_special_tokens=False)

    def pair(prefix):
        if prefix is None:
            return None
        first, second = prefix.removesuffix("|").split(",")
        if not prefix.endswith("|") or first not in _ROWS or second not in _ROWS:
            raise ValueError("expected a literal input pair only")
        # Match the two separate field encodings in guided.constraint.
        return encode(first + ",") + encode(second + "|")

    targets = [pair(prefix) for prefix in prefixes]
    abstain = encode("ABSTAIN")

    def allowed(batch_id, ids):
        # Transformers still asks for tokens on completed, EOS-padded rows.
        if len(ids) > length and int(ids[-1]) == eos:
            return [eos]
        choices = grammar(batch_id, ids)
        target = targets[batch_id]
        offset = len(ids) - length
        if target is None or offset >= len(target):
            return choices
        if force:
            return [target[offset]]
        generated = list(map(int, ids[length:]))
        permitted = {path[offset] for path in (target, abstain)
                     if offset < len(path) and path[:offset] == generated}
        if generated == abstain:
            return [eos]
        return [token for token in choices if token in permitted]

    return allowed


def generate(model_id, prompts, prefixes, *, force=False):
    """Yield reply, SHA-256 of unpadded space-delimited decimal IDs, input and output lengths."""
    from probe_models import snapshot

    if not prompts or len(prompts) != len(prefixes):
        raise ValueError("supply a prefix or None for every prompt")
    folder = snapshot(model_id)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(4)
    local = dict(local_files_only=True, trust_remote_code=False)
    tokenizer = AutoTokenizer.from_pretrained(folder, padding_side="left", **local)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        folder, dtype=torch.float32, use_safetensors=True, **local).cpu().eval()
    eos = model.generation_config.eos_token_id
    if eos is None:
        eos = tokenizer.eos_token_id
    if isinstance(eos, int):
        eos = [eos]
    if not eos:
        raise ValueError("missing EOS")
    options = {"enable_thinking": False} if model_id.startswith("Qwen/") else {}
    for start in range(0, len(prompts), 4):
        chats = [[{"role": "user", "content": text}] for text in prompts[start:start + 4]]
        inputs = tokenizer.apply_chat_template(
            chats, tokenize=True, add_generation_prompt=True, padding=True, truncation=False,
            return_tensors="pt", return_dict=True, **options)
        length = inputs["input_ids"].shape[1]
        if length + cpu_receiver.LIMIT > model.config.max_position_embeddings:
            raise ValueError("prompt and output budget exceed context")
        allowed = _constraint(tokenizer, length, eos[0], prefixes[start:start + 4], force)
        with torch.inference_mode():
            output = model.generate(
                **inputs, do_sample=False, num_beams=1, max_new_tokens=cpu_receiver.LIMIT,
                eos_token_id=eos, pad_token_id=eos[0], prefix_allowed_tokens_fn=allowed)
        for index in range(len(chats)):
            ids = inputs["input_ids"][index][inputs["attention_mask"][index].bool()].tolist()
            digest = sha256(" ".join(map(str, ids)).encode("ascii")).hexdigest()
            answer = output[index, length:].tolist()
            stop = answer.index(eos[0])  # Missing EOS is an incomplete run.
            text = tokenizer.decode(answer[:stop], skip_special_tokens=True,
                                    clean_up_tokenization_spaces=False)
            yield text, digest, len(ids), stop + 1
