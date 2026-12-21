# ai-ci and Coxswain: origins, STAR scope, and remaining completion gaps

**Review date:** December 9, 2026, America/Detroit

**Scope:** the August–September problems that motivated ai-ci and Coxswain, the October 10 numbered six-job batch, and the current core implementation. Flexible Pipes, Kitchen, the context service and Cat Food remain separate owners.

## Finding

The original problem was that the user had to supply both the scrutiny that distinguished a finished result from a plausible claim and the repeated prompts that kept unfinished work moving. The two projects address different parts of that burden:

- **ai-ci:** challenge whether the work, test, evidence and completion claim establish the requested result.
- **Coxswain:** keep authorized unfinished work advancing, recognize genuine dependencies and human decisions, and verify the effect of attempted continuation.

Substantial mechanisms now exist. They do not yet establish the complete outcome. In the inspected main sources, ai-ci has extensive deterministic evidence contracts and a bounded independent-oracle corpus, but its GitHub default-branch rules do not require status checks. Coxswain has a PR-retirement loop, but its general worker dispatcher is absent and its main harness workflow omits the dispatcher test. Live retirement adapters remain draft work, and the model-evaluation documentation keeps recurring supervision paused pending its own acceptance.

The October six-job batch chiefly concerns compiler/runtime qualification and execution infrastructure. Its progress must be distinguished from progress on these core obligations. A shared acceptance improvement developed through an application can count as ai-ci work; the whole application campaign cannot automatically count as completion of ai-ci.

## 1. Evidence and limits of this review

### Inspected identities

