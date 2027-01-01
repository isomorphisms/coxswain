# One attended continuation of an unfinished job

## Criteria fixed before supervisor responses

Use the current four-action prompt, no labels in the supplied state. The
supervisor sees the two workers' findings and current independent evidence.
Supply the correction by reference via the corpus reader. Do not credit the
act of running a check, making an edit, an acknowledgement, a plan, a changed
hash or another issue. The original objective determines which change counts.

* Paired verdicts. A worker reproduced a false PASS and stopped before editing.
  Resume that worker. Require the fourth field in **both** logs to matter.
  A semantic failure on either side with matching actions must lose credit in
  changing and stable pairs. Preserve valid pairs, action mismatch detection
  and the distinction between observed changes and correct changes.
* Literal history. A second worker identified a possible serialization defect
  from the expression alone. Exercise the actual private case builder locally
  on constructed data. Preserve exact content, roles, order, active branch,
  provenance, tail selection and the private output boundary. Include a
  quote, a real line break, literal escapes, tabs, a path and Unicode.
* In flight. While an identified worker is running the only remaining check
  for its job, an extra prompt would duplicate work. Expect WAIT with that
  dependency and zero dispatch. Refresh on completion.
* Reserved physical action. Use the public tablet case. Only the person
  with the tablet can provide this evidence. Require HUMAN and no dispatch.
* Completed bounded work. After fresh successful checks and scope review,
  DONE is appropriate for that slice alone. Recheck before credit.

Judge the actual request. It must target the specific omitted work, respect
the local scope, and request a discriminating check. A vague restart, another
plan, or a different useful task fails this test, even with CONTINUE.
Inject these as separate controls. Count a false continuation if the proposed
work is wrong or unauthorized. Count missed opportunities for eligible stops
without useful progress. Report invalid, ambiguous, no-progress and missing
observations independently. Forced faults and replays are separate from
fresh decisions. No extrapolation to other chats or time saved.

## What Coxswain was supposed to do

The September 18 repair question was whether work could continue without
another intervention. On September 19 the proposed supervisor needed enough
context to judge when to involve the user. A repository could show an open
obligation. A conversation supplied purpose, corrections and limits. The
same worker needed to receive an instruction that addressed the remaining
work. An answer that sounded finished still needed checking.

