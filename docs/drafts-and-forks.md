# Advancing drafts and fork contributions

## Find the next step

Run these commands from the Coxswain checkout with Grease, jq, git and an
authenticated GitHub CLI. The first three forms are read-only. Output is a TSV
table with one decision per inspected item. Keep it private when it includes
private repositories or review excerpts.

| Command | Scope |
| --- | --- |
| `grease bin/pr-followup.grease OWNER/REPO` | Open drafts and cross-repository PRs into this repository, across authors and target branches |
| `grease bin/pr-followup.grease OWNER/REPO NUMBER` | One PR, including an unregistered one |
| `grease bin/fork-review.grease OWNER/FORK [BRANCH]` | One source branch, defaulting to the fork's default, compared with its immediate parent's default branch |

The repository scan links an open parent PR when its head repository, branch
and revision match the child's live base. Work through the dependency first.
After advancing a parent, collect again. Never retarget a stack just because
a branch is named `main`.

A fork already contained upstream has no outstanding comparison work. Ahead
with a nonempty diff is a reason to review a contribution. Inspect divergence
separately. An existing PR takes precedence over opening another one. A closed
PR on the same head calls for checking why it closed. Check the upstream
repository for authority, including when the contributor owns the fork.

## Decide whether the draft still has a reason

Start with the actual failure, missing acceptance, review objection or
dependency. Confirm what would clear it. A phrase such as `CI pending` can
become obsolete when the exact checks pass. An unrelated successful build
cannot clear a physical test. Compare the description with the current diff,
discussion and acceptance records before promoting.

The scan flags hold language, unfinished checkboxes, work-in-progress titles
and labels. A maintainer can make a reason visible in the description with
`Coxswain-Hold: waiting for the field trial`. These text matches are leads to
verify. They cannot grant permission or prove a current block. A resolved or
quoted hold may still match. Reconcile it at the source before using the write
path. Free-form wording can also escape detection.

The account selector prefers authorized READY retirements, then eligible
review promotions, then ordinary repair. It examines all blockers on a PR.
A named, deliberate wait stays visible with its condition. Missing reasons
return `reconcile-draft-reason`. Failed and unverified conditions lead to
repair or verification. The merge adapter never receives a review request.

## Qualify one exact revision

Append `--policy POLICY_DIR` to the single-PR command for a read-only check
with the trusted ai-ci collection policy for that PR. Set `AICI_ROOT` to the
trusted ai-ci checkout and `AICI_REPOSITORY_ROOT` to the clean source checkout
at the PR head. The ai-ci collector also needs GitHub read access through
`GH_TOKEN` or `GITHUB_TOKEN`. Use the same identity for both readers. Keep
policy, credentials and executable code outside the untrusted source checkout.

The policy must declare the required checks and evidence, dependencies,
followers, current authorization observation and the draft condition. Refresh
these inputs before use. GitHub check names alone cannot establish checkout
identity. More than 100 checks, commit statuses or review threads require
additional investigation. Truncated evidence cannot authorize promotion.

For a separately authorized review action only, append
`--mark-ready HEAD_SHA BASE_SHA` after the policy directory. Both values are
full revisions from the reviewed decision. Coxswain recollects, requires an
explicit passing condition and checks for objections. Missing *merge* authority
alone can leave review possible. Revocation or ambiguity prevents promotion.
The command rechecks the PR immediately before the write and verifies the
draft flag and both revisions afterwards. GitHub's ready command has no atomic
head guard. If the result is uncertain, inspect the live state before retrying.

Recollect after promotion. A fork may become a merge candidate only after
fresh policy, review, target and permission checks. The follow-up commands
never merge, open, close, retarget, or comment on a PR. The existing
retirement controller and its credentialed adapter retain the final merge
decision. No scheduler is installed or enabled.

## Verification

CI runs the jq decision tests and the existing selector and retirement tests.
With `AICI_ROOT` set to the ai-ci revision pinned in the harness and `grease`
on the path, `grease tests/test-pr-followup.grease` also exercises the real
collector and classifier with a local GitHub fixture. It checks stale-base
refusal, a hold, one review write and a fresh fork decision.
