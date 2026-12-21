# Repairs for stalled pull requests

Review date **19 December 2026**. This record covers 11 proposed issues and 15 proposed additions to existing issues. The numbers identify proposals in this review. The links refer to the revisions and jobs examined on that date. Recheck the current branches and issue history before acting.

## Where to start

- **01 · Install the complete Idriç compiler API.** Prove that the external DEX backend builds with the compiler source tree unavailable.
- **06 · Recover the 38 transfer and delivery jobs.** Bring the existing source-build repairs into active branches. The other four archive failures belong to Wegert and Idriç CLI.
- **02 · Test the answers that passed.** Start with Yente, the heptagon icon and the bibliography. Keep each original mistake as a test that the fix must reject.

The review followed up on the December 17 inventory of 425 requests. It included additional failures tied to the same archive and used the updated runs for the RHS compiler interface and automated profile refresh. The findings below cover 80 public pull requests and describe the remaining checks for each proposal.

## Compiler and product defects

### 01 · Install both mathematical compiler modules and build DEX against a clean API installation

**New issue** · [isomorphisms/Idric](https://github.com/isomorphisms/Idric/issues)

Two independent jobs reached the end of a 295-module dependency graph. The installation contained 293 distinct compiled modules. Idris.ProcessIdr imports Compiler.MathematicalExport, which imports Compiler.MathematicalIR. Both are missing from the API package list. A downstream build of backend.ipkg then failed to find MathematicalExport.

Include both modules in _/idris2api.ipkg. Check that the installed package contains the modules its clients actually import. Use the existing external DEX backend as the consumer.

#### Acceptance tests

- [ ] Show the original failure with the old package. Install the candidate into an empty prefix. Exclude the compiler checkout, build tree and earlier installations from module search.
- [ ] Build the external backend using only that installation and its declared dependencies. Run the DEX and Reddit consumers through the previously failing stage with the candidate compiler pinned.
- [ ] Omit each module separately in disposable installs. Each omission must fail with the missing module named. Compare module names so the check survives future changes in the total count.
- [ ] Record downstream assembler failures separately. A successful API install establishes only that the consumers can load the modules.

#### Evidence

- [Idriç manifest](https://github.com/isomorphisms/Idric/blob/5601ad395c852602f680c953903ddfb019b6ae7f/_/idris2api.ipkg#L11-L23)
- [DEX consumer](https://github.com/fuego-ironworks/idric-arm-thumb/actions/runs/49713861646/job/153140703499)
- [Reddit consumer](https://github.com/fuego-ironworks/idric-arm-thumb/actions/runs/49713861601/job/153140702751)
- [Import from ProcessIdr](https://github.com/isomorphisms/Idric/blob/5601ad395c852602f680c953903ddfb019b6ae7f/Idris/ProcessIdr.idr#L12)
- [Import from MathematicalExport](https://github.com/isomorphisms/Idric/blob/5601ad395c852602f680c953903ddfb019b6ae7f/Compiler/MathematicalExport.idr#L1-L5)
- [fuego-ironworks/idric-arm-thumb PR #122, “Restore push checks without tripping the DEX isolation guard”](https://github.com/fuego-ironworks/idric-arm-thumb/pull/122)

---

### 02 · Test whether fresh Yente replies respect a correction without copying the example

**New issue** · [functorial-games/shallow](https://github.com/functorial-games/shallow/issues)

The trial admitted eight replies. Five repeated the schema example “One short utterance”, including the reply to Ari’s correction. The trial explicitly leaves voice quality open. A replay can faithfully preserve a bad reply.

Remove copyable example prose from the generation instructions. Preserve the eight original outputs as a regression set. Evaluate fresh generations on the existing fictional conversations, keeping format checks, audience permissions and conversational judgment separate.

#### Acceptance tests

- [ ] Change the wording of the schema example twice. A reply that echoes either example fails the content test. A literal ban on one phrase is insufficient.
- [ ] Hold the preceding conversation fixed. In one version Ari wants to attend most weeks without promising Zev’s time. In another Ari wants to go less often. Require each reply to be consistent with the correction. Reject a reply that invents a joint commitment.
- [ ] Include an unfamiliar paraphrase, an explicit deferral and a private fact unavailable to the current audience. Reject a continued interrogation after deferral or disclosure of that fact.
- [ ] Retain the allowed input and raw reply for each case. Report abstentions, mechanical rejection, meaning errors and independent voice judgments separately. Have a reviewer judge the responses without requiring an exact sentence.

#### Evidence

- [Trial results](https://github.com/functorial-games/shallow/actions/runs/49402529691/artifacts/16815087992)
- [Schema example](https://github.com/functorial-games/shallow/blob/872ff75486baaf756f670e4183e1ae6bb3d1d3b9/examples/autogenerated/yente-live-model/live_provider.pi#L14)
- [Correction and deferral](https://github.com/functorial-games/shallow/blob/794a45e770626ceca45ba7118d45d6af917b60a5/examples/autogenerated/yente-live-model/live_trial.pi#L52-L55)
- [Voice review](https://github.com/functorial-games/shallow/blob/794a45e770626ceca45ba7118d45d6af917b60a5/examples/autogenerated/yente-live-model/live_trial.pi#L115-L124)
- [Conversation policy](https://github.com/functorial-games/shallow/blob/794a45e770626ceca45ba7118d45d6af917b60a5/yente/conversation/materials/policy.md#L23-L33)
- [Related work on meaning](https://github.com/functorial-games/shallow/issues/19)
- [functorial-games/shallow PR #11, “Implement Yenta's audience-scoped conversation prototype”](https://github.com/functorial-games/shallow/pull/11)
- [functorial-games/shallow PR #22, “Admit and recover recorded Yente replies through fictional FastChat/SMS/CLI”](https://github.com/functorial-games/shallow/pull/22)

---

### 03 · Make three heptagons close at every interior vertex of the launcher icon

**New issue** · [isomorphismes/indras-pearls](https://github.com/isomorphismes/indras-pearls/issues)

The current {7,3} construction produces a 102.857° interior angle. Three such corners cover 308.571°, leaving 51.429°. The checked-in XML has the same error. Packaging the vector cannot detect it.

The generator uses the inradius formula for the half-side length. For unit curvature magnitude use cosh(side/2) = cos(π/7) / sin(π/3). Keep the native complex arithmetic and regenerate the drawable from the corrected construction.

#### Acceptance tests

- [ ] Calculate angles independently from the tangents to the geodesic arcs, before approximating arcs with line segments. Verify all seven interior angles of the central tile are 120° and three distinct incident tiles make one turn at each complete interior vertex.
- [ ] Check against the independent disk radius sqrt(cos(π/7 + π/3) / cos(π/7 − π/3)) ≈ 0.300742619. At the current scale and orientation the first y-coordinate rounds to 42.5718. It is currently 35.1151.
- [ ] Restore the old ratio in a negative test. The closure check must fail. Regenerate the XML twice, compare it with the checked-in drawable and inspect the icon actually selected by the APK.

#### Evidence

- [Generator](https://github.com/isomorphismes/indras-pearls/blob/1fda15f9e11448bfb9a2f1b94038183f5f415893/tools/generate_launcher_icon.c#L87-L98)
- [Generated vector](https://github.com/isomorphismes/indras-pearls/blob/1fda15f9e11448bfb9a2f1b94038183f5f415893/android/app/src/main/res/drawable/ic_indras_pearls.xml#L4)
- [isomorphismes/indras-pearls PR #21, “Generate {7,3} Poincaré launcher icon from native complex mathematics”](https://github.com/isomorphismes/indras-pearls/pull/21)

---

### 04 · Resolve paper identity before copying one-hop references into the 3SUM/APSP bibliography

**New issue** · [fuego-ironworks/idric-arm-thumb](https://github.com/fuego-ironworks/idric-arm-thumb/issues)

Han08, HT16 and Tak05 all received DOI 10.1007/s00453-007-9063-0 and the same 21 references. The 2016 and 2005 inputs describe different papers. Their matches scored 0.99035 and 0.89333 against a 0.88 cutoff. A separate equal-score test returned whichever DOI appeared first.

Check author, publication year, title and mathematical expressions before accepting a candidate. Preserve exponents and logarithmic factors when comparing titles. Require evidence for a version or alias that explains a discrepancy. Keep an ambiguous record unresolved and omit its outgoing references until identity is established.

#### Acceptance tests

- [ ] Retain Han08 as a positive control. Resolve HT16 and Tak05 independently or mark them unresolved. Neither may inherit the Han08 list on the present evidence.
- [ ] Reverse two equally scored distinct candidates. Both orders must produce the same unresolved outcome. A lone, high-scoring candidate with conflicting identity must also be rejected.
- [ ] Keep a verified alias of one work as a positive case. Audit every repeated DOI across distinct seed keys and record the reason for any retained alias.
- [ ] Regenerate the report and bibliography from the same inputs. Account for all 173 seed keys exactly once and reconcile accepted, ambiguous and missing counts with the generated references.

#### Evidence

- [2016 input](https://github.com/fuego-ironworks/idric-arm-thumb/blob/a733b1a361b39f7692db8ea850e5c9a3999a6745/books/3sum-apsp-2026/direct-citations.tsv#L103)
- [2016 result](https://github.com/fuego-ironworks/idric-arm-thumb/blob/a733b1a361b39f7692db8ea850e5c9a3999a6745/books/3sum-apsp-2026/one-hop-bibliography.md#L2858-L2860)
- [2005 input](https://github.com/fuego-ironworks/idric-arm-thumb/blob/a733b1a361b39f7692db8ea850e5c9a3999a6745/books/3sum-apsp-2026/direct-citations.tsv#L153)
- [2005 result](https://github.com/fuego-ironworks/idric-arm-thumb/blob/a733b1a361b39f7692db8ea850e5c9a3999a6745/books/3sum-apsp-2026/one-hop-bibliography.md#L3923-L3925)
- [Resolver](https://github.com/fuego-ironworks/idric-arm-thumb/blob/a733b1a361b39f7692db8ea850e5c9a3999a6745/books/3sum-apsp-2026/bibliography-spider.py#L193-L205)
- [HT16 score](https://github.com/fuego-ironworks/idric-arm-thumb/blob/a733b1a361b39f7692db8ea850e5c9a3999a6745/books/3sum-apsp-2026/spider-report.json#L1136-L1147)
- [Tak05 score](https://github.com/fuego-ironworks/idric-arm-thumb/blob/a733b1a361b39f7692db8ea850e5c9a3999a6745/books/3sum-apsp-2026/spider-report.json#L1656-L1667)
- [fuego-ironworks/idric-arm-thumb PR #112, “Generate one-level 3SUM/APSP bibliography”](https://github.com/fuego-ironworks/idric-arm-thumb/pull/112)

---

### 05 · Accept valid raw C1 characters in JSON strings and replay the retained job census page

**New issue** · [isomorphisms/Idric](https://github.com/isomorphisms/Idric/issues)

The retained 100-job response contains U+009D in job 3187422. The JSON lexer delegates to a broader character classification that rejects this code point. The job census stopped on this page. The original bytes still need a controlled replay through the compiled reader.

Narrow the raw-character rule in the JSON string lexer only. Keep the general control-character predicate unchanged. Add the minimal failing string to the public parser corpus. Update the CLI’s compiler pin when the repair is verified.

#### Acceptance tests

- [ ] Compare raw and escaped U+007F, U+0080, U+009D and U+009F. Both forms must decode identically. Reject literal U+0000 through U+001F in strings, malformed escapes and unescaped delimiters. Preserve the existing surrogate tests.
- [ ] Run the original CLI on the retained page and on a copy differing only in the escape for U+009D. Repeat with the repaired library. Preserve the original SHA-256 05176aa0a108189058d2f26c6cbbd5e8c08cc396015b89000ee89a3e28f2c656.
- [ ] Require 100 matching jobs including 3187422 and identical decoded descriptions. A changed hit count must still halt the census. Record any further parser failure independently of the live provider.

#### Evidence

- [Current lexer](https://github.com/isomorphisms/Idric/blob/5601ad395c852602f680c953903ddfb019b6ae7f/_/libs/contrib/Language/JSON/String/Lexer.idr#L25-L27)
- [RFC 8259 §7](https://www.rfc-editor.org/rfc/rfc8259.html#section-7)
- [Retained response](https://github.com/dilapidated-shed/idric-cli/pull/10#issuecomment-6317787816)
- [Consumer pin](https://github.com/dilapidated-shed/idric-cli/blob/230b9c44304573c920733f17fcd1346c9c23fef5/.github/workflows/amazon-jobs-idric.yml#L41-L47)
- [Corpus](https://github.com/isomorphisms/Idric/issues/73)
- [dilapidated-shed/idric-cli PR #10, “Add Idriç Amazon.jobs CLI with fail-closed organizational census”](https://github.com/dilapidated-shed/idric-cli/pull/10)

---

## Grease and its consumers

### 06 · Bring the existing Grease source builds into the active transfer and delivery branches

**Add to issue** · [isomorphisms/flexible-pipes issue #231](https://github.com/isomorphisms/flexible-pipes/issues/231)

The December 17 review found 42 failed jobs on 22 requests fetching artifact 12192502970. Of those, 38 are in ai-ci, Kitchen, Flexible Pipes and Cat Food. The four projects have already merged relevant source-build work. Older branches keep invoking the obsolete workflows. Wegert and Idriç CLI account for the other four. The Holomorphic producer also has a separate expiring input.

Group the affected branches by shared parent. For each still-needed change, bring in the relevant existing workflow repair once at the earliest shared parent. Check the action and the paired Flexible Pipes runner together. Carry forward unique feature tests, including negative cases. Skip redundant work only after comparing it with its successor.

#### Acceptance tests

- [ ] With an empty cache and the old download unavailable, run the actual delivery, transfer or installation checks for each affected branch. Record the source revisions, executable digest, job and checkout that ran.
- [ ] Reject a substituted executable and a mismatched action/runner pair before running the consumer. A successful shell startup alone is insufficient.
- [ ] Account for each of the 38 prior jobs by a new consumer run, a tested successor or a specific remaining blocker. Report unrelated failures separately. Keep historical receipts unchanged.

#### Evidence

- [Shared source build](https://github.com/isomorphisms/ai-ci/blob/76983db8e89eba874189baccad90c4aaca5cf6fd/grease-fixtures/README.md)
- [Kitchen repair](https://github.com/isomorphisms/kitchen/commit/e9e450f222720a86eb77bc6453552084910e1c5b)
- [Flexible Pipes repair](https://github.com/isomorphisms/flexible-pipes/commit/543b18ae60d7da1c4cef5538e50b1f44a6842691)
- [Cat Food repair](https://github.com/isomorphisms/catfood/commit/690ec7b6ce6431dfe7ca6c634cbe94452b721fd6)
- [Human-visible job delivery / delivery](https://github.com/isomorphisms/ai-ci/actions/runs/41984253695/job/127101177546)
- [isomorphisms/ai-ci PR #345, “Require a new Android boot identity before testing retained Pasteboard history”](https://github.com/isomorphisms/ai-ci/pull/345)
- [isomorphisms/kitchen PR #84, “Enforce stage results for the pinned IB source handoff”](https://github.com/isomorphisms/kitchen/pull/84)

---

### 07 · Run the real Wegert ICK producer without a retained Grease ZIP

**Add to issue** · [isomorphismes/wegert issue #68](https://github.com/isomorphismes/wegert/issues/68)

All three release-related branches pass their F-Droid recipe workflows. The separate ICK job stops before the producer when its Grease action requests the missing archive. Success of one build path leaves the other untested.

Qualify the source-built Grease host runtime against the unchanged Wegert producer. Integrate at the common buildserver branch. If the partial runtime lacks an operation, isolate that failing operation for Grease and keep the producer blocked.

#### Acceptance tests

- [ ] Use an empty runner without artifact 12192502970. Verify the pinned sources, compiler and resulting executable. Alter the binary after verification in a test and require rejection before production.
- [ ] Exercise the ICK application build on the parent and both dependent branches. Retain the resulting APK identity and separate recipe-build evidence for each.
- [ ] Keep default-branch ancestry, physical verification, release authorization and publication separate. No tag or external submission is needed for this test.

#### Evidence

- [Host action](https://github.com/isomorphismes/wegert/blob/ab10a9e163b4be1250cc369d98901c9cc48a6501/.github/actions/grease-host/action.yml#L9-L29)
- [Shared source build](https://github.com/isomorphisms/ai-ci/blob/76983db8e89eba874189baccad90c4aaca5cf6fd/grease-fixtures/README.md)
- [Recipe success](https://github.com/isomorphismes/wegert/actions/runs/49707960168)
- [isomorphismes/wegert PR #77, “Check the pinned F-Droid buildserver before compiling Wegert”](https://github.com/isomorphismes/wegert/pull/77)
- [isomorphismes/wegert PR #77, “Check the pinned F-Droid buildserver before compiling Wegert”](https://github.com/isomorphismes/wegert/pull/77)
- [isomorphismes/wegert PR #78, “Track the current F-Droid submission and check packaging fork visibility”](https://github.com/isomorphismes/wegert/pull/78)
- [isomorphismes/wegert PR #79, “Verify Wegert’s annotated release tag and rebuild the exact submission”](https://github.com/isomorphismes/wegert/pull/79)

---

### 08 · Run the installed NHTSA command from verified source-built Grease

**New issue** · [dilapidated-shed/idric-cli](https://github.com/dilapidated-shed/idric-cli/issues)

The repository’s host action still downloads archive 12192502970. The installed NHTSA VIN command check stopped there on a RentCast change. That failure established nothing about the new listing client.

Replace the host action’s expired input with a pinned, verified source build. Exercise the installed command with the existing NHTSA cases. Preserve the current provider checks and use the existing real installer.

#### Acceptance tests

- [ ] On a clean Linux runner with the old archive unavailable, build Grease, verify its provenance, install the CLI and run the existing VIN acceptance cases via the installed entry point.
- [ ] Reject a missing build record or changed executable. Make a deliberately bad VIN result fail the consumer test so an empty or skipped run cannot pass.
- [ ] Retain the runtime and installed command identities. Report a provider or credential problem independently. This issue requires no paid RentCast query.

#### Evidence

- [Host action](https://github.com/dilapidated-shed/idric-cli/blob/8b6aec4ba89d2ca74bf72ed758fb5667e8453091/.github/actions/grease-host/action.yml)
- [Shared source build](https://github.com/isomorphisms/ai-ci/blob/76983db8e89eba874189baccad90c4aaca5cf6fd/grease-fixtures/README.md)
- [NHTSA VIN installed-command acceptance / nhtsa-vin](https://github.com/dilapidated-shed/idric-cli/actions/runs/46272194965/job/141380352956)
- [dilapidated-shed/idric-cli PR #12, “Add a typed RentCast rental-listing client”](https://github.com/dilapidated-shed/idric-cli/pull/12)

---

### 09 · Reproduce Holomorphic’s generated fragment after both Grease archives expire

**Add to issue** · [isomorphisms/flexible-pipes issue #227](https://github.com/isomorphisms/flexible-pipes/issues/227)

The project workflow requests 12192502970. The temporary replacement 16578381040 expired December 18. Its producer run now lists no downloadable artifact. Earlier successful runs supply a useful comparison.

Qualify the verified source build in the Flexible Pipes producer and the application caller together. Keep the checked shader, input program, compiler and numerical fixtures fixed while changing runtime acquisition.

#### Acceptance tests

- [ ] Run both jobs with neither archive available. Compare each generated fragment and interface against its own retained result for the same inputs. Record any byte difference and explain it before accepting a new baseline.
- [ ] Run the existing numerical and rendering checks. Deliberately change the fragment to make the comparison fail. Preserve historical ZIP hashes as historical evidence.
- [ ] Keep the host result separate from Android compiler failures and physical C67 frame timing.

#### Evidence

- [Producer workflow](https://github.com/isomorphisms/flexible-pipes/blob/998deab56b103e475dea05d13c8eb686109bf888/.github/workflows/holomorphic-gpu-repair-01.yml#L50-L66)
- [Temporary archive source](https://github.com/dilapidated-shed/grease/actions/runs/48890971768)
- [Earlier producer](https://github.com/isomorphisms/flexible-pipes/actions/runs/49667731638/job/152983231100)
- [Earlier caller](https://github.com/isomorphismes/holomorphic/actions/runs/49668248193/job/152985078985)
- [isomorphisms/flexible-pipes PR #265, “Restore the exact Holomorphic Grease engine from an available archive”](https://github.com/isomorphisms/flexible-pipes/pull/265)
- [isomorphismes/holomorphic PR #71, “Follow a pixel through Holomorphic with named field and colour functions”](https://github.com/isomorphismes/holomorphic/pull/71)

---

### 10 · Use the unchanged Icky Lua producer to qualify the C++-free runtime for Young Tableaux

**Add to issue** · [dilapidated-shed/grease issue #58](https://github.com/dilapidated-shed/grease/issues/58)

The managed producer deliberately stops before Lua qualification. A partial native D runtime can pass host fixture suites without implementing every operation the producer needs. The Young Tableaux mathematical checks passed separately.

Repeat the owner’s failing controls on the current native implementation. Isolate any remaining incompatibilities using the real producer. Keep the independent source, build and dependency checks. Replace the unconditional stop only when the approved runtime can actually execute the producer.

#### Acceptance tests

- [ ] Recheck negated pipelines, negated compound commands and parse-only redirected exit. Compare status, outputs and side effects with the accepted reference. Preserve refusal of invalid input.
- [ ] Execute the unchanged qualify-icky-lua.grease and its rejection tests. Independently verify the compiler, static and transitive dependencies, and executable identity. Reject a substituted runtime.
- [ ] Have Flexible Pipes consume those results, then exercise Young Tableaux packaging and Cat Food admission on their actual current revisions. Record device install, stepping and persistence separately. The Cat Food source branch and the PR commit differed in the review.

#### Evidence

- [Gate](https://github.com/isomorphisms/flexible-pipes/blob/68c53d0daa64ec998701060abaaf225752ea1e93/.github/workflows/modified-lua-runtime.yml#L19-L36)
- [Owner’s recorded failures](https://github.com/dilapidated-shed/grease/issues/58#issuecomment-6906487342)
- [Newer gate](https://github.com/isomorphisms/catfood/blob/dd370e50290bbed93c2e4c6e2235f1426fb210aa/.github/workflows/apk-delivery.yml#L13-L16)
- [Runtime policy](https://github.com/isomorphisms/flexible-pipes/issues/67)
- [Lua owner](https://github.com/isomorphisms/flexible-pipes/issues/51)
- [Application owner](https://github.com/isomorphismes/young-tableaux/issues/21)
- [isomorphisms/flexible-pipes PR #52, “Qualify modified Icky Lua interpreter and embedded runtime through exact ICK”](https://github.com/isomorphisms/flexible-pipes/pull/52)
- [isomorphismes/young-tableaux PR #22, “Execute and qualify typed RSK and jeu de taquin boundaries”](https://github.com/isomorphismes/young-tableaux/pull/22)
- [isomorphisms/catfood PR #147, “Qualify Young Tableaux's paired Android identity and artifact delivery”](https://github.com/isomorphisms/catfood/pull/147)

---

## Tests that can accept an incorrect result

### 11 · Require an actual exit code before accepting a failed shopping stage

**Add to issue** · [isomorphisms/flexible-pipes issue #260](https://github.com/isomorphisms/flexible-pipes/issues/260)

The independent ai-ci verifier uses exit_code != 0 in the failure case. Missing, null, false and the string “0” all satisfied that expression in the review. A verifier can therefore accept a failure with no meaningful process result.

In ai-ci, require a present integer exit code from the checked stage. Keep the binding to the repository, pipeline, command and observed output. Run the check on actual Flexible Pipes receipts and copies with only the exit field changed.

#### Acceptance tests

- [ ] Accept numeric zero for success and a recorded nonzero integer such as 2 for failure. Reject a missing field, null, booleans, strings and fractions on both paths.
- [ ] Reject numeric zero for failure and 2 for success. Keep the existing command and output substitutions as failing controls. Confirm the modified verifier itself ran.

#### Evidence

- [Predicate](https://github.com/isomorphisms/ai-ci/blob/ec1d7b0814dad8caf6198d5842ab68b2d41ee0b9/amazon-shopping/check-receipts.sh#L55-L63)
- [Independent verification assignment](https://github.com/isomorphisms/flexible-pipes/issues/260#issuecomment-6523918145)
- [isomorphisms/ai-ci PR #328, “Independently verify Amazon shopping receipts and rejecting mutants (#260)”](https://github.com/isomorphisms/ai-ci/pull/328)

---

### 12 · Preserve the old cart row whenever the delivered total differs from the quote

**Add to issue** · [isomorphisms/ib issue #172](https://github.com/isomorphisms/ib/issues/172)

new_line_matches accepts observed ≤ quoted. An otherwise matching replacement at $8.99 therefore satisfies a $9.00 quote. The specification requires an exact verified total before removing the unavailable row.

Compare known delivered totals in integer minor units for exact equality. Preserve the requirements for currency, listing, seller, quantity, edition, condition and fresh observation.

#### Acceptance tests

- [ ] For a $9.00 quote, try $8.99, $9.00, $9.01 and an unknown amount with everything else identical. Only $9.00 may authorize removing the specific old row.
- [ ] Keep the old row for wrong currency, duplicate replacement lines or a stale read. Verify the emitted intent in the pure Idriç test without contacting a merchant.

#### Evidence

- [Predicate](https://github.com/isomorphisms/ib/blob/17aa2db0f630b926dd7aaa39a5c00424ffa37143/src/IB/CartRepair.idric#L209-L224)
- [isomorphisms/ib PR #173, “Introduce Idriç cart-repair transaction policy (no site effects)”](https://github.com/isomorphisms/ib/pull/173)

---

### 13 · Verify the Cat Food wrapper that actually starts the product lookup

**Add to issue** · [isomorphisms/kitchen issue #79](https://github.com/isomorphisms/kitchen/issues/79)

Kitchen checks the source checkout, then relies on a marker comment to recognize the executable wrapper. A modified wrapper can retain the marker while running different code.

Bind the resolved launcher to the reviewed Cat Food recipe and source. Compare the exact bytes that will execute. Keep the supported explicit-path and Termux installations and preserve argument boundaries.

#### Acceptance tests

- [ ] Use a fixture with an unchanged verified checkout and a modified launcher that keeps the marker. It must fail before any command is invoked.
- [ ] Run the genuine launcher with and without PREFIX and with multiword arguments. Verify the expected program, revision, arguments and exit status offline.

#### Evidence

- [Wrapper rule](https://github.com/isomorphisms/kitchen/blob/8f512749602b80f36864f17e9fc12212aec50f41/tasks/product-lookup/amazon-az.sh#L48-L71)
- [isomorphisms/kitchen PR #80, “Verify Cat Food and Termux AZ command locations without forced PREFIX (#79)”](https://github.com/isomorphisms/kitchen/pull/80)

---

### 14 · Distinguish a known ICK header limitation from an arbitrary build failure on C67

**Add to issue** · [isomorphisms/flexible-pipes issue #44](https://github.com/isomorphisms/flexible-pipes/issues/44)

The paired conversation build treats every C67 ICK error as the same Bionic header problem and switches compilers. It runs llvm-readelf without validating the target it reports.

Use an alternate compiler only for an explicitly permitted, reproduced limitation. Keep the ICK diagnostic, compiler identity and actual route. Parse the finished binary’s class, machine and interpreter for each device.

#### Acceptance tests

- [ ] Make an unrelated compiler error stop the build without invoking an alternate compiler. Exercise the documented Bionic case separately under the existing policy.
- [ ] Pass a 32-bit ARM A1 output and a 64-bit AArch64 C67 output. Swap the files and independently alter the declared interpreter. Reject each mismatch before delivery.

#### Evidence

- [Build logic](https://github.com/isomorphisms/flexible-pipes/blob/6810dc0dd81dad0ccbba882e7c696fbaef13e329/examples/autogenerated/conversation-paired-build/build.pi#L44-L78)
- [Conversation task](https://github.com/isomorphisms/flexible-pipes/issues/44#issuecomment-6170103490)
- [Compiler evidence](https://github.com/isomorphisms/ai-ci/issues/175)
- [isomorphisms/flexible-pipes PR #47, “Produce paired A1 and C67 conversation runtime builds”](https://github.com/isomorphisms/flexible-pipes/pull/47)

---

### 15 · Run the actual left-aligned E5M3 experiment in both IDK compiler modes

**Add to issue** · [isomorphisms/flexible-pipes issue #65](https://github.com/isomorphisms/flexible-pipes/issues/65)

The successful compact-representation check builds a different acceptance program. It cannot verify the left-aligned nine-bit experiment.

Use the assigned qualification in isomorphisms/ick. Build and execute dmd/qualification/e5m3-left/acceptance.d in debug and optimized modes. Keep this experiment separate from standard E4M3 and E5M2.

#### Acceptance tests

- [ ] Report the executable, source revision and actual count of values, ordered pairs and rounding boundaries in both modes. Require the existing exact oracle to agree.
- [ ] Change the halfway rounding rule in a disposable copy and demonstrate rejection. A host pass gives no ARM timing or device result.

#### Evidence

- [Existing workflow](https://github.com/isomorphisms/ick/blob/7db582f539d4be496e716616ac8ea6a6f6ed514a/.github/workflows/dmd-representations.yml)
- [Experiment](https://github.com/isomorphisms/ick/blob/7db582f539d4be496e716616ac8ea6a6f6ed514a/dmd/qualification/e5m3-left/acceptance.d)
- [Assignment](https://github.com/isomorphisms/ick/pull/78#issuecomment-6548410404)
- [FP8 distinction](https://github.com/isomorphisms/flexible-pipes/issues/83)
- [isomorphisms/ick PR #78, “IDK: Test left-aligned E5M3 storage as an isolated experiment”](https://github.com/isomorphisms/ick/pull/78)

---

### 16 · Check the restored polynomial in presented Android frames independently of system icons

**New issue** · [isomorphismes/coefficient-root-dance](https://github.com/isomorphismes/coefficient-root-dance/issues)

On Android 14, one relaunch capture was black across all 921,600 pixels despite the focus and renderer checks passing. In the reverse direction, the 1,675 changed pixels inside the asserted crop lay entirely in system-bar rows 11–36. One capture does not establish a persistent black screen.

Identify the actual app surface from the window bounds and insets. After relaunch retain successive frames and their times up to a documented timeout. Match the moved root and coefficients against the pre-relaunch state. Record the first black frame even if the renderer recovers.

#### Acceptance tests

- [ ] Replay both retained image pairs. The status-icon change alone must leave the polynomial comparison unchanged. A black frame cannot count as a restored polynomial.
- [ ] Test a delayed good frame, an indefinitely black sequence, a stale polynomial and a displaced root. Distinguish recovery from timeout. Confirm the grader rejects a real app-pixel change.
- [ ] Repeat both display-mode directions on API 34 with APIs 29 and 35 as controls. Verify the observed mode and system bars separately.

#### Evidence

- [Comparator](https://github.com/isomorphismes/coefficient-root-dance/blob/a7d7b2a04628b7b995bef1016f48ff2c66f393e2/examples/autogenerated/charcoal-rootdance-state/compare.pi#L20-L32)
- [Black frame](https://github.com/isomorphismes/coefficient-root-dance/actions/runs/42043689153/artifacts/13423628856)
- [Status bar](https://github.com/isomorphismes/coefficient-root-dance/actions/runs/42043689153/artifacts/13423363949)
- [Mode audit](https://github.com/isomorphisms/ai-ci/actions/runs/47659710974/job/146114208167)
- [isomorphismes/coefficient-root-dance PR #8, “Use charcoal and preserve polynomial state across Activity relaunch”](https://github.com/isomorphismes/coefficient-root-dance/pull/8)
- [isomorphisms/ai-ci PR #348, “Read retained actual root-drag failure logs and shader-color pixels”](https://github.com/isomorphisms/ai-ci/pull/348)

---

### 17 · Prove that the new tests catch the original wrong answers

**Add to issue** · [isomorphisms/ai-ci issue #406](https://github.com/isomorphisms/ai-ci/issues/406)

Several successful workflows proved a build, an admitted reply or a readable file while leaving the substantive behavior unchecked. A rerun of the same examples could reproduce the mistake and stay green.

Use the existing related-test work to run project-owned examples in pairs. State the expected change before generating the second input. Keep the original bad result as a control against a grader that accepts everything.

#### Acceptance tests

- [ ] Permute bibliography candidates while keeping identity fixed. The answer must be stable or explicitly ambiguous. Reverse Ari’s stated preference while keeping the audience fixed. A response that still assumes the old preference must fail.
- [ ] Retain the incorrect heptagon formula, a missing exit code and an app screenshot with only system-bar changes. Verify the first two fail and the last does not change the app-state result.
- [ ] Report each case, expected relation, observed result and grader outcome. Show that a deliberately weakened grader fails the suite. Keep model voice review separate from mechanical admission.

#### Evidence

- [fuego-ironworks/idric-arm-thumb PR #112, “Generate one-level 3SUM/APSP bibliography”](https://github.com/fuego-ironworks/idric-arm-thumb/pull/112)
- [functorial-games/shallow PR #11, “Implement Yenta's audience-scoped conversation prototype”](https://github.com/functorial-games/shallow/pull/11)
- [isomorphismes/indras-pearls PR #21, “Generate {7,3} Poincaré launcher icon from native complex mathematics”](https://github.com/isomorphismes/indras-pearls/pull/21)
- [isomorphisms/ai-ci PR #328, “Independently verify Amazon shopping receipts and rejecting mutants (#260)”](https://github.com/isomorphisms/ai-ci/pull/328)
- [isomorphismes/coefficient-root-dance PR #8, “Use charcoal and preserve polynomial state across Activity relaunch”](https://github.com/isomorphismes/coefficient-root-dance/pull/8)

---

## Build, delivery and deployment

### 18 · Keep Grease’s Python 2 imports out of Ithon’s F-Droid recipe checks

**New issue** · [isomorphisms/catfood](https://github.com/isomorphisms/catfood/issues)

The Grease launcher exports its Python 2 vendor directory through PYTHONPATH. The F-Droid recipe step launches Ithon with that path. Its import of typing resolves to the Python 2 copy and crashes on basestring before the submission check.

Isolate the inherited vendor path at the Ithon invocation. Preserve the configured Ithon and PyYAML dependencies and Grease’s own environment. Keep the existing check against local Git remotes.

#### Acceptance tests

- [ ] Run the same local submission preview with a clean environment and then with the known conflicting path. Compare the generated app metadata, ICK.yml and AICI.yml byte for byte.
- [ ] Show the original failure before the change. With divergent source-library input, require refusal and no changed destination refs. Do not submit or change repository visibility.

#### Evidence

- [Exported path](https://github.com/isomorphisms/catfood/blob/487a8cf0123625f49f6657fccccc3d331a38f74f/build-tools.sh#L94-L95)
- [Ithon call](https://github.com/isomorphisms/catfood/blob/487a8cf0123625f49f6657fccccc3d331a38f74f/fdroid-deploy.ysh#L295)
- [Regression](https://github.com/isomorphisms/catfood/actions/runs/49708336786/job/153134297342)
- [isomorphisms/catfood PR #178, “Keep reviewed F-Droid source libraries and refuse divergent submissions”](https://github.com/isomorphisms/catfood/pull/178)

---

### 19 · Preserve custom Git fetch rules while removing obsolete default-branch requests

**New issue** · [isomorphisms/catfood](https://github.com/isomorphisms/catfood/issues)

The migration can fetch the new project branch explicitly while a later plain fetch still asks for a retired branch. The remaining hosted failure on the migration change independently reports missing follower records.

The current code treats the multi-line output of git config --get-all as one rule. Cover clones with both an old and a current fetch mapping. Replace only a recognized obsolete default rule. Preserve unrelated mappings and local work. Refuse ambiguous custom destinations without mutation. Record the outstanding follower checks for the actual revision.

#### Acceptance tests

- [ ] Test a fresh clone, an old narrow clone, a dual mapping, a wildcard and a conflicting custom mapping. Run the actual updater twice, then fetch normally after advancing a disposable remote.
- [ ] Check the local branches, dirty files and unrelated rules for preservation. Require a clear refusal for a missing new branch.
- [ ] Reconcile each target against the actual source revision. Label pending device work as pending. A record alone cannot prove a device test passed.

#### Evidence

- [Fetch rule matching](https://github.com/isomorphisms/catfood/blob/acdf68bb5ba85a48215d65baed11966400480c41/ci/repositories.sh#L60-L71)
- [Follower policy](https://github.com/isomorphisms/catfood/blob/acdf68bb5ba85a48215d65baed11966400480c41/docs/followers.md#L7-L15)
- [follower-reconciliation / follower-reconciliation](https://github.com/isomorphisms/catfood/actions/runs/49713857580/job/153140687502)
- [Existing dependency work](https://github.com/isomorphisms/catfood/issues/95)
- [isomorphisms/catfood PR #179, “Track project branches in Cat Food and migrate old single-branch clones”](https://github.com/isomorphisms/catfood/pull/179)
- [isomorphisms/catfood PR #180, “Admit source-built Grease for the RHS host profile”](https://github.com/isomorphisms/catfood/pull/180)

---

### 20 · Qualify stable signing after the repository move and prove a data-preserving update

**Add to issue** · [bl4ckb4ll/remind-me-to-read issue #3](https://github.com/bl4ckb4ll/remind-me-to-read/issues/3)

The protected signing job was skipped. Both its guard and the previous-build verifier still check the former repository identity. The pinned signing registry also lacks org.isomorphisms.remindmetoread. Earlier C67 builds have different certificates.

Verify the trusted owner and project branch in both checks. Register the verified public signer fingerprint and pin the verifier containing it. Keep signing material in the protected environment. Preserve the backup and restore route for existing users with a different certificate.

#### Acceptance tests

- [ ] Refuse a fork, wrong ref, substituted earlier build, unknown signer or changed package. A skipped signing job leaves acceptance open.
- [ ] Produce two separately authorized builds and verify certificate continuity on both A1 and C67. Install over the matching older build and verify reading positions, imported titles and saved state.
- [ ] For a different-key install, prove a complete verified backup and restoration on disposable data first. Do not uninstall a user’s existing application as a test.

#### Evidence

- [Skipped job](https://github.com/bl4ckb4ll/remind-me-to-read/actions/runs/39614833313/job/119274634603)
- [Job guard](https://github.com/bl4ckb4ll/remind-me-to-read/blob/15033b9188c7367d2cc0a627f6c0991af074fa23/.github/workflows/android.yml#L39-L42)
- [Verifier](https://github.com/bl4ckb4ll/remind-me-to-read/blob/15033b9188c7367d2cc0a627f6c0991af074fa23/ci/verify-prior-artifact.sh#L14-L40)
- [Signing registry](https://github.com/isomorphisms/ai-ci/blob/837d0a214c82c7be01cd25d5c114ee8057025f5c/android-signing/identities.tsv)
- [Independent acceptance](https://github.com/isomorphisms/ai-ci/issues/306)
- [bl4ckb4ll/remind-me-to-read PR #1, “Implement reading app scanning, ReadEra savepoints and book-stack photo OCR”](https://github.com/bl4ckb4ll/remind-me-to-read/pull/1)
- [bl4ckb4ll/remind-me-to-read PR #4, “Repair APK signer continuity and add lossless local library backup/restore”](https://github.com/bl4ckb4ll/remind-me-to-read/pull/4)

---

### 21 · Separate current prerelease authorization from the original APK build branch

**New issue** · [isomorphismes/spinor](https://github.com/isomorphismes/spinor/issues)

The proposed workflow expects main both for the current publication event and for the October build. The current project branch is spinor. The older build really did run on main. Changing every occurrence would reject the intended evidence.

Validate current event authority separately from the historical build identity. Keep ordinary pushes unable to publish. Check the historical run, revision, APK hashes, package, ABI, signing certificate and destination tag before proposing release.

#### Acceptance tests

- [ ] Use a non-publishing test with the current branch and the original main build. Reject a substituted run, wrong revision or certificate, pre-existing tag, unapproved event and ordinary project push.
- [ ] Inspect both the trigger and the inner authorization check together. Verify no release or tag was created. If historical inputs disappear, record missing evidence and require a separately qualified candidate.

#### Evidence

- [Publication rules](https://github.com/isomorphismes/spinor/blob/c8806a0001e2e430c63b53e9100a1d72e323e980/.github/workflows/publish-prerelease.yml#L3-L34)
- [Original build](https://github.com/isomorphismes/spinor/actions/runs/38498203548)
- [Separate trigger change](https://github.com/isomorphismes/spinor/commit/9218ac8454ba02b60537b3aa698f10846765c5ac)
- [isomorphismes/spinor PR #9, “Publish source-bound refreshed public Spinor test APKs”](https://github.com/isomorphismes/spinor/pull/9)

---

### 22 · Find why the ARMv7 Termux build container exits before package setup

**New issue** · [isomorphisms/ir](https://github.com/isomorphisms/ir/issues)

The workflow pulled the ARM image successfully. Docker then reported the container was no longer running at the first setup operation. The log cannot establish an IR compiler failure.

Retain the failed container’s exit status, platform, entry point and startup log before cleanup. Use the same image digest and runner type to reproduce the first exit. Repair the first confirmed incompatibility.

#### Acceptance tests

- [ ] Demonstrate that early termination yields the original cause and prevents a misleading sequence of setup errors.
- [ ] On the repaired run, verify the intended ARMv7 environment, build the package and execute its existing smoke test inside that environment.

#### Evidence

- [ARMv7 Termux binary / build](https://github.com/isomorphisms/ir/actions/runs/49714535401/job/153142961957)
- [isomorphisms/ir PR #25, “Follow the ir branch in CI”](https://github.com/isomorphisms/ir/pull/25)

---

### 23 · Separate missing Android runner prerequisites from compiler and delivery verdicts

**Add to issue** · [isomorphisms/ai-ci issue #175](https://github.com/isomorphisms/ai-ci/issues/175)

The Android producer witness stopped for missing independent qualification material and an absent deployed release. Flexible Pipes also deliberately reports DEPLOYMENT_INACTIVE. Other compiler jobs stopped on an Ubuntu package index HTTP 403.

Identify which inputs each runner actually needs. Keep the privileged independent checks on the appropriate runner. Isolate a dependency fetch failure from inactive deployment, and both from a failing compiler test. Keep the release requirement in force.

#### Acceptance tests

- [ ] Exercise missing prerequisites, deliberately inactive deployment and an unavailable package source separately. Each must identify its own blocker and leave downstream acceptance unverified.
- [ ] Run eligible compiler checks on a provisioned runner. Confirm that a mismatched or absent independent witness is still rejected. No fixture may authorize a deployment.
- [ ] Repeat the affected framebuffer and ARM64 jobs after dependency retrieval succeeds. Do not switch on deployment to obtain a passing workflow.

#### Evidence

- [Android producer artifact, execution and deployment qualification / deployed-authority](https://github.com/isomorphisms/ai-ci/actions/runs/45097551466/job/137440637555)
- [Android producer artifact, execution and deployment qualification / candidate-qualification](https://github.com/isomorphisms/ai-ci/actions/runs/45097551466/job/137440637731)
- [Readiness logic](https://github.com/isomorphisms/flexible-pipes/blob/db992b241d0baff4e23ccae175d45057042631ec/scripts/github-event.pi#L12-L21)
- [follower-ledger / follower-ledger](https://github.com/isomorphisms/ai-ci/actions/runs/49707508684/job/153119660403)
- [CI / Source-built Java-free application / build-native (arm64-v8a, aarch64-linux-gnu, binutils-aarch64-linux-gnu)](https://github.com/isomorphismes/algebraic-variety-explorer-mobile/actions/runs/49706912242/job/153117684153)
- [Producer policy](https://github.com/isomorphisms/ai-ci/issues/207)
- [isomorphisms/ai-ci PR #289, “BC-P01-S01 — Witness the compiler and its actual descendants before admitting producer output”](https://github.com/isomorphisms/ai-ci/pull/289)
- [isomorphisms/flexible-pipes PR #294, “Validate pipeline and Android ancestry against project branches”](https://github.com/isomorphisms/flexible-pipes/pull/294)
- [isomorphisms/ai-ci PR #403, “Bind F-Droid candidate evidence to one contract and build attempt”](https://github.com/isomorphisms/ai-ci/pull/403)
- [isomorphismes/algebraic-variety-explorer-mobile PR #49, “Verify the pinned F-Droid buildserver before compiling Surfer”](https://github.com/isomorphismes/algebraic-variety-explorer-mobile/pull/49)

---

### 24 · Retest the full equation-to-SURFER path with the newer IB parser revision

**Add to issue** · [isomorphisms/flexible-pipes issue #239](https://github.com/isomorphisms/flexible-pipes/issues/239)

The registered pipeline pinned a revision that stopped at ExactSurfaceReceipt line 13. A later IB run passed equation extraction with the same Idriç and SURFER revisions before encountering a separate browser problem.

Review the changed IB files and update the workflow and source-pin table together. Keep the known equation input and consumer versions fixed on the first rerun. Preserve the independent verifier.

#### Acceptance tests

- [ ] Reproduce the old parser failure, then demonstrate successful extraction, exact source attribution and SURFER input through the registered pipeline.
- [ ] Change an equation or source location and require independent rejection. Report any later live browser failure at its actual step. Keep physical-device claims separate.

#### Evidence

- [Recorded failure](https://github.com/isomorphisms/flexible-pipes/actions/runs/39600356900/artifacts/12346324319)
- [Later result](https://github.com/isomorphisms/ib/actions/runs/46919159075/job/143595458396)
- [isomorphisms/flexible-pipes PR #240, “FP #239: registered exact equation extraction → SURFER → independent AI-CI”](https://github.com/isomorphisms/flexible-pipes/pull/240)

---

### 25 · Qualify Shizuku provisioning without writing generated bundles back during verification

**Add to issue** · [isomorphisms/crawlspace issue #9](https://github.com/isomorphisms/crawlspace/issues/9)

The two workflows failed without starting jobs. The recorded review separately questions the owned provisioning scripts and automatic bundle commit. A workflow admission change alone would leave those objections unresolved.

Keep the required upstream Android launcher interpreter. Put maintained provisioning logic on the project’s approved Grease path. Separate read-only reproduction and comparison from any separately authorized publication.

#### Acceptance tests

- [ ] Build the launcher and DEX pair from the reviewed source twice and compare identities. Verify the workflow runs the intended revision and verification cannot push a bundle.
- [ ] On a clean fixture, repeat provisioning and reject a changed or mismatched component. Record actual device pairing, restart and recovery separately.

#### Evidence

- [Project objection](https://github.com/isomorphisms/crawlspace/pull/7#issuecomment-6282454232)
- [Workflow](https://github.com/isomorphisms/crawlspace/blob/e6f2fe1d3326382bfc8cf1c36b4d80d0cdc6b227/.github/workflows/shizuku-rish.yml#L36-L60)
- [shizuku-rish](https://github.com/isomorphisms/crawlspace/actions/runs/36906151634)
- [build](https://github.com/isomorphisms/crawlspace/actions/runs/36906151650)
- [isomorphisms/crawlspace PR #7, “Provision rish from Crawl Space-controlled Shizuku source”](https://github.com/isomorphisms/crawlspace/pull/7)

---

### 26 · Verify the Android assembler fix in each consumer still pinned to the older compiler action

**Add to issue** · [isomorphisms/ai-ci issue #190](https://github.com/isomorphisms/ai-ci/issues/190)

The shader trigger branch still rejects .aeabi_subsection on ARM64. Other consumers also reject .base64. A sibling compiler branch updated the ai-ci pin and packaged its runners. Its successful result applies to that combination only.

Compare the action, ICK revision and assembler in each affected build. Apply the verified compatible pair to the relevant workflow on the existing consumer branch. Keep compiler changes separate from trigger repairs and from the missing Idriç modules.

#### Acceptance tests

- [ ] Use the failing assembly fixtures on ARM64 and x86-64 before and after the pin change. Require actual assembly and linking. Preserve rejection tests for unsupported instructions and the original ABI checks.
- [ ] Run the shader runner, Holomorphic and ARM/Thumb consumers on their actual inputs. Identify the exact remaining incompatibility wherever the proven shader combination does not transfer.
- [ ] Provision the declared rg dependency for the separate DEX pin test and prove that a deliberately divergent pin is still rejected.

#### Evidence

- [Pin change](https://github.com/fuego-ironworks/idris-shader-backend/commit/1654bf58bf4180d80a3de2f955d6b0f72c26cf94)
- [Successful packaging](https://github.com/fuego-ironworks/idris-shader-backend/actions/runs/49670293367/job/153001841484)
- [PowerVR Android runners / compilers / compiler (arm64-v8a)](https://github.com/fuego-ironworks/idris-shader-backend/actions/runs/49714531308/job/153142948399)
- [reddit CLI Android / compilers / compiler (arm64-v8a)](https://github.com/fuego-ironworks/idric-arm-thumb/actions/runs/49713861601/job/153140703169)
- [reddit CLI Android / compilers / compiler (x86_64)](https://github.com/fuego-ironworks/idric-arm-thumb/actions/runs/49713861601/job/153140703314)
- [Pin check](https://github.com/fuego-ironworks/idric-arm-thumb/actions/runs/40037701874/job/120701118624)
- [fuego-ironworks/idris-shader-backend PR #81, “Follow the idris-shader-backend branch in CI and project references”](https://github.com/fuego-ironworks/idris-shader-backend/pull/81)
- [fuego-ironworks/idris-shader-backend PR #80, “Make the GLSL ES compiler entry read in execution order”](https://github.com/fuego-ironworks/idris-shader-backend/pull/80)
- [isomorphismes/holomorphic PR #72, “Follow the holomorphic branch in CI”](https://github.com/isomorphismes/holomorphic/pull/72)
- [fuego-ironworks/idric-arm-thumb PR #122, “Restore push checks without tripping the DEX isolation guard”](https://github.com/fuego-ironworks/idric-arm-thumb/pull/122)
- [fuego-ironworks/idric-arm-thumb PR #121, “Consume canonical DEX 0.2.0 and reject divergent compiler copies”](https://github.com/fuego-ironworks/idric-arm-thumb/pull/121)

---

## Other findings to handle in the existing work

These cases call for a targeted review, an existing test or a branch reconciliation.

### Retain the corrected mathematics

The project branch already derives −1 − (−r)(1/r) = 0. The older contribution writes a plus sign and evaluates it incorrectly. Compare the unique notes while preserving the project branch’s derivation.

- [Proposed example](https://github.com/isomorphismes/eye/blob/2e3f95b90eab375a54a621f61891208e8b0d4472/notes/worked/polar-plane.md#L14-L16)
- [Correct target](https://github.com/isomorphismes/eye/blob/5c079f2c834e812e5277df421ae654d7cf9a5f20/notes/worked/polar-plane.md#L17-L25)
- [isomorphismes/eye PR #1, “EARTH EYE-CORPUS-01: first differential-geometry observation corpus”](https://github.com/isomorphismes/eye/pull/1)

### Keep the current Explorer build instructions

The current guide describes Idriç and C. Salvage the opening formula and demonstration if useful. Do not carry the old Java instructions forward.

- [Current guide](https://github.com/isomorphismes/algebraic-variety-explorer-mobile/blob/7ba0866f17b6efab84181a6d891bf21715680e87/README.md#L9-L14)
- [Proposed guide](https://github.com/isomorphismes/algebraic-variety-explorer-mobile/blob/7274e2f985d57b58f4f33a1ed7ca6a5db542bf74/docs/README.md)
- [isomorphismes/algebraic-variety-explorer-mobile PR #35, “Show the Android Explorer and give readers a formula to try”](https://github.com/isomorphismes/algebraic-variety-explorer-mobile/pull/35)

### Use the combined Tablature reader

The transposition commit is already contained in the combined reader. Exercise it with the active Idriç implementation, measure repeated semitone changes on C67 and check the trigger when the parent targets tablature. Keep the old Java 8 failure separate.

- [Combined reader](https://github.com/dilapidated-shed/tablature/commit/0c74f95880d8d1c82453af4848cc81212b33fb86)
- [C67 report](https://github.com/dilapidated-shed/tablature/issues/9)
- [Existing workflow issue](https://github.com/dilapidated-shed/tablature/issues/6)
- [dilapidated-shed/tablature PR #20, “Reuse recognised chord positions when transposing a song”](https://github.com/dilapidated-shed/tablature/pull/20)
- [dilapidated-shed/tablature PR #22, “Run the checked Idriç workflow on the tablature branch”](https://github.com/dilapidated-shed/tablature/pull/22)
- [dilapidated-shed/tablature PR #21, “Hold the legacy ChordReader trigger for the tablature branch”](https://github.com/dilapidated-shed/tablature/pull/21)

### Compare the Holomorphic reference calculation at the boundary

At radius 100 the fractional part of log₁₀(r) wraps to zero. One representable step below gives an entirely different color. Reuse the experiment’s more accurate norm for the fixture and test the exact boundary and both neighbors. A wider tolerance would mask the jump.

- [Old calculation](https://github.com/isomorphismes/holomorphic/blob/f9de9f2c7f4df925dc3da2b4d0727707602020e6/tests/test_wegert_color_parity.py#L59-L71)
- [Other branch](https://github.com/isomorphismes/holomorphic/blob/e1334642f756c24c215114ae7b972a2a62388ffc/tests/test_wegert_color_parity.py#L63-L64)
- [tests / unit-tests](https://github.com/isomorphismes/holomorphic/actions/runs/49714532402/job/153142952311)
- [isomorphismes/holomorphic PR #72, “Follow the holomorphic branch in CI”](https://github.com/isomorphismes/holomorphic/pull/72)
- [isomorphismes/holomorphic PR #71, “Follow a pixel through Holomorphic with named field and colour functions”](https://github.com/isomorphismes/holomorphic/pull/71)

### Keep release promotion separate

The branch correction changes how a caller verifies a trusted push. Check ancestry before adopting the candidate. Preserve the branch names of historical builds. The Wegert release issue already owns the remaining evidence.

- [Wegert release gate](https://github.com/isomorphismes/wegert/issues/68)
- [isomorphisms/ai-ci PR #404, “Verify release runs against the trusted default branch”](https://github.com/isomorphisms/ai-ci/pull/404)

### Check branch triggers where they actually run

Review the existing trigger repairs against matching and unrelated paths, and preserve manual publication rules. Test btstack selection using only a disposable list. No branch deletion is needed.

- [Inventory run](https://github.com/isomorphisms/ai-ci/actions/runs/49714423048/job/153142580540)
- [isomorphisms/ai-ci PR #405, “Follow project branches for compiler, SMS and Android checks”](https://github.com/isomorphisms/ai-ci/pull/405)
- [isomorphisms/kitchen PR #89, “Restore Kitchen push checks and repair source links”](https://github.com/isomorphisms/kitchen/pull/89)
- [isomorphisms/android-NDK PR #55, “Restore DEX push checks and update the machine-model link”](https://github.com/isomorphisms/android-NDK/pull/55)
- [dilapidated-shed/btstack PR #1, “Protect btstack from the extra-branch cleanup script”](https://github.com/dilapidated-shed/btstack/pull/1)
- [dilapidated-shed/ChatGPTExporter PR #26, “Follow the ChatGPTExporter branch in CI”](https://github.com/dilapidated-shed/ChatGPTExporter/pull/26)

### Keep the historical Android mode failure

The retained evidence showed eight requests for dark mode that ran in light mode. Require direct observation of the actual mode on fresh runs. The old failed evidence should stay visible.

- [Mode audit](https://github.com/isomorphisms/ai-ci/actions/runs/47659710974/job/146114208167)
- [isomorphisms/ai-ci PR #349, “Require actual emulator night-mode admission before replaying eight charcoal apps”](https://github.com/isomorphisms/ai-ci/pull/349)

### Review Blackball evidence as research

Check the search scope and compare the occupational claims with the cited passages. Distinguish a search that returned no qualifying result from proof of absence. The writing change has no recorded PR run. Its content still needs editorial review.

- [bl4ckb4ll/blackball PR #152, “Document algebraic engineering terminology and uptake audit”](https://github.com/bl4ckb4ll/blackball/pull/152)
- [bl4ckb4ll/blackball PR #154, “Blackball: examine NuclearPhynance credentials, desk discretion and student outcomes”](https://github.com/bl4ckb4ll/blackball/pull/154)
- [bl4ckb4ll/blackball PR #258, “Who gets to decide what to do with an afternoon?”](https://github.com/bl4ckb4ll/blackball/pull/258)

### Reconcile RHS work once

The new compiler-interface revision has six successful PR workflows. Reconcile the shared Grease patch and parent relationships once. Keep detector accuracy separate from successful execution and archive replay.

- [Current behavior run](https://github.com/dilapidated-shed/rhs/actions/runs/50311360834)
- [dilapidated-shed/rhs PR #24, “Build Grease from pinned source for RHS workflows”](https://github.com/dilapidated-shed/rhs/pull/24)
- [dilapidated-shed/rhs PR #25, “Keep the frozen detector comparison reproducible after archive expiry”](https://github.com/dilapidated-shed/rhs/pull/25)
- [dilapidated-shed/rhs PR #26, “Ask RHS about compiler observations and preserve conflicting component evidence”](https://github.com/dilapidated-shed/rhs/pull/26)
- [dilapidated-shed/rhs PR #23, “Observe Ithon assignments and search for counterexamples to names”](https://github.com/dilapidated-shed/rhs/pull/23)
- [dilapidated-shed/rhs PR #22, “Require complete observations and verify RHS findings before grading”](https://github.com/dilapidated-shed/rhs/pull/22)

### Use the existing diagnostic study

The index can locate a known transcript. The separate ASE issue asks whether that evidence changes diagnosis on unfamiliar cases. Keep these outcomes distinct.

- [Diagnostic study](https://github.com/the-twin-pines/ASE/issues/10)
- [the-twin-pines/ASE PR #16, “Review 270 ASE video transcripts and index diagnostic cases”](https://github.com/the-twin-pines/ASE/pull/16)

### Keep the profile and automated refresh separate

The profile check succeeded. The automated refresh has a newer head and still reports action required. Follow its existing review instructions before treating it as executed.

- [Current run](https://github.com/isomorphisms/isomorphisms/actions/runs/50540516417)
- [Existing review](https://github.com/isomorphisms/isomorphisms/issues/51)
- [isomorphisms/isomorphisms PR #60, “Refresh tracked software state”](https://github.com/isomorphisms/isomorphisms/pull/60)
- [isomorphisms/isomorphisms PR #59, “Lead with runnable programs and separate compiler notes from the project directory”](https://github.com/isomorphisms/isomorphisms/pull/59)

### Retain the replay and device checks

The Yente transport changes test event identity and recovery. Use them as controls alongside the new generation tests. Separately, verify an actual user-selected Drive destination and readback for the Android exporter before recording device acceptance.

- [isomorphisms/fastchat PR #25, “Persist FastChat event IDs for Yente fixture retries”](https://github.com/isomorphisms/fastchat/pull/25)
- [functorial-games/shallow PR #16, “Recover Yente’s admitted answer by its durable input event”](https://github.com/functorial-games/shallow/pull/16)
- [dilapidated-shed/ChatGPTExporter PR #24, “Save captured chats as conversations.json on Android”](https://github.com/dilapidated-shed/ChatGPTExporter/pull/24)

## Grease failures by request

The review covered 42 failed job logs across 22 open requests. All requested Grease artifact 12192502970. GitHub reported 27 expired downloads (410) and 15 missing downloads (404). Each link identifies the original job. The jobs still appear on the reported revisions. An archive fix can expose additional failures.

Draft 06 covers the 38 transfer and delivery failures. Drafts 07 and 08 cover the other four. The temporary Holomorphic archive in draft 09 is a separate dependency. Draft 10 requires independent qualification of the managed runtime.

**Draft 08** · [dilapidated-shed/idric-cli PR #12, “Add a typed RentCast rental-listing client”](https://github.com/dilapidated-shed/idric-cli/pull/12)\
[HTTP 404 · 141380352956](https://github.com/dilapidated-shed/idric-cli/actions/runs/46272194965/job/141380352956)

**Draft 07** · [isomorphismes/wegert PR #77, “Check the pinned F-Droid buildserver before compiling Wegert”](https://github.com/isomorphismes/wegert/pull/77)\
[HTTP 404 · 153125885673](https://github.com/isomorphismes/wegert/actions/runs/49706818590/job/153125885673)

**Draft 07** · [isomorphismes/wegert PR #78, “Track the current F-Droid submission and check packaging fork visibility”](https://github.com/isomorphismes/wegert/pull/78)\
[HTTP 404 · 153137099416](https://github.com/isomorphismes/wegert/actions/runs/49708278737/job/153137099416)

**Draft 07** · [isomorphismes/wegert PR #79, “Verify Wegert’s annotated release tag and rebuild the exact submission”](https://github.com/isomorphismes/wegert/pull/79)\
[HTTP 404 · 153138236058](https://github.com/isomorphismes/wegert/actions/runs/49707960153/job/153138236058)

**Draft 06** · [isomorphisms/ai-ci PR #345, “Require a new Android boot identity before testing retained Pasteboard history”](https://github.com/isomorphisms/ai-ci/pull/345)\
[HTTP 410 · 127101177546](https://github.com/isomorphisms/ai-ci/actions/runs/41984253695/job/127101177546) · [HTTP 410 · 127101177127](https://github.com/isomorphisms/ai-ci/actions/runs/41984253398/job/127101177127)

**Draft 06** · [isomorphisms/ai-ci PR #328, “Independently verify Amazon shopping receipts and rejecting mutants (#260)”](https://github.com/isomorphisms/ai-ci/pull/328)\
[HTTP 410 · 124085177430](https://github.com/isomorphisms/ai-ci/actions/runs/41062411337/job/124085177430) · [HTTP 410 · 124085176930](https://github.com/isomorphisms/ai-ci/actions/runs/41062411364/job/124085176930)

**Draft 06** · [isomorphisms/ai-ci PR #395, “Verify the repaired Tablature web search on Android 10 and 14”](https://github.com/isomorphisms/ai-ci/pull/395)\
[HTTP 404 · 150265724751](https://github.com/isomorphisms/ai-ci/actions/runs/48864984987/job/150265724751) · [HTTP 404 · 150265725237](https://github.com/isomorphisms/ai-ci/actions/runs/48864984806/job/150265725237)

**Draft 06** · [isomorphisms/ai-ci PR #347, “Authenticate Pasteboard listener readiness across installed owner and shell identity”](https://github.com/isomorphisms/ai-ci/pull/347)\
[HTTP 404 · 145837797546](https://github.com/isomorphisms/ai-ci/actions/runs/47572341804/job/145837797546) · [HTTP 404 · 145837797260](https://github.com/isomorphisms/ai-ci/actions/runs/47572341841/job/145837797260)

**Draft 06** · [isomorphisms/ai-ci PR #335, “Inspect source-bound IB reproduction, unroot and stalled observer records”](https://github.com/isomorphisms/ai-ci/pull/335)\
[HTTP 410 · 125072037070](https://github.com/isomorphisms/ai-ci/actions/runs/41381149061/job/125072037070) · [HTTP 410 · 125072036658](https://github.com/isomorphisms/ai-ci/actions/runs/41381148980/job/125072036658)

**Draft 06** · [isomorphisms/ai-ci PR #334, “Independently qualify ChordReader managed music from signed APK assets on ART”](https://github.com/isomorphisms/ai-ci/pull/334)\
[HTTP 410 · 126322373065](https://github.com/isomorphisms/ai-ci/actions/runs/41753003482/job/126322373065) · [HTTP 410 · 126322373527](https://github.com/isomorphisms/ai-ci/actions/runs/41753003452/job/126322373527)

**Draft 06** · [isomorphisms/ai-ci PR #333, “Qualify checked file opening and independent Fixed Pasteboard acceptance”](https://github.com/isomorphisms/ai-ci/pull/333)\
[HTTP 410 · 125024384178](https://github.com/isomorphisms/ai-ci/actions/runs/41365402632/job/125024384178) · [HTTP 410 · 125024384590](https://github.com/isomorphisms/ai-ci/actions/runs/41365402757/job/125024384590)

**Draft 06** · [isomorphisms/ai-ci PR #331, “Qualify native IB and independently test Google result acquisition”](https://github.com/isomorphisms/ai-ci/pull/331)\
[HTTP 404 · 143507037560](https://github.com/isomorphisms/ai-ci/actions/runs/46894475456/job/143507037560) · [HTTP 404 · 143507040055](https://github.com/isomorphisms/ai-ci/actions/runs/46894475769/job/143507040055)

**Draft 06** · [isomorphisms/ai-ci PR #330, “Independently check IB admission, Prepaint and source reflow on ART”](https://github.com/isomorphisms/ai-ci/pull/330)\
[HTTP 410 · 124822134206](https://github.com/isomorphisms/ai-ci/actions/runs/41297764858/job/124822134206) · [HTTP 410 · 124822134338](https://github.com/isomorphisms/ai-ci/actions/runs/41297764823/job/124822134338)

**Draft 06** · [isomorphisms/catfood PR #160, “Deliver checksum-pinned Go SMS book reader binaries to A1 and C67”](https://github.com/isomorphisms/catfood/pull/160)\
[HTTP 410 · 129317514628](https://github.com/isomorphisms/catfood/actions/runs/42662525488/job/129317514628)

**Draft 06** · [isomorphisms/catfood PR #159, “Begin native macOS ARM64 Cat Food workbench with compiler smoke and M4 Pro profile”](https://github.com/isomorphisms/catfood/pull/159)\
[HTTP 410 · 128211133964](https://github.com/isomorphisms/catfood/actions/runs/42310706739/job/128211133964)

**Draft 06** · [isomorphisms/flexible-pipes PR #265, “Restore the exact Holomorphic Grease engine from an available archive”](https://github.com/isomorphisms/flexible-pipes/pull/265)\
[HTTP 404 · 152983231920](https://github.com/isomorphisms/flexible-pipes/actions/runs/49667731653/job/152983231920) · [HTTP 404 · 152983231282](https://github.com/isomorphisms/flexible-pipes/actions/runs/49667731651/job/152983231282) · [HTTP 404 · 152983231033](https://github.com/isomorphisms/flexible-pipes/actions/runs/49667731644/job/152983231033)

**Draft 06** · [isomorphisms/flexible-pipes PR #262, “Require a separate TAB_P10 plan in FastChat's paired producer”](https://github.com/isomorphisms/flexible-pipes/pull/262)\
[HTTP 410 · 124620950465](https://github.com/isomorphisms/flexible-pipes/actions/runs/41229627862/job/124620950465) · [HTTP 410 · 124620951030](https://github.com/isomorphisms/flexible-pipes/actions/runs/41229628052/job/124620951030) · [HTTP 410 · 124620950721](https://github.com/isomorphisms/flexible-pipes/actions/runs/41229627928/job/124620950721)

**Draft 06** · [isomorphisms/flexible-pipes PR #261, “Register source-pinned Amazon product lookup and product-fit gate (#260)”](https://github.com/isomorphisms/flexible-pipes/pull/261)\
[HTTP 410 · 127474576019](https://github.com/isomorphisms/flexible-pipes/actions/runs/42092685363/job/127474576019) · [HTTP 410 · 127474579731](https://github.com/isomorphisms/flexible-pipes/actions/runs/42092686710/job/127474579731) · [HTTP 410 · 127474576544](https://github.com/isomorphisms/flexible-pipes/actions/runs/42092684245/job/127474576544)

**Draft 06** · [isomorphisms/flexible-pipes PR #130, “Execute and retain the IB Linux first-wave qualification”](https://github.com/isomorphisms/flexible-pipes/pull/130)\
[HTTP 410 · 132931584355](https://github.com/isomorphisms/flexible-pipes/actions/runs/43753227603/job/132931584355) · [HTTP 410 · 132931584378](https://github.com/isomorphisms/flexible-pipes/actions/runs/43753227589/job/132931584378) · [HTTP 410 · 132931584232](https://github.com/isomorphisms/flexible-pipes/actions/runs/43753227581/job/132931584232)

**Draft 06** · [isomorphisms/kitchen PR #80, “Verify Cat Food and Termux AZ command locations without forced PREFIX (#79)”](https://github.com/isomorphisms/kitchen/pull/80)\
[HTTP 410 · 124080457895](https://github.com/isomorphisms/kitchen/actions/runs/41061015892/job/124080457895) · [HTTP 410 · 124080459492](https://github.com/isomorphisms/kitchen/actions/runs/41061016223/job/124080459492)

**Draft 06** · [isomorphisms/kitchen PR #84, “Enforce stage results for the pinned IB source handoff”](https://github.com/isomorphisms/kitchen/pull/84)\
[HTTP 404 · 141395424996](https://github.com/isomorphisms/kitchen/actions/runs/46278598245/job/141395424996) · [HTTP 404 · 141395425123](https://github.com/isomorphisms/kitchen/actions/runs/46278598284/job/141395425123)

**Draft 06** · [isomorphisms/kitchen PR #53, “Qualify IB Linux source and native execution through Grease and Ike”](https://github.com/isomorphisms/kitchen/pull/53)\
[HTTP 410 · 132920875436](https://github.com/isomorphisms/kitchen/actions/runs/43749755309/job/132920875436) · [HTTP 410 · 132920875283](https://github.com/isomorphisms/kitchen/actions/runs/43749755245/job/132920875283)