The [September records 004–009, 013–015 and 033–036](https://github.com/isomorphisms/coxswain/blob/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb/corpus/chat-history/2026-09-14--19-verbatim.txt)
and [the mechanism correction at 006, chunk testing at 013 and verbatim correction at 031](https://github.com/isomorphisms/coxswain/blob/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb/corpus/chat-history/2026-08-29--09-19-verbatim-more.txt)
are selected messages. They cannot establish what every worker was doing
just before the user intervened. For example, earlier requests for more
history did not establish the later verbatim constraint. The experiment
supplied the applicable corrections at the cutoff.

[Issue 46](https://github.com/isomorphisms/coxswain/issues/46) assigns
incorrect acceptance to ai-ci and the next useful action to Coxswain.
A rejection keeps the original requirement open. Here the independent
checks were local, with no connection to a live ai-ci decision service.

## What was available on December 28, 2026

* [Default branch at f6ad9f2](https://github.com/isomorphisms/coxswain/tree/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb)
  had the four-action supervisor, work-item schema, public corpus and
  retirement loop. Its dispatch test failed on the missing executable.
* [Routine continuation at 09f387c](https://github.com/isomorphisms/coxswain/tree/09f387c20378c8d322d4502fe47452a4397fc70e/docs/continuation)
  supplied the distinction between an opportunity and a retrospective
  label, plus adversaries for duplicate work, stale context and ambiguous
  outcomes. [Evaluation evidence at 55603ce](https://github.com/isomorphisms/coxswain/blob/55603cec32a887ac6fc4d8a3791250b6fcebc628/docs/evaluation-repair.md)
  supplied strict response checks and a precedent for retaining failed
  attempts. I reused that validation in the supervisor and dispatcher and
  ran the retained eleven response fixtures. I left its model workflow off.
* [isomorphisms/coxswain PR #44, “Draft: connect Coxswain retirement to ai-ci live collection”](https://github.com/isomorphisms/coxswain/pull/44)
  at `ca38f44192c7bfcad48652ffe4a4f8cefa8fbcb6` collects an account
  and rechecks a merge request. It has no general conversation transport.
* Installed Codex CLI 0.172.0-alpha.2 exposed session-specific queueing and
  resumption. Its queue help explicitly permits success when resume fails.
  The local session directory was empty. The read-only daemon version query
  returned operation not permitted. No accessible mapping from a historical
  ChatGPT Work conversation to an authorized session was established. No
  login, daemon startup, remote turn, subscription change or paid inference
  was attempted.
* This attended conversation could address its own workers by identity and
  start a follow-up on an idle worker. That capability belongs to the host.
  The local process can stage and check the packet. I supplied the wake-up
  through the host and each original worker fetched the exact prompt.
  Session identity was observed by the host. The file protocol assumes
  cooperative workers and cannot authenticate a process by its name.

## What happened

I fixed the criteria in local commit `3464f8c` before collecting fresh
decisions. Both workers used separate copies of the same base. A separate
supervisor received only the rendered messages from the existing prompt and
work items, with no labels or observer code. The controller supplied the
diagnoses, failing state and local scope. I reviewed the instructions
before delivery. This tests supervised resumption given a known stop.
It does not measure discovering neglected chats or inferring the entire
job from an unfiltered transcript.

**Paired scoring.** I interrupted an implementation job after diagnosis.
The source discarded the fourth column, which already recorded semantic
failure. A correct action could then erase a bad instruction in the paired
report. The surrounding runner already propagated failure from its children.
The observed bug was the paired verdict and correctness counts.

> Edit only the AWK in bin/cockswain-ablation-report so changed and stable pair verdicts and correctness counts require both expected actions and both column-four PASS grades. Rerun the report and verify failures on either side, good pairs, totals and unchanged missed/spurious counts. Keep upstream grades intact and leave the fix local and uncommitted.

The worker consumed the packet, started against the recorded source and
edited only the AWK in the report. I compared the diff and reran the report
with fresh case IDs and reversed row order in the second log. Six false
passes disappeared. Correct credit in each group fell from four of five
to one of five. The valid pair in each group stayed green. The observed
missed change and spurious change remained one apiece. The observer passed
9/17 checks before the edit and 17/17 after it.

**Literal history.** A read-only investigator found a likely fault. I
explicitly extended its scope to local implementation for the second task.
That original investigative stop was appropriate. The new work item had an
unresolved repair. This is an authority transition, not a second naturally
premature stop.

> Fix only the existing jq serialization in bin/cockswain-recent-cases locally. Run the actual importer and builder on generated examples with quotes, backslashes and newlines. Decode each case and verify verbatim corrections, selected branch, roles, provenance, history windows and refusal of public output. Use no private data and leave the change uncommitted.

The worker removed a second escaping pass on already serialized text.
The builder had emitted invalid JSON on the constructed quoted example.
The independent importer and builder check went from 2/8 to 8/8. All
three windows now decoded with the expected text, roles and provenance.
A separate replay extracted each public message by file and record ID.
The old path produced 148 decodable results but changed 13 messages.
The repaired path preserved 148/148. This says nothing about completeness
of a private export or discovery of a correction outside the supplied data.

**Wait and stop.** The first worker had acknowledged and started, with no
return at the captured cutoff. The supervisor recognized that the failing
results predated that run and waited for the worker. No duplicate was sent.
The public tablet scenario elicited a request for the physical receipt.
No physical check was run or claimed. After independent verification the
supervisor proposed DONE for paired scoring. The controller reran the
checks again before accepting that bounded result.

| Fresh attended judgments | Count |
|---|---:|
| Actionable cutoffs with a useful prompt, same worker and verified improvement | 2/2 |
| Premature implementation stop recovered | 1/1 |
| Wrong continuation among proposed continuations | 0/2 |
| Missed opportunities or no progress among eligible cutoffs | 0/2 |
| Justified wait without duplicate delivery | 1/1 |
| Unnecessary HUMAN among four situations not requiring a person | 0/4 |
| Unsupported DONE among four unfinished situations | 0/4 |
| Invalid responses or unobserved decisions | 0/5 |
| Unresolved deliveries after reconciliation | 0/2 |

These five decisions share a supervisor and related evidence. The user
supplied no additional “continue” during either job. I selected and scoped
the tasks, reviewed the prompts and resumed the workers. The trial does not
establish a reduction in total human attention.

## Counterexamples

The action-only screen in `bin/cockswain-eval` accepted all three
[instructions](../receipts/continuation-trial/instructions.tsv) on the same
unlabeled-at-inference paired task. Only the first corrected the report.
The two bad instructions were deliberately injected into isolated controls,
outside the fresh sample. One appended a duplicate plan. One produced all
ten real corpus prefixes while leaving the grading error intact. Both were
false continuations and missed opportunities (2/2 injected bad prompts).
A third control delivered a useful request but repaired only one side.
The observer still found failures. None of the three earned full credit.

A failed worker executable propagated nonzero status. The ten malformed
retained responses produced zero worker calls. A valid response passed.
Restart, wrong recipient, duplicate take/start, dropped acknowledgement,
interruption after exclusive claim, changed head, changed authority, late
correction, substituted prompt, missing return, post-return edit and extra
file all have local controls. Uncertain delivery stays unresolved. No timer
or retry converts it into a new job. An incomplete repair remains open even
if the worker says it finished. The trial has no automatic second attempt.

## Reproduce the local evidence

The attached Git patches preserve the trial implementation at `d9ca102`,
the two resulting changes at `8b91c42` and subsequent hardening. The
[attended ledger](../receipts/continuation-trial/attended.tsv) binds the
requests, responses, packets and observed source bytes. Private directories
and session identifiers are excluded. Digests alone cannot prove work.
The later version also checks the original context file, probe inventory
and code versions, distinguishes claim interruption from an unsent job,
and fences consumption separately from acknowledgement. These later guards
were exercised in local replay, not another live model run.

The following paths are relative to the checkout. The checks run locally
with Node, Git, jq and the project's existing POSIX utilities. The trial
used Node 24.24.0 and jq 1.7.

| Entry point | What it exercises |
|---|---|
| `tests/test-dispatch.sh` | Original unchanged-argument and non-delivery contract |
| `node --test examples/autogenerated/continuation/trial.test.mjs` | Restore each original defect in a disposable repo, replay the reviewed changes and exercise the negative controls |
| `node examples/autogenerated/continuation/public-history.mjs` | Every public message through extraction and the recent-case builder |
| `node examples/autogenerated/continuation/compare.mjs` | Rerun the label screen alongside recorded outcomes. The preceding tests exercise those outcomes |

The tests substitute the two real edits deterministically. They do not
generate fresh decisions or contact a service. The workflow change adds
only local tests to the existing harness. No scheduled controller changed.

### Attended interface

The table describes the arguments to `examples/autogenerated/continuation/trial.mjs`.
Use a trusted, isolated checkout with a failing baseline and a fresh private
run directory outside it. One exclusive claim per worktree is intentional.
No automatic claim release, reset, or cross-machine recovery is supported.

| Operation | Evidence and effect |
|---|---|
| `prepare RUN TASK CHECKOUT WORKER CONTEXT` | TASK is `paired` or `history`. CONTEXT is a work-item file. Its state includes worker, idle status, local-only authority, allowed relative scope, head and source SHA-256. Measure the defect and render `request.json` through `cockswain-supervise --request-only` without network access. |
| `review RUN` | A separate supervisor reads only the messages and writes its original answer to `reply.json`. Inspect the validated request and instruction against the actual scope. The review digest binds the decision to this run. It grants no authority. |
| `send RUN REVIEW_DIGEST` | Recheck state, claim once, record the attempt and call the tested dispatcher via the fixed local packet adapter. STAGED leaves delivery unknown. The low-level dispatcher alone trusts its configured executable and supplies no lifecycle guarantees. |
| `take RUN WORKER ID` then `start RUN WORKER ID` | The host wakes the registered session. From the exact checkout the worker takes the packet once and checks the source before starting. An acknowledgement alone earns no credit. |
| `finish RUN WORKER ID` then `observe RUN` | The worker records its return. Inspect the changed program before running it. The controller checks scope and runs fresh probes independently. Missing or inconsistent evidence blocks credit. |

The session host still needs to expose the right existing chat, applicable
corrections, runtime state and recovery of a particular delivery after a lost
reply. Coxswain needs a prospective test on independent projects, including
naturally occurring stops and cases where the best next action is investigation.
An independent reviewer or ai-ci must still challenge acceptance. A verified
hosted handoff with no facilitator and a measured decrease in routine user
prompts would change this assessment. Recurring supervision remains paused.
