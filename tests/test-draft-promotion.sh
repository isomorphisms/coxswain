#!/bin/sh
# Offline only. The same executable plays the collector (directory argument)
# and the write adapter (request file). Use the real ai-ci classifier.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
fixture=$root/tests/fixtures/tablature-drafts.tsv
repo=dilapidated-shed/tablature
other=9999999999999999999999999999999999999999
tab=$(printf '\t')

field() {
    awk -F '\t' -v k="$2" '$1==k {print $2; n++} END {exit n!=1}' "$1"
}

assert_field() {
    if [ "$(field "$1" "$2")" != "$3" ]; then
        printf 'FAIL %s expected %s=%s in %s\n' "$mode" "$2" "$3" "$1" >&2
        cat "$1" >&2
        if [ -f "$receipt" ]; then cat "$receipt" >&2; fi
        exit 1
    fi
}

collect() {
    output=$1
    mkdir -p "$output/managed"
    printf 'repository\tpr\tresult\n' > "$output/managed/results.tsv"
    printf 'repository\tpr\ttitle\treason\n' > "$output/unmanaged.tsv"
    tail -n +2 "$fixture" |
    while IFS="$tab" read -r pr title head ref base reported parent run conclusion promotion action condition evidence actor stage; do
        case "$mode" in
            mixed) ;;
            two-grants) case "$pr" in 12|18) ;; *) continue ;; esac ;;
            experiment) [ "$pr" = 17 ] || continue ;;
            legacy) [ "$pr" = 21 ] || continue ;;
            *) [ "$pr" = 18 ] || continue ;;
        esac
        draft=yes grant=valid grant_pr=$pr grant_ref=review-only-$pr scope=same merge=missing
        checkout=$head binding=head grant_head=$head
        case "$mode" in
            preflight-revoked)
                if [ -f "$sandbox/collected" ]; then grant=revoked; fi
                touch "$sandbox/collected" ;;
            two-grants)
                if [ "$pr" = 12 ]; then promotion=PASS; action=mark-ready; grant_pr=18; fi ;;
            hold) promotion=HOLD ;;
            fail) promotion=FAIL ;;
            unverified) promotion=NOT_VERIFIED ;;
            revoked) grant=revoked ;;
            wrong-pr) grant_pr=17 ;;
            wrong-head) grant_head=$other ;;
            merge-only) merge=valid; grant=missing ;;
            scope) scope=changed ;;
            stale) checkout=$other ;;
            synthetic) binding=synthetic-merge ;;
            stale-base) reported=$other ;;
        esac
        if [ -s "$sandbox/calls" ] && [ "$pr" = 18 ]; then
            case "$mode" in
                collection-error) return 1 ;;
                disappear) continue ;;
                move-head) head=$other; checkout=$other ;;
                move-base) base=$other; reported=$other ;;
                retarget) ref=another-target ;;
                revoke-retry) grant=revoked ;;
                new-grant) grant_ref=replaced ;;
                hold-retry) promotion=HOLD; action=hold-draft ;;
            esac
        fi
        if [ -f "$sandbox/ready-$pr" ]; then
            draft=no
            case "$mode" in
                post-failure) conclusion=failure ;;
                post-stale) checkout=$other ;;
                reused-grant|independent-merge) merge=valid ;;
            esac
        fi
        snap=$output/managed/dilapidated-shed-tablature-$pr
        mkdir -p "$snap"
        printf '%s\t%s\n' schema aici-pr-observation-v1 repository "$repo" pr "$pr" title "$title" \
            head_sha "$head" base_ref "$ref" live_base_sha "$base" reported_base_sha "$reported" \
            draft "$draft" mergeable yes conflict_paths - changed_path_overlap no auto_reconcile no \
            promotion_state "$promotion" promotion_condition "$condition" promotion_action "$action" \
            promotion_evidence_class "$evidence" > "$snap/pr.tsv"
        printf '%s\t%s\n' schema aici-merge-authorization-observation-v1 state "$merge" head_sha "$head" \
            authority_kind task-context scope_state "$scope" receipt_ref "merge-$pr" action refresh-authorization \
            promotion_action mark-ready promotion_state "$grant" promotion_repository "$repo" promotion_pr "$grant_pr" \
            promotion_head_sha "$grant_head" promotion_base_ref "$ref" promotion_base_sha "$base" promotion_condition "$condition" \
            promotion_receipt_ref "$grant_ref" > "$snap/authorization.tsv"
        if [ "$mode:$draft" = reused-grant:no ]; then
            sed -i "s/^receipt_ref.*/receipt_ref$tab$grant_ref/; /^promotion_/d" "$snap/authorization.tsv"
        fi
        # Checkout proof and grant are simulated, not inferred from a run URL.
        status=completed cause=-
        case "$conclusion" in
            failure) cause=pr ;;
            missing) status=missing; conclusion=-; checkout=-; binding=unknown ;;
        esac
        printf 'name\trequired\trun_ref\tobserved_head\tcheckout_sha\ttested_base_sha\tbase_independent\tbinding\tstatus\tconclusion\ttrigger_coverage\tfailure_class\tbaseline_ref\taction\n' > "$snap/checks.tsv"
        printf 'build\tyes\t%s\t%s\t%s\t%s\tno\t%s\t%s\t%s\tyes\t%s\t-\trepair-check\n' \
            "$run" "$head" "$checkout" "$reported" "$binding" "$status" "$conclusion" "$cause" >> "$snap/checks.tsv"
        printf 'dependency\trequired\tstate\texpected\tobserved\tobject_ref\taction\n' > "$snap/dependencies.tsv"
        printf 'follower\tblocking\ttrigger\tcurrent_trigger\tacceptance_kind\tstate\tsuccessor\tobject_ref\taction\n' > "$snap/followers.tsv"
        printf 'claim\trequired\tresult\thead_sha\trequired_head_sha\tevidence_class\trequired_evidence_class\texecution\trequired_execution\thardware\trequired_hardware\tnetwork\trequired_network\tprovenance\trequired_provenance\texecution_result\trequired_execution_result\tsource_sha\trequired_source_sha\tartifact_sha256\trequired_artifact_sha256\treceipt_ref\taction\treuse_rule\trelevant_digest\trequired_relevant_digest\n' > "$snap/evidence.tsv"
        if [ "$pr" = 18 ]; then
            for gate in c67-latency live-search; do
                printf '%s\tno\tNOT_VERIFIED\t-\t%s\t-\tphysical-phone\t-\tphysical\t-\tC67\t-\tlive\t-\tinstalled\t-\tpass\t-\t%s\t-\t-\t-\tverify-before-release\texact-head\t-\t-\n' \
                    "$gate" "$head" "$head" >> "$snap/evidence.tsv"
            done
        fi
        status=0
        "$AICI_ROOT/merge/state.sh" "$snap" > "$snap/result.tsv" || status=$?
        case "$status" in 0) result=READY ;; 1) result=BLOCKED ;; *) exit 65 ;; esac
        case "$mode:$draft" in
            copied-result:yes|copied-post:no) sed -i "2s/$checkout/$other/g" "$snap/checks.tsv" ;;
            copied-grant:yes) sed -i "s/^head_sha.*/head_sha$tab$other/" "$snap/authorization.tsv" ;;
        esac
        printf '%s\t%s\t%s\n' "$repo" "$pr" "$result" >> "$output/managed/results.tsv"
    done
    count=$(awk 'END {print NR-1}' "$output/managed/results.tsv")
    printf '%s\t%s\n' schema aici-account-collection-v2 status COMPLETE \
        scope owner-authored-visible-repositories owner fixture expected_prs "$count" discovered_prs "$count" \
        managed_sha256 "$(sha256sum "$output/managed/results.tsv" | cut -d ' ' -f1)" \
        unmanaged_sha256 "$(sha256sum "$output/unmanaged.tsv" | cut -d ' ' -f1)" > "$output/collection.tsv"
}

