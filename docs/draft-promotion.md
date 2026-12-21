# Draft promotion in the retirement loop

[Issue 47](https://github.com/isomorphisms/coxswain/issues/47) reproduced a
`CONTINUE / DRAFT / mark-ready` decision that never reached an executor.
This change brings the draft checks from
[the earlier selector work](https://github.com/isomorphisms/coxswain/commit/c1aa39799685b032244bffd27e26bf13643f7665)
into the account loop. It covers PR review, one part of
[continued supervision](https://github.com/isomorphisms/coxswain/issues/46).

## Reproduce offline

Use the ai-ci revision pinned in [harness.yml](../.github/workflows/harness.yml),
`e8bbab7e64048d0d2af7788f3356670d65c3cd59`. With `AICI_ROOT` set to its
absolute checkout path, run these from the Coxswain checkout on Linux
with sh, jq, awk, flock and coreutils.

```sh
sh tests/test-merge-state.sh
sh tests/test-pr-retirement.sh
sh tests/test-retirement-loop.sh
sh tests/test-draft-promotion.sh
```

The adapter test exercises ai-ci account discovery, collection, workflow
inspection and classification for one PR. Local responses replace GitHub
reads and a recording executable replaces `gh`. One recovery test deliberately
kills the controller process between dispatch and receipt finalization.

The [nine Tablature drafts](../tests/fixtures/tablature-drafts.tsv) use public
PR and workflow metadata from December 20–21, 2026. For each row, the PR and
run IDs resolve under [pull requests](https://github.com/dilapidated-shed/tablature/pulls)
and [workflow runs](https://github.com/dilapidated-shed/tablature/actions).
The first nine columns describe the observed revisions and associated runs.
The remaining columns give **test policy**. Checkout evidence, review grants,
post-write state and the complete nine-row account envelope are synthetic.
The mixed replay runs ai-ci's actual `merge/state.sh` on each snapshot.
The pinned account collector still selects one policy directory per repository
([ai-ci issue 407](https://github.com/isomorphisms/ai-ci/issues/407)).

The combined reader contains the charcoal, key spelling and original reader
heads. Compare those changes before retiring any parent. Its target remains a
feature branch. The simulated grant covers review there only. C67 latency
and live search stay unverified. A separate controls draft requires a phone
test before review. A failed legacy-trigger build retains its explicit hold.
One replay requests review once. A second replay surfaces the failed parent
build and makes no new write.

## Grant and execution

The selector ranks READY retirements first, then authorized review promotions.
A passing check alone leaves the draft in place. The promotion condition must
be named, `PASS`, and paired with `mark-ready`. The loop runs ai-ci again
and compares the resulting table byte for byte. It checks the PR identity,
reported and live base, and all blockers. A missing merge grant can coexist
with permission to seek review. Revocation and changed scope block promotion.

A trusted policy producer supplies the following extra keys in ai-ci's
`authorization.tsv`. The pinned collector copies this file verbatim. Refresh
the grant from the current authorization source on every collection. Never
derive it from CI, a PR description or the selector. Keep policies, the
collector and the executor outside the PR checkout.

| Key | Required value |
| --- | --- |
| `promotion_state`, `promotion_action` | `valid`, `mark-ready` |
| `promotion_repository`, `promotion_pr` | Exact destination repository and PR number |
| `promotion_head_sha` | Current head, also matching the observation's `head_sha` |
| `promotion_base_ref`, `promotion_base_sha` | Current target branch and revision |
| `promotion_condition` | Same named condition as in `pr.tsv` |
| `promotion_receipt_ref` | Reference to a distinct review grant |

The ordinary observation must have `scope_state=same` and `state=valid` or
`state=missing` for merge permission. A subsequent merge needs its own valid
authorization. A promotion grant cannot be reused for merge or close.

`COCKSWAIN_RETIREMENT_COLLECT_CMD` must perform a fresh complete sweep into
each supplied directory. Reusing cached responses across sweeps defeats
independent verification. The loop trusts this collector for live state.
The default action command must handle typed requests or refuse unknown
actions. For a merge-only adapter, route reviews separately by setting
`COCKSWAIN_RETIREMENT_PROMOTION_CMD` to the absolute path of
[bin/cockswain-mark-ready](../bin/cockswain-mark-ready). Use the same GitHub
identity for both readers and the writer. Without `--apply` the loop makes
no external writes.

The review executor recollects policy and observations, checks both revisions
and open review threads on GitHub, then calls `gh pr ready` once. GitHub
provides no atomic head comparison for this command. A change between the
last read and the write can still reach GitHub. A mismatch during subsequent
verification blocks further action and requires reconciliation.

## Receipts and restart

Keep the same private run directory across restarts. A promotion extends the
v1 request with owner, collection sequence, expected base, base ref, condition
and digest of the six observations and result table. The executor echoes
`expected_base`, `observed_base` and `base_ref` alongside the original
identity fields. Successful dispatch requires exit 0, `pre_action_state=DRAFT`,
`status=SUCCEEDED`, `result=MARKED_READY` and both expected revisions.

| Durable write status | What happens on the next complete sweep |
| --- | --- |
| `REFUSED` | No command ran. Recheck the missing grant. |
| `PENDING`, `UNCERTAIN`, `ACKNOWLEDGED` | Inspect the attempted PR before other work or DONE. Never repeat an uncertain write. |
| `FAILED` | Retry only an explicit `NOT_APPLIED` with `retryable=yes`, unchanged revisions, condition and authority, within the retry budget. |

The controller publishes `PENDING` before dispatch. Only a later verified
observation of that same open PR with `draft=no` adds
`confirmation_status=CONFIRMED`, links the new collection and records the
recomputed next action. A lost response stays distinguishable from an
acknowledgement. Confirmation establishes the observed state without
attributing the change to a particular writer. A missing PR, changed head
or base, or unchanged draft after an acknowledgement cannot count as progress.
The account digest may stay identical when both inventories say BLOCKED.
Inspect the per-PR snapshot digests and confirmation collection instead.
