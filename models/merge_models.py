"""Materialize pinned merge models once, then use local files across checkouts."""
from __future__ import annotations

import argparse
import csv
import fcntl
import hashlib
import http.client
import os
from pathlib import Path
import re
import sys
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
ADAPTER = "merge-decision-4b"
BASE = "qwen3-4b"
CHAT = ("qwen3-4b-instruct-2507", "gpt-oss-20b")
HARMONY = "o200k_base.tiktoken"


def catalog():
    models = {}
    with (HERE / "merge-files.tsv").open(encoding="utf-8") as stream:
        rows = csv.reader(stream, delimiter="\t")
        if next(rows, []) != "key repository revision filename bytes sha256".split():
            raise ValueError("bad merge model manifest header")
        for key, repo, revision, name, size, digest in rows:
            if (key not in (*CHAT, BASE, ADAPTER)
                    or not re.fullmatch(r"[\w-]+/[\w.-]+", repo)
                    or not re.fullmatch("[a-f0-9]{40}", revision)
                    or not re.fullmatch(r"[\w-][\w.-]*", name)
                    or int(size) <= 0 or not re.fullmatch("[a-f0-9]{64}", digest)):
                raise ValueError(f"invalid pin for {key}/{name}")
            owner, pin, files = models.setdefault(key, (repo, revision, {}))
            if (owner, pin) != (repo, revision) or name in files:
                raise ValueError(f"inconsistent or duplicate pin for {key}/{name}")
            files[name] = (int(size), digest)
    for key in (*CHAT, BASE, ADAPTER):
        files = models[key][2]
        required = {"adapter_config.json", "adapter_model.safetensors", "merge_decision.py"} if key == ADAPTER else {
            "config.json", "tokenizer.json", "tokenizer_config.json", "model.safetensors.index.json"}
        if not required <= files.keys() or (key != ADAPTER and sum(
                name.endswith(".safetensors") for name in files) != 3):
            raise ValueError(f"incomplete manifest for {key}")
    return models


def stamp(path, size, digest):
    stat = path.stat()
    return (f"{digest}\t{size}\t{stat.st_dev}\t{stat.st_ino}\t"
            f"{stat.st_mtime_ns}\t{stat.st_ctime_ns}\n")


def matches(path, size, digest, full):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        return False
    # Only trust a local receipt on unchanged files. Always hash executable code.
    signature = stamp(path, size, digest)
    receipt = path.with_name("." + path.name + ".verified")
    if not full and path.suffix != ".py" and receipt.is_file() and receipt.read_bytes() == signature.encode():
        return True
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    return actual == digest and stamp(path, size, digest) == signature


def acquire(path, key, repo, revision, size, digest):
    name = path.name
    url = (f"https://openaipublic.blob.core.windows.net/encodings/{name}" if name == HARMONY
           else f"https://huggingface.co/{repo}/resolve/{revision}/{name}")
    source = HERE / "sources" / key / name
    # An optional materialized Git LFS checkout can seed the same shared cache.
    local = source.is_file() and source.stat().st_size == size
    print(f"{'copy' if local else 'fetch'} {key}/{name} ({size} bytes)", file=sys.stderr)
    temporary = path.with_name("." + name + ".partial")
    try:
        temporary.unlink(missing_ok=True)
        with (source.open("rb") if local else urllib.request.urlopen(url, timeout=120)) as reader:
            with temporary.open("xb") as writer:
                checksum = hashlib.sha256()
                while block := reader.read(4 * 1024 * 1024):
                    if writer.tell() + len(block) > size:
                        raise ValueError(f"oversized file: {name}")
                    checksum.update(block)
                    writer.write(block)
                if writer.tell() != size or checksum.hexdigest() != digest:
                    raise ValueError(f"size or digest mismatch: {name}")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def snapshot(root, key, spec, action):
    repo, revision, files = spec
    folder = root / key / revision
    if action == "fetch":
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / ".fetch.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            for name, (size, digest) in files.items():
                path = folder / name
                if not matches(path, size, digest, False):
                    acquire(path, key, repo, revision, size, digest)
                receipt = folder / f".{name}.verified"
                signature = stamp(path, size, digest)
                if not receipt.is_file() or receipt.read_bytes() != signature.encode():
                    with tempfile.NamedTemporaryFile(dir=folder, mode="w", delete=False) as tmp:
                        tmp.write(signature)
                    Path(tmp.name).replace(receipt)
    else:
        for name, (size, digest) in files.items():
            if not matches(folder / name, size, digest, action == "verify"):
                raise ValueError(f"missing or corrupt {folder / name}, run fetch {key}")
    return folder


def main():
    models = catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("list", "fetch", "verify", "path", "serve", "reply", "decide"))
    parser.add_argument("model", nargs="?", help="key, full model ID, or all for fetch/verify/path")
    args = parser.parse_args()
    if args.action == "list":
        for key, (repo, revision, files) in models.items():
            print(key, repo, revision, sum(size for size, _ in files.values()),
                  BASE if key == ADAPTER else "-", sep="\t")
        return
    aliases = {repo: key for key, (repo, _, _) in models.items()}
    key = aliases.get(args.model, args.model)
    if key not in models and key != "all":
        parser.error("choose a model from list")
    if args.action in ("serve", "reply") and key not in CHAT:
        parser.error("only the two chat models support serve/reply")
    if args.action == "decide" and key != ADAPTER:
        parser.error("decide requires merge-decision-4b")
    root = Path(os.environ.get("FLEXIBLE_PIPES_MODEL_CACHE", "~/.cache/flexible-pipes/models")).expanduser()
    if not root.is_absolute():
        parser.error("FLEXIBLE_PIPES_MODEL_CACHE must be absolute")
    keys = (*CHAT, BASE, ADAPTER) if key == "all" else (BASE, ADAPTER) if key == ADAPTER else (key,)
    paths = {k: snapshot(root, k, models[k], args.action) for k in keys}
    if args.action in ("serve", "reply", "decide"):
        from merge_runner import run
        run(args.action, models[key][0], paths[key], paths.get(BASE))
    elif key == "all":
        for model, path in paths.items():
            print(model, path, sep="\t")
    else:
        print(paths[key])


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, ImportError, http.client.HTTPException) as error:
        sys.exit(f"merge models: {error}")