execute_fixture() {
    request=$1
    operation=$(field "$request" action)
    printf '%s\t%s\n' "$operation" "$(field "$request" pr)" >> "$sandbox/calls"
    assert_field "$request" repository "$repo"
    assert_field "$request" pr 18
    assert_field "$request" action mark-ready
    assert_field "$request" authority_kind explicit-mark-ready
    assert_field "$request" authority_receipt_ref review-only-18
    assert_field "$request" expected_head "$head18"
    assert_field "$request" expected_base "$base18"
    assert_field "$request" promotion_condition combined-reader-build-passed-for-review-only
    ref=$(field "$request" base_ref)
    status=SUCCEEDED outcome=MARKED_READY retry=no error=- observed=$head18
    case "$mode" in
        retry|revoke-retry|hold-retry|new-grant|exhaust|hard-fail|move-head)
            if [ "$mode" != retry ] || [ "$(wc -l < "$sandbox/calls")" = 1 ]; then
                status=FAILED outcome=NOT_APPLIED retry=yes error=WRITE_REJECTED
                if [ "$mode" = hard-fail ]; then retry=no; fi
            fi ;;
        lost) exit 75 ;;
        wrong-outcome) outcome=MERGED ;;
        bad-exit) ;;
        wrong-response) observed=$other ;;
        killed) touch "$sandbox/ready-18"; kill -KILL "$PPID"; exit 1 ;;
        lost-after) touch "$sandbox/ready-18"; exit 75 ;;
        stale-read|disappear|collection-error) ;;
        *) touch "$sandbox/ready-18" ;;
    esac
    if [ "$mode:$status" = retry:SUCCEEDED ]; then touch "$sandbox/ready-18"; fi
    printf '%s\t%s\n' schema cockswain-retirement-action-result-v1 status "$status" repository "$repo" \
        pr 18 expected_head "$head18" observed_head "$observed" action "$operation" expected_base "$base18" \
        observed_base "$base18" base_ref "$ref" pre_action_state DRAFT result "$outcome" \
        retryable "$retry" error_class "$error" error_message "$error"
    if [ "$status" = FAILED ] || [ "$mode" = bad-exit ]; then exit 75; fi
}

