"""Exercise the cache CLI across checkouts with tiny synthetic model files."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parent
ADAPTER = "merge-decision-4b"
INSTRUCT = "qwen3-4b-instruct-2507"
ADAPTER_CONFIG = '{"base_model_name_or_path":"Qwen/Qwen3-4B","peft_type":"LORA"}'


def payload(url):
    return (ADAPTER_CONFIG if url.endswith("/adapter_config.json") else url).encode()

# Patch before importing the CLI. A request counts even if the CLI swallows an error.
CHILD = r"""
import io, os, runpy, sys, urllib.request
from pathlib import Path

class Interrupted(io.BytesIO):
    def read(self, size=-1):
        if self.tell():
            raise OSError("interrupted fixture download")
        return super().read(4)

def fetch(url, timeout=None):
    with open("requests.txt", "a") as log:
        print(url, file=log)
    if os.environ["OFFLINE"] == "1":
        raise AssertionError("offline request")
    data = (os.environ["ADAPTER_CONFIG"] if url.endswith("/adapter_config.json") else url).encode()
    if os.environ["FAULT"] == "interrupt":
        return Interrupted(data)
    if os.environ["FAULT"] == "malformed":
        data = b"!" + data[1:]
    return io.BytesIO(data)

urllib.request.urlopen = fetch
sys.argv.pop(0)
sys.path.insert(0, str(Path(sys.argv[0]).parent))
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class SharedCache(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.cache = self.root / "shared cache"
        self.requests = self.root / "requests.txt"
        self.urls = {}
        self.paths = {}
        header, *rows = (SOURCE / "merge-files.tsv").read_text().splitlines()
        manifest = [header]
        for row in rows:
            key, repo, revision, filename, _, _ = row.split("\t")
            url = f"https://huggingface.co/{repo}/resolve/{revision}/{filename}"
            if filename == "o200k_base.tiktoken":
                url = "https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken"
            self.paths[key] = self.cache / key / revision
            self.urls[self.paths[key] / filename] = url
            data = payload(url)
            digest = hashlib.sha256(data).hexdigest()
            manifest.append(f"{key}\t{repo}\t{revision}\t{filename}\t{len(data)}\t{digest}")
        self.assertEqual(len(rows), 38)
        self.assertEqual(len(set(self.urls.values())), 38)
        for checkout in ("first", "second"):
            directory = self.root / checkout / "models"
            directory.mkdir(parents=True)
            for script in ("merge_models.py", "merge_runner.py"):
                shutil.copyfile(SOURCE / script, directory / script)
            (directory / "merge-files.tsv").write_text("\n".join(manifest) + "\n")

    def cli(self, operation, key, *, checkout="second", ok=True, requests=(), fault=""):
        self.requests.write_text("")
        script = self.root / checkout / "models" / "merge_models.py"
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-c", CHILD, str(script), operation, key],
            cwd=self.root, capture_output=True, text=True, timeout=15,
            env=dict(os.environ, FLEXIBLE_PIPES_MODEL_CACHE=str(self.cache), FAULT=fault,
                     OFFLINE="0" if requests else "1", ADAPTER_CONFIG=ADAPTER_CONFIG),
        )
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertCountEqual(self.requests.read_text().splitlines(), requests)
        return result.stdout.strip()

    def test_shared_offline(self):
        self.cli("path", INSTRUCT, ok=False)
        self.cli("verify", "all", ok=False)
        self.cli("fetch", "all", checkout="first", requests=self.urls.values())
        for path, url in self.urls.items():
            self.assertEqual(path.read_bytes(), payload(url))
        self.cli("fetch", "all")
        self.cli("verify", "all")
        for key in (INSTRUCT, "gpt-oss-20b", ADAPTER):
            self.assertEqual(self.cli("path", key), str(self.paths[key]))

    def test_materialized_submodule(self):
        source = self.root / "first" / "models" / "sources" / INSTRUCT
        source.mkdir(parents=True)
        for path, url in self.urls.items():
            if path.parent == self.paths[INSTRUCT]:
                (source / path.name).write_bytes(payload(url))
        self.cli("fetch", "Qwen/Qwen3-4B-Instruct-2507", checkout="first")
        self.cli("verify", INSTRUCT, checkout="second")

    def test_repair_only_damaged_file(self):
        self.cli("fetch", "all", checkout="first", requests=self.urls.values())
        path = self.paths["gpt-oss-20b"] / "model-00000-of-00002.safetensors"
        url = self.urls[path]
        for damage in (url[:-1], "!" + url[1:]):
            path.write_bytes(damage.encode())
            self.cli("path", "gpt-oss-20b", ok=False)
            self.cli("verify", "all", ok=False)
            self.cli("fetch", "all", requests=[url])
            self.assertEqual(path.read_bytes(), url.encode())
        base = self.paths["qwen3-4b"] / "config.json"
        base.unlink()
        self.cli("path", ADAPTER, ok=False)
        self.cli("verify", ADAPTER, ok=False)
        self.cli("fetch", ADAPTER, requests=[self.urls[base]])
        self.cli("verify", ADAPTER)

    def test_reject_bad_download(self):
        self.cli("fetch", "all", checkout="first", requests=self.urls.values())
        path = self.paths[ADAPTER] / "adapter_model.safetensors"
        path.unlink()
        for fault in ("interrupt", "malformed"):
            self.cli("fetch", ADAPTER, ok=False, requests=[self.urls[path]], fault=fault)
            self.assertFalse(path.exists())
            self.cli("path", ADAPTER, ok=False)
        self.cli("fetch", ADAPTER, requests=[self.urls[path]])
        self.cli("verify", "all")


if __name__ == "__main__":
    unittest.main()