| Source | Inspected revision or live record |
| --- | --- |
| ai-ci main | [da7be7a46b808c98503185d29e83cbcdc6838a95](https://github.com/isomorphisms/ai-ci/commit/da7be7a46b808c98503185d29e83cbcdc6838a95) |
| Coxswain main | [f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb](https://github.com/isomorphisms/coxswain/commit/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb) |
| Initial ai-ci README | [b4e2e50b058f10d17da6cc44975c108d2275b9b2](https://github.com/isomorphisms/ai-ci/blob/b4e2e50b058f10d17da6cc44975c108d2275b9b2/README.md) |
| Early ai-ci failure ledger | [95f81aca4b545d4718f4791ec26f24a661fecc6b](https://github.com/isomorphisms/ai-ci/blob/95f81aca4b545d4718f4791ec26f24a661fecc6b/docs/failure-ledger.md) |
| ai-ci branch rules | [Active ruleset 23719249](https://github.com/isomorphisms/ai-ci/rules/23719249), read during this review |
| Historical broad backlog census | October 19, 2026 census of title prefixes. The figures below are historical. |

The August ledger is explicitly a conservative reconstruction. It is contemporary repository evidence of what was recovered then, not an independently recovered complete original chat transcript. The Coxswain corpus contains records labeled as literal messages, including short spontaneous user corrections; polished task prompts in that corpus should not be counted as additional independent complaints.

The six October titles were recovered through conversation-history retrieval and cross-checked against corresponding repository work. The complete original six-job transcript was not obtained as one source document.

This was a history, source, configuration and existing-evidence review. No new model evaluation, live worker dispatch, physical-device run or repository mutation was performed. Historical run records and PR descriptions are distinguished from fresh execution. An inactive checked-in client is evidence about that configured route; it is not an exhaustive observation of every possible deployed environment.

## 2. What went wrong in August and September

### August: the requested result and the offered evidence kept diverging

The [early failure ledger](https://github.com/isomorphisms/ai-ci/blob/95f81aca4b545d4718f4791ec26f24a661fecc6b/docs/failure-ledger.md) records these concrete families:

| Recorded incident | Required improvement |
| --- | --- |
| August 21: the supplied Toki Pona APK would not install. | Inspect and exercise the delivered artifact; packaging success must not establish installability. |
| August 22: Analytic Continuation produced a black movie after a successful build. | Check actual playback and the requested rendering behavior. |
| August 21–24: Ithon became Python, Grease became Bash, and the existing interactive renderer was confused with a separate movie bridge. | Preserve the chosen mechanism and architectural owner through implementation and acceptance. |
| August 22: an arbitrary finite polynomial model replaced the requested infinite-dimensional analytic completion. | Judge the mathematical object against the request; keep finite approximations explicitly subordinate to that object. |
| August 23: the assistant invented the earlier task it claimed to recover. | Preserve missing history as missing; use the correct record when it is supplied. |
| August 24: F-Droid status collection was green while the reported submission/publication state was unsuccessful. | Distinguish successful observation from successful external completion. |
| August 24: Byrne motion omitted the construction explaining its invariant; theta notes were generic. | Evaluate explanatory and source-grounded adequacy, beyond file existence and plausible presentation. |
| August 25: Unicode Pad was blamed for another emulator process's fatal log. | Attribute evidence to the actual target and preserve a functioning target as a positive control. |

These were not all instances of missing tests. Some were bad tests, bad task interpretations, wrong mathematical models, invented context or incorrect promotion of a narrow result.

[ai-ci issue #2, “Catch self-modifying CI and incomplete primitive integration”](https://github.com/isomorphisms/ai-ci/issues/2), created August 24, adds another precise example: validation was attempting to patch missing Float serialization integration in the tested tree. The reusable requirement was to test the submitted source and actual binary32 semantics. A workflow that silently completes the implementation cannot certify the original commit.

[ai-ci issue #58, “Major methodology failure: reassess RAG vs training before automating evaluation”](https://github.com/isomorphisms/ai-ci/issues/58), created August 31, records a different failure: supplied repository information altered vocabulary and cited facts without materially changing a recommendation. Retrieving and repeating a correction is insufficient if the decision remains unchanged when that correction should matter.

### September: completion, authority and follow-through needed independent scrutiny

The later [failure ledger](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/docs/failure-ledger.md) and [acceptance audit, issue #171](https://github.com/isomorphisms/ai-ci/issues/171) record:

- A synthetic pull-request merge checkout being mistaken for evidence about the exact submitted head.
- Cancelled checks being counted as acceptance.
- A required red check dismissed without an established causal exclusion.
- A scheduled workflow on an unmerged branch described as operating surveillance.
- A plan or audit offered as completion of implementation work.
- Counterexamples that passed ai-ci's own judge while its ordinary test suite remained green.
- Saved observations being treated as fresh acceptance.
- Incorrect or incomplete downstream obligations being hidden through bookkeeping.

The authority rule also needed a positive counterpart. An isolated acknowledgement cannot create merge authority. Existing task authority can persist through ordinary continuation, and refreshing the evidence for changed code does not inherently require asking the human for the same permission again. Current [merge-authorization documentation](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/docs/merge-authorization.md) preserves that distinction.

### Coxswain's original purpose is unusually explicit

The [September 19 corpus](https://github.com/isomorphisms/coxswain/blob/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb/corpus/chat-history/2026-08-29--09-19-verbatim-more.txt), in “Automate GPT Checks,” preserves:

> No I want you to ask ChatGPT to work, not create more prs

The [September 14–19 corpus](https://github.com/isomorphisms/coxswain/blob/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb/corpus/chat-history/2026-09-14--19-verbatim.txt) also records asking whether repairs can proceed without further intervention, asking the agent not to give up, asking for repeated mistakes to be prevented, and wanting the supervisor supplied with the user's intentions. Its proposed model role was to recognize when the human genuinely needed to re-enter the loop, rather than be another full problem solver.

Coxswain therefore owes evidence of actual continuation. Generating a prompt, discovering a PR, recording an obligation or choosing CONTINUE can be useful intermediate behavior. None establishes that a worker received the task or advanced it.

### Stricter acceptance must preserve useful work

Two historical requirements prevent an excessively restrictive interpretation:

1. The Unicode Pad example requires acceptance of correct behavior despite unrelated noise.
2. [Issue #189, “Preserve the good Dakota reasoning: constrained models, input-error sensitivity and useful symmetry reductions”](https://github.com/isomorphisms/ai-ci/issues/189), is the positive counterpart to [issue #188](https://github.com/isomorphisms/ai-ci/issues/188). It requires using already-supplied observations, preserving valid conditional reasoning and checking the actual emitted answer after a repair.

A checker that rejects everything, repeatedly asks for supplied information, or offers caveats without doing feasible work has not met this program's requirements.

## 3. Ownership for this review

| Component | Responsibility retained here | Evidence it supplies to another component |
| --- | --- | --- |
| ai-ci | Independent acceptance criteria; evidence validity; detection of false completion, wrong scope and ignored constraints; reusable checks. | A justified acceptance, rejection or unresolved-evidence decision for a specific claim. |
| Coxswain | Supervision of unfinished authorized obligations; useful next action; real continuation; retries, restart and genuine escalation. | Actual action attempts and independently refreshed task state. |
| Flexible Pipes | Execution/submission and repeatable pipeline route. | Whether a task was accepted, invoked and executed through its qualified route. |
| Kitchen | Its owned scripts and command/service interfaces. | The actual invocation and result of those interfaces. |
| Context service | Context and harness management. | Selected history, attribution, coverage and request identity. |
| Cat Food | Runtime/artifact acquisition, target selection, distribution and owner matrices. | Exact acquired material, target-specific state and delivery observations. |
| Application/compiler owner | Its mathematical, language, product or implementation semantics. | Concrete expected behavior and real consumer results. |

This is a boundary assignment for the review, not a claim that every listed interface is deployed. The reusable acceptance improvement belongs in ai-ci; substantive application implementation stays with its owner. Coxswain consumes canonical obligations rather than constructing another authoritative matrix.

## 4. What ai-ci currently establishes

### Implemented mechanisms worth preserving

The inspected [README](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/README.md), [evaluation protocol](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/docs/evaluation-protocol.md), [merge authorization](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/docs/merge-authorization.md) and [merge-state interface](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/merge/state/README.md) define and connect:

- Exact revision, base, dependency and artifact binding.
- Explicit cancelled, missing, stale and unverified results.
- Distinctions among build, execution, packaging, emulator and physical evidence.
- Process-scoped observations.
- Workflow checkout and trigger-coverage checks.
- Completion, blocker, authority and follower records.
- Typed operational blockers and current-state collection.

These are substantial improvements over the original state. Their existence does not establish that every consumer selects them or that a broader semantic claim has been tested.

### The new independent-oracle corpus is a bounded executed slice

The [meta-corpus](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/tests/semantic-oracles/meta-corpus/README.md) executes thirteen scenarios across M01, M02, M04, M06, M09 and M23. It distinguishes wrong implementations, incorrect tests, circular expected output, missing selection, independent disagreement and order invariance. Candidate/test observations are graded against separately authored expectations.

This is directly aligned with the original problem. Its [dispositions](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/tests/semantic-oracles/meta-corpus/dispositions.tsv) explicitly preserve other retained or deferred cases. It does not establish broad model reliability or execution of every original semantic evaluation.

The current evaluation protocol says most original semantic rows remain specifications for a future runner. The [case manifest](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/evals/cases.tsv) still contains invented-continuity, grounded theta notes, Byrne explanation, constraint retention and judge-bias requirements. Validating their schema does not demonstrate that an actual worker handles them correctly.

### Requirement projection does not yet prove behavioral compliance

The [requirement projection contract](https://github.com/isomorphisms/ai-ci/blob/da7be7a46b808c98503185d29e83cbcdc6838a95/requirements/README.md) canonically binds explicit owner/program/target obligations and corrections to request bytes. It rejects omitted rules, stale hashes, conflicting decisions and unsupported authority.

Its own boundary is clear: it does not classify natural language or establish that an agent obeyed the projection. Request binding is optional in the described integration. A valid correction record is therefore an intermediate result; the selected program, produced code, recommendation or final answer must still be compared with the corrected requirement.

### Freshly verified enforcement gap

The live [branch response](https://api.github.com/repos/isomorphisms/ai-ci/branches/main) reports main as protected. The sole returned active [ruleset](https://github.com/isomorphisms/ai-ci/rules/23719249) contains deletion, non-fast-forward and pull-request rules. It contains **no required-status-check rule**. The legacy required-status-check list is empty and enforcement is off.

Thus it would be inaccurate to say main has no protection. The precise finding is that the inspected branch policy does not require passing acceptance checks. This remains the substantive concern in [issue #136, “Protect main with required CI merge gates”](https://github.com/isomorphisms/ai-ci/issues/136).

This conclusion comes from fresh configuration inspection, not an attempted failing merge. A later integration task must choose the always-applicable gates carefully, preserve legitimate conditional checks and show that valid work remains able to advance.

## 5. What Coxswain currently establishes

### A PR-specific loop exists

Current main contains a deterministic retirement path with collection, selection, attempted execution, durable receipts and recollection. It also contains complete-account validation and failed-write handling. It is incorrect to describe the repository as having no loop.

Its [contract](https://github.com/isomorphisms/coxswain/blob/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb/docs/contract.md) distinguishes CONTINUE, WAIT, HUMAN and provisional DONE. The required next question is whether those choices cause the correct work to happen and whether the consequences are observed.

### General continuation is not implemented on inspected main

The complete, untruncated tree at the inspected head has no `bin/cockswain-dispatch`. The existing [dispatcher test](https://github.com/isomorphisms/coxswain/blob/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb/tests/test-dispatch.sh) explicitly fails when that executable is missing.

The [Harness contract workflow](https://github.com/isomorphisms/coxswain/blob/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb/.github/workflows/harness.yml) does not run that test. Its green result cannot establish the general continuation boundary. This is a coverage finding about that workflow, not proof that the test has never been invoked anywhere else.

### Live adapters and model qualification remain separate unfinished work

[isomorphisms/coxswain PR #44, “Draft: connect Coxswain retirement to ai-ci live collection”](https://github.com/isomorphisms/coxswain/pull/44), at `ca38f44192c7bfcad48652ffe4a4f8cefa8fbcb6`, is still open and draft. Its current description retains incomplete multi-READY ordering, failed-write qualification, a complete live read-only sweep and persistent runner state. Merge writes are disabled by default; no scheduled autonomous runner is configured.

The [model-evaluation document](https://github.com/isomorphisms/coxswain/blob/f6ad9f2ff1a15676bfcc7a139e240bfedaf195fb/docs/model-evaluation.md) distinguishes harness qualification from model quality and keeps the recurring controller paused until a selected model and dispatch boundary have acceptance evidence. Public history extraction and label-sensitive ablation are useful harness properties, not successful unattended operation.

Two other drafts supply bounded owner interfaces:

- [isomorphisms/coxswain PR #43, “Reconcile Cat Food owner cells in Cockswain supervision”](https://github.com/isomorphisms/coxswain/pull/43) has host fixture controls, including rejection of build evidence used for physical completion. Its current description says live owner intake remains pending.
- [isomorphisms/coxswain PR #45, “Keep released Holomorphic defect obligations open in Cockswain”](https://github.com/isomorphisms/coxswain/pull/45) consumes eight released obligations, but retains independent incident verdict and authorized transitions as prerequisites to retirement.

These are valuable contributions. They cannot certify generic worker continuation or completion of all owner work.

## 6. Reconciliation of the October 10 numbered batch

| Job | Recovered original title | Present assessment and owner |
| --- | --- | --- |
| 1 | Fix the Ithon/Flexible Pipes version mismatch | Historical Ithon changes are merged; production runtime selection and actual consumer use are separate. Primarily Ithon, Flexible Pipes and Cat Food. |
| 2 | Make compiled Grease reliably available through Cat Food | Corrected managed-runtime requirement remains a qualified compatible non-C++ implementation. Partial runtime successes do not complete default delivery. Grease and Cat Food own this. |
| 3 | Reconcile FieldMouse's compiler pin and acceptance | Compiler migration and subsequent host qualification have landed. Broader browser/device behavior remains separate. Fieldmouse and Idriç own it. |
| 4 | Provide reusable, exact compiler/runtime bundles | Idriç and IDK candidate bundles have historical fresh-consumer evidence; corresponding PRs remain drafts. Publication/default installation/adoption are distinct. |
| 5 | Repair the IDK baseline workflow failure | Narrow workflow repair completed and merged into the intended `idk` branch. It does not establish all compiler semantics. |
| 6 | Establish a real hands-free job-submission boundary | Checked-in Flexible Pipes deployment remains inactive; a live submission/observation path has not been established by the reviewed evidence. Coxswain would consume that separate execution service. |

### Corrections to the prior status shorthand

**Job 1.** [dilapidated-shed/ithon PR #14, “Check control-flow cleanup and typed containers for FP2”](https://github.com/dilapidated-shed/ithon/pull/14) and [dilapidated-shed/ithon PR #15, “Check NumPy boundaries and qualify native Ithon through ICK”](https://github.com/dilapidated-shed/ithon/pull/15) are now merged. Both merged on October 19 in Detroit local time. Saying they are still an open stack is stale. Cat Food's inspected source selector follows Ithon main, but that does not establish the installed executable actually used by a production invocation.

**Job 2.** [Cat Food issue #131](https://github.com/isomorphisms/catfood/issues/131) preserves the later correction excluding C++ from the managed default. It also separates the compiled executable, legacy development launcher, legacy test harness and build dependencies. A harness failure cannot erase a separately successful compiled-runtime result; a successful ineligible C++ artifact cannot satisfy the corrected requirement.

**Job 3.** [dilapidated-shed/fieldmouse PR #11, “Migrate Field Mouse's Idriç evaluator to ÷”](https://github.com/dilapidated-shed/fieldmouse/pull/11) merged on October 12. [dilapidated-shed/fieldmouse PR #15, “Make the interpreter readable through named steps and clear module boundaries”](https://github.com/dilapidated-shed/fieldmouse/pull/15) subsequently merged and records preserved pinned/current compiler acceptance. The [current workflow](https://github.com/dilapidated-shed/fieldmouse/blob/master/.github/workflows/edric.yml) retains those distinct lanes. This does not establish complete HTML/JavaScript behavior on C67.

**Job 4.** [isomorphisms/catfood PR #134, “Earth 4A: package exact Idriç 94dfd99b and verify fresh-host Intervals”](https://github.com/isomorphisms/catfood/pull/134) remains draft at `1f67d04f0c1f056590070c1b7f59569bd3f6ed65`; its prominent historical receipt is for older packaging head `d35a0b028131ffe93c96c75e3949c38f1534df20`. [isomorphisms/ick PR #90, “Earth 4B: package pinned owned IDK and verify on a fresh Linux x86_64 host”](https://github.com/isomorphisms/ick/pull/90) remains draft at `5937a568836427791de948368e67396470860f08`, with historical separate-consumer qualification. Neither PR establishes a currently acquired published default bundle.

**Job 5.** [isomorphisms/ick PR #88, “CI: repair IDK DMD baseline workflow YAML without weakening BetterC checks”](https://github.com/isomorphisms/ick/pull/88) merged into `idk` on October 10. Its narrow workflow repair has a [failed original run](https://github.com/isomorphisms/ick/actions/runs/38076764766) and a [successful corrected run](https://github.com/isomorphisms/ick/actions/runs/38088404424). Reaching the intended durable branch counts; main was not the required destination.

**Job 6.** The inspected [client configuration](https://github.com/isomorphisms/flexible-pipes/blob/main/deployment/client.json) says `state=inactive`, with empty endpoint, certificate and accepted release. The [invocation documentation](https://github.com/isomorphisms/flexible-pipes/blob/main/docs/invocation.md) and [deployment requirements](https://github.com/isomorphisms/flexible-pipes/blob/main/deployment/README.md) distinguish local/source qualification from an active deployment and separate ChatGPT integration. This is not satisfied by creating another job issue or an offline adapter fixture.

### Why the 22-to-20 STAR count is unsuitable here

The October 19 census counted exclusive title prefixes across 427 accessible repositories. Its STAR category included application campaigns, general scope reviews and reports beginning “Star A1,” as well as central work.

The two closed STAR entries were a Programmers Keyboard recovery/planning job and its duplicate. Implementation children remained open. Therefore that count was neither twenty-two equivalent ai-ci tasks nor a measure of finished acceptance/supervision capability.

Of the ai-ci-hosted entries, [PR-JUDGE-01, issue #238](https://github.com/isomorphisms/ai-ci/issues/238), directly concerns intent-grounded review. [Issue #218](https://github.com/isomorphisms/ai-ci/issues/218) concerns companion builds, [issue #232](https://github.com/isomorphisms/ai-ci/issues/232) math applications, and [issue #239](https://github.com/isomorphisms/ai-ci/issues/239) a mixed build campaign. Core ai-ci obligations can be extracted from the mixed campaign without taking ownership of the whole campaign.

## 7. Revised priorities using existing work

### Primary assignment: assess adequacy, balance, omissions and priorities

The earlier version of this report proposed organizing the work around one complete rejection-to-completion cycle. The user challenged that framing. It is withdrawn: a successful cycle supplies evidence about the path exercised, but cannot establish everything ai-ci needs or determine the programme's priorities.

The current assignment is to judge whether ai-ci's requirements, mechanisms and actual use adequately address its purpose. Recover the August–September incidents and subsequent corrections, then look for consequential omissions outside the existing issue and fixture inventory. Examine substantive reasoning, explanation, useful accomplishment, correction continuity, evaluation quality, failure diagnosis and the burden of repeated human supervision. Distinguish implementation correctness, observed reliability and adequacy of the requirements themselves.

The working priority is actual compliance with the intended problem and material corrections, alongside the existing evidence-integrity mechanisms. Inspect emitted answers, plans and artifacts; preserve useful positive counterparts and independently challenge the evaluator. This is a revisable judgment, not an exhaustive account. No present or future model version receives an assumption of completeness. A bounded assessment can finish with supported findings, explicit limits and owned follow-ups without certifying the full programme.

The updated [ai-ci issue #171](https://github.com/isomorphisms/ai-ci/issues/171) owns that assessment and a conditional, bounded evaluation of actual answers and plans. It preserves [#58's methodology question](https://github.com/isomorphisms/ai-ci/issues/58) and the existing owners for defect propagation, domain failures and useful reasoning. [Coxswain issue #46](https://github.com/isomorphisms/coxswain/issues/46) now owns general worker continuation and independent assessment of supervisory judgment.

### Subordinate integration exercise: one rejected-result-to-completion cycle

Use an existing documented incident with an independently checkable result and an accessible execution path. The defect work under [ai-ci #183](https://github.com/isomorphisms/ai-ci/issues/183) and [Coxswain #32](https://github.com/isomorphisms/coxswain/issues/32) provides an existing candidate with preserved specimens and obligations. Verify the selected current scope before choosing it.

The complete exercise should show:

1. A worker stops at an incomplete or incorrectly accepted result.
2. ai-ci rejects the particular claim for an independently justified reason.
3. Coxswain retains the original obligation and chooses a concrete authorized next action.
4. The actual intended worker receives that continuation and starts work.
5. A material task change is observed: a relevant repair, executed check or completed prerequisite, rather than another promise.
6. The independent acceptance result is refreshed against the new work.
7. The result reaches its intended durable destination.
8. Coxswain retires only the scope that is actually complete, preserving remaining obligations.

Include a repeated-plan/no-op case, an interrupted dispatch, a failed action, a genuinely running dependency, an answerable case that does not need the human, and a genuinely human-only action. Preserve successful counterparts so stricter scrutiny does not create permanent stopping.

A stub worker can qualify interface mechanics. It cannot establish actual worker execution. If the declared external route is unavailable, retain that explicit execution dependency and identify its owner; do not claim that a fabricated task identifier or local receipt supplies the missing result.

### Existing work to assess and prioritize

| Existing owner/work | Bounded outcome to require |
| --- | --- |
| ai-ci #136, required merge gates | Bind the appropriate universal checks to real integration enforcement, preserve conditional checks, and demonstrate a legitimate passing path. This is one acceptance boundary, not the whole purpose of ai-ci. |
| Coxswain #46 and existing live-adapter work | Assess supervisory judgment and implement/qualify the missing worker continuation path, retain action identity across restarts, observe actual effects, and prevent repeated no-op work from becoming progress. Reuse the existing retirement mechanisms where applicable. |
| ai-ci #171 and original semantic cases | Assess adequacy and priorities, then justify a bounded selection of actual-output evaluations. Include wrong mathematical object, invented history, actual use of corrections and explanatory adequacy where a suitable oracle exists. Preserve uncertainty when judgment is unresolved. |
| ai-ci #181, #188 and #189 | Check the actual chosen owner/program/target and emitted answers/plans after a correction. Valid binding or retrieval alone cannot pass this outcome. Preserve useful positive cases. |
| ai-ci #183 with Coxswain #32 | Carry one human-found test defect through preserved specimen, independently justified sibling search, owner repairs and accepted disposition. Keep the affected population explicit. |
| ai-ci #238, PR-JUDGE-01 | Reuse its intent classification, effective-diff review and independent evidence requirements for the selected core work. Do not turn every review into another account-wide inventory. |

A suspected generator cause is a hypothesis. Investigate it without forcing a causal story or holding sound local repairs hostage to an unbounded fleet investigation. Known occurrences require explicit dispositions; unrelated work can continue.

Use Sun for unresolved semantics and causal/architectural choices, Earth for a bounded implementation and its meaningful tests, and Moon for mechanical propagation after the exact prerequisite is qualified. Child-job creation is an intermediate action; it does not satisfy an execution parent's completion condition.

## 8. What the acceptance ledger should measure

A core ledger should answer whether the original failure is prevented in the actual path and whether necessary work now advances.

| Program | Useful measures |
| --- | --- |
| ai-ci | Named incorrect claims rejected for the intended reason; correct counterparts accepted; selected cases actually run; original semantic requirements covered; real consumers selecting the repaired verifier; actual enforcement where required. |
| Coxswain | Unfinished obligations discovered; continuations actually received and started; material task-state changes; legitimate completions independently confirmed; failed/no-op attempts retained; unnecessary human interruptions; genuine blocked actions with a specific owner and next condition. |
| Joint result | A false completion is caught, the existing work is repaired, the new evidence is independently accepted, and the original obligation reaches its intended destination. |

Counts require a named population. An issue count, number of emitted jobs, workflow count or amount of generated code cannot substitute for these observations. A source-only task can finish on a durable branch; a task requiring actual deployment or device behavior retains those additional obligations.

The next assessment must support a judgment about adequacy and priorities, including needs the current ledger omits. A complete inspectable cycle can contribute integration evidence; it does not determine the whole agenda. New incidents, user corrections, changed mechanisms and contrary results must be able to revise the account while ai-ci, Coxswain, Flexible Pipes, Kitchen, the context service and Cat Food retain their separate responsibilities.
