# Owner-record supervision

Cockswain consumes immutable snapshots of work owned elsewhere. It does not
move Cat Food cells, application policy, evidence, or attempt history into a
second canonical matrix.

Use the maintained `grease` executable on PATH. The harness builds the
Linux D package from Grease revision `6393511d2326c68ecb376ecab69b603f5fee971e`
and its recorded Oils source. Run `grease tests/test-owner-records.grease`
to exercise the controller with the retained plan and synthetic attempts.

`bin/cockswain-owner-collect OWNER_RECORD_DIRECTORY SNAPSHOT_DIRECTORY`
validates and snapshots four files:

- `owner-record.tsv`: the exact owner plan; the first supported producer is
  Cat Food `catfood-android-build-plan-v1`;
- `collection.tsv`: the Cockswain-side collection receipt, including the owner
  revision and locator, exact file digests, explicit cell/attempt denominators,
  page counts, and a positive completeness marker;
- `cells.tsv`: the lossless projection of stable owner cell identity, exact
  source/scope/material/policy/profile, acceptance kind, current dependency
  state, evidence identity, explicit reason and next action, and supported
  supersession;
- `attempts.tsv`: every observed attempt, including failed, interrupted,
  timed-out, skipped, and not-run attempts.

The collector reads the source twice around the copy. Ref or byte movement
during that interval rejects the snapshot. The projected work item retains the
cell and attempt rows instead of reducing them to a model summary.

`bin/cockswain-owner-state SNAPSHOT_DIRECTORY STATE_DIRECTORY` independently
revalidates the complete snapshot, records one digest-keyed scan receipt, and
selects one action. Failed and actionable mechanical cells select `CONTINUE`
before waits or physical/authority boundaries. A genuine unavailable or
in-flight dependency selects `WAIT`; a remaining physical or authority-only
cell selects `HUMAN`. `DONE` requires every declared cell to be complete,
explicitly unsupported/conditional with a reason, or validly superseded by a
same-scope cell.

The state directory retains the latest complete cell set and full attempt
history. A refresh may add attempts and obligations. It cannot omit a prior
cell or attempt, so interruption and retry do not erase a failure. Replaying
equal bytes reuses the same scan receipt and obligation identities.

Attempts within each cell are chronological and append-only. A later
failed or unfinished attempt on the same source and material invalidates
an earlier pass until the matching evidence is observed again. An active
target has one current cell. Prior cells may remain in the projection when
they point to a same-target successor with the same scope and acceptance
kind. Both current and superseded cells count toward the collection totals.
The policy and profile digests must match the plan's matrix and label hashes.
The supervisor checks the work item's collection digest before updating
the ledger. A busy or interrupted state directory fails closed.

Complete evidence must match the current source, material and acceptance kind.
A build receipt can complete a build cell. A physical cell requires a
physical receipt and its matching attempt. Unsupported or
conditional cells cannot carry PASS evidence. The Cat Food plan controls
whether a target is required, blocked, or incompatible. A required target
needs its evidence, a blocked target stays open until Cat Food resolves it,
and only a target declared incompatible may project as unsupported. The
plan's `not_run` acceptance field records planning scope. Execution evidence
comes from the corresponding attempts. Supersession requires an exact
evidence digest and a present successor for the same target, scope and
acceptance kind. A paired target cannot supersede another device's obligation.
Partial pagination, denominator mismatch, stale policy/profile/material,
changed refs, and absent evidence all reject before action selection.

`bin/cockswain-supervise` recognizes the collector's work item and routes these
objective states through the deterministic owner controller. It does not call a
model for this mechanical classification. Semantic claim interpretation still
requires a separately accepted model endpoint and its own qualification; no
fixture result is promoted to that boundary.

## Defect registrations

A work item with `state.defect_registration` set to
`2026-10-holomorphic-generated-test-proxy` selects the registered Holomorphic
incident. Point `COCKSWAIN_DEFECT_RELEASE_FILE` to the owner's
`incidents/2026-10-holomorphic-generated-test-proxy/release/obligations.tsv`
from ai-ci revision `07f84bd3f368efe393fcef6b740633078b2b22dc`.
The controller checks the published bytes before reading the list. It
continues the first ready obligation and includes every remaining owner
obligation and its evidence limit in the decision. The release supplies
registration and dependencies. Retirement additionally requires the
independent verdict and transition records from the owning repositories.

## Upstream compatibility inputs

[isomorphisms/catfood PR #143, “Bind Android currentness to approved package
graph (CF-A2-S2)”](https://github.com/isomorphisms/catfood/pull/143) landed at
`788c6e70b6f64d51f1daf5910cd5d8098d9da35d`. It supplies the approved
obligation and package-binding shape. The current fixture predates that merge,
and integration with the landed obligation and package records is pending.

[isomorphisms/ai-ci PR #286, “Preserve stage failures and attempt history in
aggregate verdicts”](https://github.com/isomorphisms/ai-ci/pull/286) landed at
`43b0ae8a012e1ca7acc7b2f0b14e797d60fa056a`. It supplies the observation
vocabulary and lossless-attempt requirement. Cockswain's current fixture
exercises its own attempt projection. Integration with the landed AI-CI
aggregate verdicts is pending.

No released BC-A06 transition producer was present at this head. The cell
projection retains explicit dependency state and evidenced supersession for
that producer, but end-to-end A06 consumption remains conditional on its exact
released bytes. This branch claims the Cockswain source/fixture boundary only.
