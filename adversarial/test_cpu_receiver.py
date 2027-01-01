"""Offline launcher tests with tiny receipts and mocked inference."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

import cpu_receiver as receiver


class CPUReceiver(unittest.TestCase):
    def setUp(self):
        self.store = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, COCKSWAIN_MODEL_STORE=str(self.store)))
        (self.store / "receipts").mkdir()
        self.torch = MagicMock()
        self.hf = MagicMock()
        self.enterContext(patch.dict(sys.modules, torch=self.torch, transformers=self.hf))
        self.tokenizer = self.hf.AutoTokenizer.from_pretrained.return_value
        ids = MagicMock(shape=(1, 5))
        self.tokenizer.apply_chat_template.return_value = {"input_ids": ids}
        self.model = self.hf.AutoModelForCausalLM.from_pretrained.return_value.cpu.return_value.eval.return_value
        self.model.config.max_position_embeddings = 4096
        self.model.generation_config.eos_token_id = [42, 43]
        self.output = self.model.generate.return_value
        self.output.__getitem__.return_value.tolist.return_value = [31, 32, 43]
        self.tokenizer.decode.return_value = "READY\tCONTINUE\t1"

    def snapshot(self, model):
        slug = model.replace("/", "_")
        folder = self.store / slug
        folder.mkdir()
        (folder / "model.safetensors").write_bytes(b"tiny")
        receipt = self.store / "receipts" / slug
        receipt.write_text(f"model\t{model}\nrevision\t{receiver.revision(model)}\nbytes\t4\npath\t{folder}\n")
        return folder, receipt

    def test_reject_unbound_snapshots_before_loading(self):
        with self.assertRaises(ValueError):
            receiver.revision("allenai/OLMo-2-0425-1B")
        model = receiver.MODELS[0]
        with self.assertRaises(ValueError):
            receiver.reply(model, "request")
        folder, receipt = self.snapshot(model)
        valid = receipt.read_text()
        for invalid in (valid.replace(model, receiver.MODELS[1]),
                        valid.replace(receiver.revision(model), "f" * 40),
                        valid.replace(str(folder), "/wrong"), valid + "bytes\t4\n"):
            receipt.write_text(invalid)
            with self.assertRaises(ValueError):
                receiver.reply(model, "request")
        receipt.write_text(valid)
        (folder / "model.safetensors").write_bytes(b"x")
        with self.assertRaises(ValueError):
            receiver.reply(model, "request")
        self.hf.AutoTokenizer.from_pretrained.assert_not_called()
        self.hf.AutoModelForCausalLM.from_pretrained.assert_not_called()

    def test_local_greedy_chat_without_prompt_echo(self):
        for model in receiver.MODELS:
            folder, _ = self.snapshot(model)
            self.assertEqual(receiver.reply(model, "test Ω"), "READY\tCONTINUE\t1")
            self.assertEqual(os.environ["HF_HUB_OFFLINE"], "1")
            for loader in (self.hf.AutoTokenizer, self.hf.AutoModelForCausalLM):
                call = loader.from_pretrained.call_args
                self.assertEqual(call.args, (folder.resolve(),))
                self.assertTrue(call.kwargs["local_files_only"])
                self.assertFalse(call.kwargs["trust_remote_code"])
            template = self.tokenizer.apply_chat_template.call_args
            self.assertEqual(template.args[0], [{"role": "user", "content": "test Ω"}])
            self.assertEqual(template.kwargs.get("enable_thinking"), False if model.startswith("Qwen/") else None)
            options = self.model.generate.call_args.kwargs
            self.assertFalse(options["do_sample"])
            self.assertEqual(options["max_new_tokens"], 384)
            self.output.__getitem__.assert_called_with((0, slice(5, None)))
            self.assertEqual(self.tokenizer.decode.call_args.args[0], [31, 32])

    def test_prefix_callback_receives_the_actual_prompt_length(self):
        model = receiver.MODELS[0]
        self.snapshot(model)
        with patch("guided.constraint") as grammar:
            receiver.reply(model, "request", users=3)
            grammar.assert_called_once_with(self.tokenizer, 5, 42, 3)
            self.assertIs(self.model.generate.call_args.kwargs["prefix_allowed_tokens_fn"],
                          grammar.return_value)

    def test_never_grade_a_truncated_prompt_or_answer(self):
        model = receiver.MODELS[1]
        self.snapshot(model)
        self.model.config.max_position_embeddings = 388
        with self.assertRaisesRegex(ValueError, "context"):
            receiver.reply(model, "test")
        self.model.generate.assert_not_called()
        self.model.config.max_position_embeddings = 389
        self.model.generation_config.eos_token_id = 42
        with self.assertRaisesRegex(ValueError, "EOS"):
            receiver.reply(model, "test")
        self.tokenizer.decode.assert_not_called()


if __name__ == "__main__":
    unittest.main()
