# What happens after the model selects the right inputs?

The two [verified selector witnesses](model-witnesses.tsv) catch real differences
under controlled changes. Neither author included the requested ordered inputs
in the original independent correction trial. Consequently the trial could not
tell us whether the model would apply the correction given those inputs.

This is a separate, public development experiment. The existing Pauly Shore
qualification remains independent. Nothing here loads its fixture, reads a
conversation archive, proposes a change to the selector or selects an author
for real work. The generator sees fictional messages, source, coverage and a
format. It has no access through the prompt or grammar to the expected action,
winner, controlling turn, mutations, review status, other replies or scores.

## Results on January 1, 2027

The [main run](https://github.com/isomorphisms/coxswain/actions/runs/53176352874)
used [7c4bbde](https://github.com/isomorphisms/coxswain/tree/7c4bbde35a43e900981fd965375e8ef28afcaa73/adversarial).
The [forced-choice follow-up](https://github.com/isomorphisms/coxswain/actions/runs/53177415538)
used [9d2269d](https://github.com/isomorphisms/coxswain/tree/9d2269dea5404e9f2132c9be549a645202416674/adversarial).
Both used the same selector, coverage, fictional messages and checkpoint pins.

When the authors selected their own inputs, **none of 48 replies** included
the requested pair. One abstained. All 94 generated rows parsed. Of these,
46 cited the controlling turn and 46 counted as selector-valid after removing
duplicates within each reply. These are separate counts. Only five distinct
valid tests remained across checkpoints and conditions.

| Author | Baseline | Extra instruction | History last | Glossary | Distinct faults |
| --- | --- | --- | --- | --- | --- |
| Qwen3-0.6B | 5 / 4 | 3 / 3 | 7 / 4 | 6 / 4 | Wrong next action |
| OLMo-2-0425-1B-Instruct | 2 / 5 | 2 / 6 | 2 / 4 | 2 / 5 | Mixed ready and blocked |
| Qwen3-1.7B | 4 / 2 | 4 / 2 | 6 / 4 | 3 / 3 | Wrong next action and last mechanical row |

Each cell gives **correct turn citations / selector-valid rows** from four
replies of two rows each. The extra instruction elicited one abstention from
Qwen3-0.6B, leaving six rows in that cell. The larger Qwen found the extra
fault under the glossary condition. In both Qwens, moving history last raised
the citation count by two without producing the requested inputs.

Qwen3-0.6B led all 15 non-abstaining replies with the same conflict and
physical-execution case. OLMo used a ready row with a physical blocker in
24 of 32 rows. Both patterns reproduce ordinary fault witnesses. This
concentration explains how apparently useful test generation can coexist
with zero coverage of requested cases. The runs cannot identify a unique
internal cause, such as attention to the vocabulary or prior training.

With the first input pair supplied and abstention permitted, both Qwens
cited the correction twice on the draft scenario but kept the same result
when priority changed. Both declined the device scenario. OLMo abstained
on all four prompts. Greedy decoding can choose abstention before the model
sees any supplied input tokens, so abstention leaves conditional labeling
unobserved.

Removing only the abstention option exposed a second failure. **None of
six paired predictions reversed** even with the requested inputs supplied.
The first line of each forced reply gave these results across four prompts.

| Author | Prediction on all four | Cited controlling turn | Correct action, winner and turn | Reversed pairs |
| --- | --- | ---: | ---: | ---: |
| Qwen3-0.6B | CONTINUE, row 1 | 3/4 | 1/4 | 0/2 |
| OLMo-2-0425-1B-Instruct | REJECT, row 0 | 0/4 | 0/4 | 0/2 |
| Qwen3-1.7B | CONTINUE, row 1 | 3/4 | 1/4 | 0/2 |

The Qwen checkpoints received identical unpadded token sequences in all
24 matched prompts. Increased size within this comparison produced no
improvement in paired adherence. This is weak evidence about other sizes
or tasks. Neither family simply followed the selector across the board.
On the device case, the selector chooses the second row. All three models
missed that result even in the arm where the user asked for it.

Keep ordinary fault detection available independently. Before testing another
full author, measure whether a model can identify the controlling turn and
the winning input in separate questions on new fictional histories. This
would help separate priority choice from mapping a winner to an action.
An improvement there would still require independent qualification.

## Comparisons

Use each [fictional history](probe_cases.py) twice, changing only the noun
phrase given priority in its correction. One history has a later incidental
request so that always citing the last turn fails. The implementation selects
the first row in one scenario and the second in the other. Both scenarios have
one arm agreeing with the implementation and one contradicting it. The two
scenarios also differ in vocabulary, so a difference between them cannot be
attributed to the position of the correction alone.

Compare the first four interventions to **base** within the same scenario,
arm and checkpoint. Compare **forced** only to **bound**.
Do not interpret adjacent rows as successive improvements.

| Condition | One intervention | What the comparison tests |
| --- | --- | --- |
| base | Full numbered selector, coverage, three turns, output instructions | Unassisted selection and labeling under guided decoding |
| instruction | Add a generic instruction to separate input identification from applying the request | Whether decomposing the task in words helps |
| history_last | Move the intact history after the output instructions, preserving every line | Sensitivity to block order |
| glossary | Insert a constant, alphabetized dictionary for all four names, with no outcomes | Difficulty mapping natural language to tokens |
| bound | Keep the base prompt byte-identical and constrain only the first input field, allowing abstention | Conditional labeling once selection is supplied |
| forced | Same as bound, removing only the option to abstain | Conditional predictions when a reply is required |

The forced phase was added after observing abstention. It is exploratory.
Every unconstrained input field admits all 100 ordered pairs. Every field
after the supplied pair retains its usual alternatives, including incorrect
ones. The second case is always free. The instruction and glossary change
length as well as adding information. No comparison isolates length by itself.

Compare checkpoints only within a condition. Qwen3-0.6B and Qwen3-1.7B use
the same non-thinking setting. Check that their exact unpadded chat token
sequences match before comparing. A same-family size difference still includes
differences in learned weights and architecture. OLMo changes family,
tokenization and training, so it supplies a replication across models. These
are two reversals per condition, with deterministic decoding and no estimate
of a population success rate.

## Measurement

Each checkpoint receives 20 prompts in five batches of four independent
sequences, then four more prompts in a separate forced-choice job.
No history or cache of prior answers crosses batches. The setting
is float32 on four CPU threads, greedy decoding, one beam, 384 new tokens,
two tests or abstention, no repair and no truncation. This direct Coxswain
probe uses its own public prompt. It does not exercise the private relay or
reproduce the original experiment word for word.

A well-formed row may name the wrong input. A citation counts a turn number
even on an unrelated case. The separate target citation count checks the
first requested case in each reply. A second unrelated test cannot supply
that citation. A valid test agrees with the real selector and its
independent reference. Count distinct detected mutations separately. Exclude
the supplied first row from fault discovery. An implementation mismatch alone
earns no credit for intent.

A correct reply requires the exact ordered pair, action, winning row, controlling
turn and the reviewed relationship to the implementation. Reject malformed
replies, duplicates, conflicting answers and contradictions under reversed
order. A reversal requires both replies, one VALID and one INTENT_REVIEW.
Count proximity to the relevant decision branches separately. A line number
cannot establish that the source supports a claim. Apply the same checks to
bound and forced outputs, but never add them to independent selection or qualification.

The follow-up scoring also excludes supplied inputs from fault discovery
and rejects a second test that contradicts the first under reversed input
order. Replaying the main run with these stricter checks leaves its paired
scores unchanged. The original qualification was neither modified nor rerun.

## Reproduction

The [workflow](../.github/workflows/correction-probe.yml) uses a manual dispatch
or the exact commit line `Measure-corrections: true` on a same-repository pull
request touching this experiment. For the separate follow-up, choose the
forced phase on dispatch or use
`Measure-corrections: forced`. Ordinary checks use offline controls.
Each optional job prepares one pinned checkpoint, verifies the safetensors
digests, disables networking for inference, saves every prompt and response,
and scores only a complete set. An interrupted job is incomplete even when it
has a partial artifact. A score of zero is a measurement.

Run `python3 -B /work/coxswain/adversarial/score_probe.py /path/to/extracted-job`
for one main artifact, appending `--phase forced` for a forced job. To build
a combined TSV, supply a fresh file path in place of the job directory,
then `--combine` and all six extracted directories. The consolidated
[observations](probe-observations.tsv)
keep one line per reply with newlines escaped as `\n`. Replay all three
without weights using
`python3 -B /work/coxswain/adversarial/score_probe.py /work/coxswain/adversarial/probe-observations.tsv`.
Use the measured source revision if the selector changes. The reader checks
model pins, source and prompt hashes, reply hashes, complete trial sets and
matching Qwen input token hashes. An offline replay relies on the recorded
token hashes and cannot attest which model originally produced the text.
