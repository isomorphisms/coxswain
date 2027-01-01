# Adversarial test authors

Coxswain gives the same local model two independent jobs through Pauly Shore.
The logic pass reads the numbered implementation and existing coverage. The
intent pass also sees the original user's active-branch messages in order.
The author can challenge the implementation and the reviewer's expectation.
A third, optional plain prompt keeps the same input format and omits the
logic hints. Each pass starts fresh, with at most five cases and one
format-only retry if the first reply is entirely malformed. Changing one
model at a time on the same inputs makes the counts comparable. One batch
doesn't establish a ranking.

Use the matching Pauly Shore checkout with its adversarial harness and the
verified Grease executable used by that project. Work locally with trusted
checkouts. Keep private archives, source excerpts, replies and test proposals
outside version control. The example uses absolute paths as placeholders.

```text
python3 -B /work/coxswain/adversarial/run.py --pauly /work/pauly-shore --grease /opt/bin/grease --model qwen3-4b-instruct-2507 --archive /private/export.zip --conversation SELECTED_ID --control --output /private/run-01
```

The [shared model cache](../models/merge-models.md) supports
`qwen3-4b-instruct-2507` and `gpt-oss-20b` with the matching local server
already running. Use a trusted loopback server. Its response ID alone
cannot establish which weights it loaded. The merge adapter isn't a chat
model. For CPU runs, [populate the Hyperplane store](../models/hyperplane/README.md)
once with `Qwen/Qwen3-0.6B` or `allenai/OLMo-2-0425-1B-Instruct` and use that
full ID. The CPU receiver uses PyTorch 2.7.1 and Transformers 4.56.2, checks
the local pin and byte count, loads local safetensors and decodes greedily.
The Hyperplane receipt doesn't detect same-size corruption. Inference has
no download step. Each CPU delivery reloads the local model.

### Keep small models inside the test format

Use `--guided` with either CPU model for the built-in selector. Free generation
on a small model can spend its whole budget producing malformed rows.
Guided decoding narrows each next token to a legal continuation. The model
chooses two ordered input pairs, actions, winners, citations and risk categories.
It can abstain. Every pair admits every action, including wrong answers.
The decoder has no access to which input triggers which fault or what its
answer should be. A valid citation can still be irrelevant.

Run the same command without `--guided` in a fresh output directory for
unconstrained replies. The guided run also narrows the row count and risk
vocabulary, so a score difference measures the whole format change.

## Check generated tests

Without an explicit source, the target is the real merge-state selector.
The model supplies ordered row tokens, expected action, selected row, source
line, user reference when applicable and a short failure hypothesis.
Only the fixed row vocabulary is expanded into a temporary input table.
An independent priority table and the actual selector must agree on all
seven output fields or an expected rejection. A verified test can then
earn credit for distinguishing five controlled changes to the selector.
The existing shell suite has to pass on each changed implementation first.
Crashes, bad labels and malformed answers earn no credit. The model never
receives the changes, reference table or its own score.

Read `summary.tsv` by pass. The last column counts distinct faults caught.
Each pass keeps the raw delivery and `tests-N.tsv`. `DISAGREEMENT` calls for
review of the selector and the independent table. `INTENT_REVIEW` preserves
an expectation that conflicts with both. References identify real lines
and messages, but a reviewer still needs to check that they support the
claim. `cases.tsv` contains just the independently verified inputs and
expectations. Replay it later with
`python3 -B /work/coxswain/adversarial/replay.py /private/run-01/intent/cases.tsv`.
A changed selector may require rechecking the mutation sites.

To calibrate the difficulty, run
`python3 -B /work/coxswain/adversarial/baseline.py`. It enumerates all 110
one- and two-row inputs with correct labels from the independent table.
Five distinct inputs drawn uniformly without replacement would catch 2.83
faults on average. Each fault contributes the probability that at least one
of its witnesses was drawn. This gives a reference for input selection only.
Models must supply their own labels and can also write longer cases.

For another program, add `--source /private/change.diff` or a source file,
and optionally `--tests /private/existing-tests`. Pauly asks for complete
test source. Coxswain saves it as private, unverified `proposal.txt` for
review. It never imports, runs or applies proposed source. These runs make
no supervision decision and grant no authority to change a repository.

Omitting both archive arguments explicitly skips intent. A requested missing,
ambiguous or oversized conversation stops before delivery. Increase
`--budget` (default 16384 UTF-8 bytes per prompt) only when the model context
can fit it. A completed run reports measurements even when the model wrote
zero useful tests. A missing summary indicates an incomplete run.

## Two tests found by the guided CPU authors

[Replay the two verified logic cases](model-witnesses.tsv) with
`python3 -B /work/coxswain/adversarial/replay.py /work/coxswain/adversarial/model-witnesses.tsv`.
These cases came from the guided CPU run on the selector at
[48e3cb8](https://github.com/isomorphisms/coxswain/tree/48e3cb8487c90c2e975088e9ffac3396b1e53ced/adversarial).
The file contains only the three public input and expectation fields, in
author order. The ordinary test suite replays both without loading weights.

| Author | Generated challenge | Fault detected |
| --- | --- | --- |
| Qwen3-0.6B | Conflict before a physical blocker | The decision stays CONTINUE but the next action comes from the physical row. |
| OLMo-2-0425-1B-Instruct | Ready and blocked in one table | The selector accepts inconsistent rows. |

Each author submitted two tests on the logic pass. One from each passed
the independent check. The Qwen input was also present in its plain pass,
where the model predicted the wrong winner. OLMo found the same witness on
both passes. Repeating a control gives no additional unique witness.

Neither author exercised the requested pair of inputs in the separate
fictional correction trial. A real user reference alone cannot demonstrate
intent coverage. These two tests establish sensitivity to controlled changes
and say nothing about whether either model follows changed instructions.

## Controlled correction experiment

[Compare input selection, conditional predictions and paired reversals](correction-probe.md)
on fictional development cases. The optional probe has its own workflow,
data and offline replay. It leaves the original qualification and normal author
path unchanged.
