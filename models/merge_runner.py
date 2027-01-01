"""Use verified local snapshots. The caller owns cache and script verification."""

from __future__ import annotations

import http.client
import json
import os
from pathlib import Path
import runpy
import sys


HOST = "127.0.0.1"
PORT = 8000
GPT_OSS = "openai/gpt-oss-20b"


def _reply(repository: str) -> None:
    # Decode bytes directly so that text-mode newline conversion cannot edit a turn.
    prompt = sys.stdin.buffer.read().decode("utf-8")
    request = {"model": repository, "messages": [{"role": "user", "content": prompt}]}
    if repository == GPT_OSS:
        request["reasoning_effort"] = "high"
    # HTTPConnection neither consults environment proxies nor follows redirects.
    connection = http.client.HTTPConnection(HOST, PORT, timeout=600)
    try:
        connection.request("POST", "/v1/chat/completions", json.dumps(request),
                           {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"local chat server returned HTTP {response.status}")
        result = json.load(response)
    finally:
        connection.close()
    if not isinstance(result, dict) or result.get("model") != repository:
        raise ValueError("unexpected model in local chat response")
    choices = result.get("choices")
    if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
        raise ValueError("expected one local chat response")
    message = choices[0].get("message")
    if (choices[0].get("finish_reason") != "stop" or not isinstance(message, dict)
            or message.get("role") != "assistant" or not isinstance(message.get("content"), str)
            or not message["content"].strip()):
        raise ValueError("incomplete local chat response")
    sys.stdout.buffer.write(message["content"].encode("utf-8"))


def _decide(adapter: Path, base: Path) -> None:
    conflict = json.load(sys.stdin)
    limits = {"before": 5, "side_a": 30, "original": 30, "side_b": 30, "after": 5}
    if not isinstance(conflict, dict) or conflict.keys() != limits.keys():
        raise ValueError("expected one conflict with " + ", ".join(limits))
    for name, limit in limits.items():
        lines = conflict[name]
        if (not isinstance(lines, list) or len(lines) > limit
                or any(not isinstance(line, str) or "\n" in line or "\r" in line for line in lines)):
            raise ValueError(f"{name} must have at most {limit} lines without line endings")

    # Use the pinned reference's exact training prompt, decoding and confidence.
    reference = runpy.run_path(str(adapter / "merge_decision.py"))
    prompt = reference["build_prompt"](**conflict)
    tokenizer, model = reference["load"](str(base), str(adapter))
    answer, confidence = reference["decide"](tokenizer, model, prompt)
    print(json.dumps({"suggestion": answer, "confidence": confidence}, allow_nan=False))


def run(action: str, repository: str, model: Path, base: Path | None) -> None:
    """Run a chat server, relay one turn or suggest a resolution without editing files."""
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      HF_HUB_DISABLE_TELEMETRY="1", VLLM_NO_USAGE_STATS="1")
    if action == "serve" and base is None:
        if repository == GPT_OSS:
            # Harmony has a vocabulary lookup separate from the Hugging Face cache.
            os.environ["TIKTOKEN_ENCODINGS_BASE"] = str(model)
        os.execvp("vllm", ["vllm", "serve", str(model), "--tokenizer", str(model),
                           "--served-model-name", repository, "--host", HOST, "--port", str(PORT)])
    elif action == "reply" and base is None:
        _reply(repository)
    elif action == "decide" and base is not None:
        _decide(model, base)
    else:
        raise ValueError(f"{action} is not supported for {repository}")