# The reference executor sees only this recording double on PATH.
if [ "${0##*/}" = gh ]; then
    case "$*" in
        "api --hostname github.com graphql "*)
            observed=$head18 resolved=true
            case "$mode" in
                live-moved) observed=$other ;;
                objection) resolved=false ;;
            esac
            jq -n --arg repo "$repo" --arg head "$observed" --arg base "$base18" --argjson resolved "$resolved" '
                {data:{repository:{nameWithOwner:$repo,pullRequest:{
                    number:18,state:"OPEN",isDraft:true,headRefOid:$head,baseRefOid:$base,
                    baseRefName:"feature/key-context-display-20261107",mergeable:"MERGEABLE",
                    reviewDecision:"REVIEW_REQUIRED",reviewThreads:{
                        pageInfo:{hasNextPage:false},nodes:[{isResolved:$resolved}]}}}}}' ;;
        "pr ready 18 --repo github.com/$repo")
            echo "$*" >> "$sandbox/calls"
            if [ "$mode" = transport-error ]; then exit 75; fi
            touch "$sandbox/ready-18" ;;
        *) exit 65 ;;
    esac
    exit 0
fi
if [ "$#" = 1 ]; then
    : "${sandbox:?}" "${mode:?}"
    case "$1" in
        /search/issues\?*)
            jq -n --arg repo "$repo" '{total_count:1,incomplete_results:false,
                items:[{number:18,title:"Combined reader",pull_request:{},repository_url:("https://api.github.com/repos/"+$repo)}]}' ;;
        "/repos/$repo/pulls/18")
            draft=true
            if [ -f "$sandbox/ready-18" ]; then draft=false; fi
            jq -n --arg h "$head18" --arg b "$base18" --argjson d "$draft" '
                {title:"Combined reader",draft:$d,mergeable:true,head:{sha:$h},
                 base:{ref:"feature/key-context-display-20261107",sha:$b}}' ;;
        "/repos/$repo/branches/feature/key-context-display-20261107")
            jq -n --arg b "$base18" '{commit:{sha:$b}}' ;;
        "/repos/$repo/commits/$head18/check-runs?per_page=100")
            jq -n --arg h "$head18" '{check_runs:[{name:"build",id:48852186784,head_sha:$h,status:"completed",conclusion:"success"}]}' ;;
        "/repos/$repo/commits/$base18/check-runs?per_page=100") echo '{"check_runs":[]}' ;;
        /repos/*) exit 65 ;;
        *)
            if [ -f "$1" ]; then
                execute_fixture "$1"
            elif [ "$mode" = adapter ]; then
                AICI_GITHUB_GET="$0" AICI_REPOSITORY_ROOT="$root" \
                    "$AICI_ROOT/merge/collect-account.sh" fixture "$sandbox/registry.tsv" "$1"
            else
                collect "$1"
            fi ;;
    esac
    exit 0
fi
[ "$#" = 0 ] || exit 64
: "${AICI_ROOT:?set AICI_ROOT to the ai-ci checkout pinned by harness.yml}"
test -x "$AICI_ROOT/merge/state.sh"
work=$(mktemp -d)
export TMPDIR=$work
trap 'rm -rf "$work"' EXIT HUP INT TERM
controller=$root/bin/cockswain-retirement-loop
export COCKSWAIN_RETIREMENT_COLLECT_CMD=$root/tests/test-draft-promotion.sh
export COCKSWAIN_RETIREMENT_ACTION_CMD=$root/tests/test-draft-promotion.sh
export COCKSWAIN_RETIREMENT_RETRY_LIMIT=1
unset COCKSWAIN_RETIREMENT_SELECTOR COCKSWAIN_RETIREMENT_ACTION_LIMIT COCKSWAIN_RETIREMENT_PROMOTION_CMD
export mode sandbox head18 base18
head18=$(awk -F '\t' '$1==18 {print $3}' "$fixture")
base18=$(awk -F '\t' '$1==18 {print $5}' "$fixture")

setup() {
    mode=$1 sandbox=$work/$1
    mkdir "$sandbox"
    : > "$sandbox/calls"
    run=$sandbox/run out=$sandbox/out receipt=$sandbox/run/actions/1.tsv
}

check() {
    "$controller" --apply "$run" > "$out"
    assert_field "$out" reason_code "$1"
    if [ "$(wc -l < "$sandbox/calls")" -ne "$2" ]; then
        echo "FAIL $mode unexpected dispatch count" >&2
        cat "$sandbox/calls" >&2
        exit 1
    fi
    printf 'PASS\t%s\t%s\n' "$mode" "$1"
}

setup no-executor
COCKSWAIN_RETIREMENT_PROMOTION_CMD="$sandbox/missing" "$controller" --apply "$run" > "$out"
assert_field "$out" reason_code RETIREMENT_EXECUTOR_MISSING
assert_field "$out" required_action mark-ready
test ! -s "$sandbox/calls"

(
    mkdir "$work/offline"
    ln -s "$root/tests/test-draft-promotion.sh" "$work/offline/gh"
    export PATH="$work/offline:$PATH" GH_TOKEN=offline-fixture
    unset GITHUB_TOKEN
    test "$(command -v gh)" = "$work/offline/gh"
    export COCKSWAIN_RETIREMENT_PROMOTION_CMD=$root/bin/cockswain-mark-ready
    # Real account -> set -> GitHub collector -> state.sh path, with a
    # local API and the harness workflow as a synthetic checkout witness.
    setup adapter
    collect "$sandbox/seed"
    policy=$sandbox/seed/managed/dilapidated-shed-tablature-18
    printf 'repository\tpolicy\n%s\t%s\n' "$repo" "$policy" > "$sandbox/registry.tsv"
    {
        printf 'schema\taici-merge-collection-policy-v2\n'
        grep -E '^(repository|auto_reconcile|promotion_[a-z_]+)[[:space:]]' "$policy/pr.tsv"
    } > "$policy/settings.tsv"
    printf 'name\tworkflow\trequired\tbase_independent\tbinding\ttrigger_coverage\taction\nbuild\t.github/workflows/harness.yml\tyes\tno\thead\tyes\trepair-check\n' > "$policy/checks.tsv"
    check HUMAN_AUTHORIZATION_REQUIRED 1
    assert_field "$receipt" write_status ACKNOWLEDGED
    assert_field "$receipt" confirmation_status CONFIRMED
    assert_field "$receipt" executor "$COCKSWAIN_RETIREMENT_PROMOTION_CMD"
    setup live-moved; check RETIREMENT_ACTION_STALE 0
    assert_field "$receipt" observed_head "$other"
    setup objection; check RETIREMENT_ACTION_STALE 0
    setup preflight-revoked; check RETIREMENT_ACTION_STALE 0
    setup transport-error; check RETIREMENT_ACTION_UNCONFIRMED 1
    assert_field "$receipt" error_class GITHUB_WRITE_UNCONFIRMED
    check RETIREMENT_ACTION_UNCONFIRMED 1
)

# The public observations describe one chain to the default branch,
# not nine independent green changes. The #8 reported base predates #7.
awk -F '\t' '
    NR>1 {head[$1]=$3; live[$1]=$5; parent[$1]=$7; runs[$9]++; if ($5!=$6) stale=$1}
    END {
        if (NR!=10 || runs["success"]!=6 || runs["failure"]!=2 || runs["missing"]!=1 ||
            stale!=8 || parent[18]!=12 || parent[12]!=10 || parent[10]!=7 || parent[7]!="-") exit 1
        for (p in parent) if (parent[p]!="-" && live[p]!=head[parent[p]]) exit 1
    }
' "$fixture"
setup mixed
"$controller" "$run" > "$out"
assert_field "$out" reason_code RETIREMENT_ACTION_PLANNED
assert_field "$out" next_action mark-ready
assert_field "$out" pr 18
test ! -s "$sandbox/calls"
check CI_FAILED 1
assert_field "$out" pr 7
assert_field "$out" collections_observed 2
assert_field "$out" promotions_confirmed 1
assert_field "$out" queue_count 9
assert_field "$receipt" write_status ACKNOWLEDGED
assert_field "$receipt" confirmation_status CONFIRMED
assert_field "$receipt" post_action_reason HUMAN_AUTHORIZATION_REQUIRED
assert_field "$receipt" expected_head "$head18"
assert_field "$receipt" expected_base "$base18"
assert_field "$receipt" confirmation_collection "$run/collection-receipts/3.tsv"
# The inventory digest is unchanged for BLOCKED -> BLOCKED.
test "$(field "$run/collection-receipts/2.tsv" collection_digest)" = "$(field "$run/collection-receipts/3.tsv" collection_digest)"
check CI_FAILED 1
assert_field "$out" promotions_confirmed 0
for pr in 7 8 10 11 12 14 17 21; do
    assert_field "$run/collections/4/managed/dilapidated-shed-tablature-$pr/pr.tsv" draft yes
done
assert_field "$run/collections/4/managed/dilapidated-shed-tablature-18/pr.tsv" draft no
assert_field "$sandbox/calls" mark-ready 18

setup two-grants; check RETIREMENT_AUTHORIZATION_INVALID 1
assert_field "$sandbox/calls" mark-ready 18
setup experiment; check DRAFT 0
assert_field "$out" state WAIT
assert_field "$out" next_action hold-draft
assert_field "$out" detail 'object=retain-harmony-experiment-until-scope-approved;state=HOLD'
setup legacy; check DRAFT 0
assert_field "$out" state WAIT
assert_field "$out" next_action hold-draft
grep -q CI_FAILED "$run/collections/1/managed/dilapidated-shed-tablature-21/result.tsv"
for variant in hold fail; do
    setup "$variant"; check DRAFT 0
    test "$(field "$out" next_action)" != mark-ready
done
setup unverified; check NOT_VERIFIED 0
for variant in revoked wrong-pr wrong-head merge-only scope copied-grant; do
    setup "$variant"; check RETIREMENT_AUTHORIZATION_INVALID 0
    assert_field "$receipt" write_status REFUSED
done
for variant in stale synthetic; do setup "$variant"; check CI_STALE 0; done
setup stale-base; check CI_STALE 0
setup copied-result; check RETIREMENT_PROMOTION_OBSERVATION_INVALID 0

setup retry; check HUMAN_AUTHORIZATION_REQUIRED 2
assert_field "$receipt" write_status FAILED
assert_field "$receipt" error_class WRITE_REJECTED
assert_field "$run/actions/2.tsv" confirmation_status CONFIRMED
assert_field "$out" collections_observed 3
setup hard-fail; check RETIREMENT_ACTION_FAILED 1; check RETIREMENT_ACTION_FAILED 1
setup exhaust; check RETIREMENT_ACTION_RETRY_EXHAUSTED 2; check RETIREMENT_ACTION_RETRY_EXHAUSTED 2
for variant in move-head move-base retarget; do
    setup "$variant"; check RETIREMENT_ACTION_STALE 1
    assert_field "$out" promotions_confirmed 0
done
for variant in revoke-retry new-grant hold-retry; do
    setup "$variant"; check RETIREMENT_FAILED_ACTION_STATE_CHANGED 1
done
for variant in disappear copied-post; do
    setup "$variant"; check RETIREMENT_PROMOTION_REQUIRES_RECONCILIATION 1
    assert_field "$out" promotions_confirmed 0
done
for variant in stale-read lost wrong-response wrong-outcome bad-exit; do
    setup "$variant"; check RETIREMENT_ACTION_UNCONFIRMED 1; check RETIREMENT_ACTION_UNCONFIRMED 1
    assert_field "$out" promotions_confirmed 0
    touch "$sandbox/ready-18"
    check HUMAN_AUTHORIZATION_REQUIRED 1
    assert_field "$out" promotions_confirmed 1
done
setup reused-grant; check RETIREMENT_AUTHORIZATION_INVALID 1
setup lost-after; check HUMAN_AUTHORIZATION_REQUIRED 1
assert_field "$receipt" write_status UNCERTAIN
assert_field "$receipt" confirmation_status CONFIRMED
setup collection-error; check RETIREMENT_COLLECTION_FAILED 1
touch "$sandbox/ready-18"
mode=restored; check HUMAN_AUTHORIZATION_REQUIRED 1
assert_field "$receipt" confirmation_status CONFIRMED
setup killed
if "$controller" --apply "$run" > "$out"; then exit 1; else test "$?" -eq 137; fi
assert_field "$receipt" write_status PENDING
check HUMAN_AUTHORIZATION_REQUIRED 1
assert_field "$receipt" confirmation_status CONFIRMED
check HUMAN_AUTHORIZATION_REQUIRED 1
rm "$sandbox/ready-18"
check RETIREMENT_ACTION_UNCONFIRMED 1
export COCKSWAIN_RETIREMENT_ACTION_LIMIT=1
setup independent-merge; check RETIREMENT_ACTION_LIMIT_REACHED 1
assert_field "$receipt" post_action_reason READY
setup post-failure; check CI_FAILED 1
assert_field "$out" collections_observed 2
assert_field "$receipt" post_action_reason CI_FAILED
setup post-stale; check CI_STALE 1
assert_field "$receipt" post_action_reason CI_STALE
