# Shared merge models

Both projects can use the same model files on a persistent volume. Run
`python3 models/merge_models.py list` from a checkout root to see exact IDs,
revisions, byte counts and dependencies. From any other directory use the
absolute path to the same script.

| Key | Upstream snapshot | Cold download |
| --- | --- | ---: |
| `qwen3-4b-instruct-2507` | [Qwen3 Instruct](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507/tree/cdbee75f17c01a7cc42f958dc650907174af0554) | 8.06 GB |
| `gpt-oss-20b` | [GPT-OSS](https://huggingface.co/openai/gpt-oss-20b/tree/6cee5e81ee83917806bbde320786a8fb61efebee) with Harmony vocabulary | 13.79 GB |
| `merge-decision-4b` | [LoRA adapter](https://huggingface.co/ModelTrainingProject/merge-decision-model/tree/404355b75b5e7ea088aa68900ae903da79e4320f) plus [Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B/tree/1cfa9a7208912126459214e8b04321603b3df60c) | 9.12 GB together |

## Populate once

Use Python 3.11 or newer on Linux. The cache client uses only the standard
library. The default directory is `~/.cache/flexible-pipes/models`. For a
shared mount set `FLEXIBLE_PIPES_MODEL_CACHE` to its absolute path in both
processes. Use a trusted volume with file locking and atomic rename. A new
machine or ephemeral runner needs the same mount or its own first download.

Run `python3 models/merge_models.py fetch all` once for all three (30.97 GB),
or replace `all` with a single key or its full upstream ID. Only `fetch`
can request model files. It locks each revision, checks local files before
opening a connection and verifies size and SHA-256 before moving each file
into place. Retrying an interrupted transfer reuses completed files and
restarts the incomplete file. A submodule checkout with materialized weights
can seed the cache. The [Git submodules](../.gitmodules) pin provenance and
default to `update = none` to avoid bulk Git LFS downloads.

Use `python3 models/merge_models.py path gpt-oss-20b` for a local directory
or `python3 models/merge_models.py verify all` to rehash every file offline.
An adapter lookup checks its base too. On a warm hit the cache checks local
file identity, size, change times and the pinned digest in the receipt.
Changed files and the adapter's executable example always get hashed.
A missing or corrupt snapshot stops local use. Run `fetch` again to repair it.

## Use a local model

With vLLM installed on a compatible host, run
`python3 models/merge_models.py serve qwen3-4b-instruct-2507` or use
`gpt-oss-20b` instead. Keep that process running. Both clients can address
the same loopback chat server on port 8000 using its full upstream ID.
`python3 models/merge_models.py reply qwen3-4b-instruct-2507` reads a UTF-8
prompt on stdin and prints the reply. Use one model per server. Model
downloads stay disabled during inference. The server still receives each
chat request. A matching ID in a reply alone cannot prove the server's weights.

For a Java conflict use `python3 models/merge_models.py decide merge-decision-4b`
in a Python environment with PyTorch, Transformers and PEFT compatible with
the pinned adapter. This loads the local base and adapter for one decision
using the pinned upstream example. Supply a single object on stdin.

```json
{"before":["class C {"],"side_a":["int n = 2;"],"original":["int n = 1;"],"side_b":["int n = 1;","int m = 3;"],"after":["}"]}
```

The result is a suggestion and confidence. Never use it as authority to
change a branch. Check both intended edits independently.

## Change a pin

Update the Git link and [file manifest](merge-files.tsv) in both projects
together. The manifest selects the root Transformers files, omitting alternate
weight formats. GPT-OSS also uses the [Harmony vocabulary](https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken).
Run `python3 -B -m unittest discover -s models -p 'test_merge*.py'` in each
checkout. The ordinary tests use synthetic files and simulated inference.
