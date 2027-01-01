"""Runtime contracts. No model downloads or live inference in this suite."""
import configparser
import io
import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, patch

import merge_models as cache
import merge_runner as runner


class Runner(unittest.TestCase):
    def test_source_pins(self):
        root = cache.HERE.parent
        modules = configparser.ConfigParser()
        modules.read(root / ".gitmodules")
        for key, (repo, revision, _) in cache.catalog().items():
            source = f"models/sources/{key}"
            section = modules[f'submodule "{source}"']
            self.assertEqual(section["path"], source)
            self.assertEqual(section["url"], f"https://huggingface.co/{repo}")
            self.assertEqual(section["update"], "none")
            if (root / ".git").exists():
                entry = subprocess.check_output(
                    ["git", "-C", str(root), "ls-files", "--stage", "--", source], text=True)
                self.assertEqual(entry.strip(), f"160000 {revision} 0\t{source}")

    @patch.dict(os.environ, {}, clear=True)
    @patch("os.execvp")
    def test_server_is_local(self, execute):
        directory = Path("/some model")
        for key in cache.CHAT:
            repo = cache.catalog()[key][0]
            runner.run("serve", repo, directory, None)
            self.assertEqual(os.environ["HF_HUB_OFFLINE"], "1")
            execute.assert_called_with("vllm", ["vllm", "serve", str(directory),
                "--tokenizer", str(directory), "--served-model-name", repo,
                "--host", "127.0.0.1", "--port", "8000"])
        self.assertEqual(os.environ["TIKTOKEN_ENCODINGS_BASE"], str(directory))

    @patch.dict(os.environ)
    @patch("http.client.HTTPConnection")
    def test_relay(self, connect):
        turn = "two lines\r\nλ"
        server = connect.return_value
        with patch("sys.stdin") as source, patch("sys.stdout") as target:
            source.buffer = io.BytesIO(turn.encode())
            target.buffer = io.BytesIO()
            result = dict(model=runner.GPT_OSS, choices=[dict(finish_reason="stop",
                message=dict(role="assistant", content="local\r\nreply"))])
            response = io.BytesIO(json.dumps(result).encode())
            response.status = 200
            server.getresponse.return_value = response
            runner.run("reply", runner.GPT_OSS, Path("/model"), None)
            self.assertEqual(target.buffer.getvalue(), b"local\r\nreply")
            self.assertEqual(connect.call_args.args, ("127.0.0.1", 8000))
            request = json.loads(server.request.call_args.args[2])
            self.assertEqual(request["messages"], [{"role": "user", "content": turn}])
            self.assertEqual(request["reasoning_effort"], "high")
            response.status = 302
            with self.assertRaises(ValueError):
                runner.run("reply", runner.GPT_OSS, Path("/model"), None)

    @patch.dict(os.environ)
    @patch("runpy.run_path")
    def test_adapter_uses_local_base(self, load_script):
        conflict = dict(before=[], original=["x"], side_a=["a"], side_b=["b"], after=[])
        script = load_script.return_value = dict(load=Mock(), build_prompt=Mock(), decide=Mock())
        script["load"].return_value = ("tokenizer", "adapter")
        script["decide"].return_value = ("KEEP A1 B1", 0.8)
        with patch("sys.stdin", io.StringIO(json.dumps(conflict))), patch("sys.stdout", io.StringIO()) as out:
            runner.run("decide", cache.catalog()[cache.ADAPTER][0], Path("/adapter"), Path("/base"))
            load_script.assert_called_once_with("/adapter/merge_decision.py")
            script["load"].assert_called_once_with("/base", "/adapter")
            script["build_prompt"].assert_called_once_with(**conflict)
            self.assertEqual(json.loads(out.getvalue()), dict(suggestion="KEEP A1 B1", confidence=0.8))
            self.assertEqual(os.environ["HF_HUB_OFFLINE"], "1")


if __name__ == "__main__":
    unittest.main()
