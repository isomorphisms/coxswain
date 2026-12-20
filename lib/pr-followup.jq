# Read-only advice. GitHub run labels can reveal trouble, but only ai-ci
# can establish what was actually checked out and which checks are required.
def nonempty: type == "string" and length > 0;
def revision: type == "string" and test("^[0-9a-f]{40}$");
def identifier: type == "string" and test("^[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+$");
def decision($reason; $next; $why):
    {action:"CONTINUE", reason_code:$reason, next_action:$next, detail:$why};

def review_context:
    .pr as $p |
    [{body:$p.body, html_url:$p.html_url}, .comments[], .reviews[], .inline[],
     ($p.title | select(test("^\\s*(\\[WIP\\]|WIP\\b|DO NOT MERGE)";"i")) |
        {body:"Coxswain-Hold: title \(.)",html_url:$p.html_url}),
     ($p.labels[]? | select(.name | test("^(wip|on[ -]hold|hold|blocked|do[ -]not[ -]merge)$";"i")) |
        {body:"Coxswain-Hold: label \(.name)",html_url:$p.html_url})]
    | map(select(.body | nonempty))
    | map({url:.html_url, text:.body})
    | map(. as $source | .text | gsub("\\. "; ".\n") | split("\n")[] | select(test(
        "do not (merge|promote|mark .*ready)|keep (this |as |in |a )*draft|remains? (a |in )*draft|hold[- ]draft|^coxswain-hold:|^\\s*[-*] \\[ \\]"; "i"
      )) | {url:$source.url, reason:.[0:320]});

def objections:
    .reviews | map(select(.state == "CHANGES_REQUESTED" or .state == "APPROVED"))
    | group_by(.user.login) | map(last | select(.state == "CHANGES_REQUESTED") | .html_url);

def observations:
    [.checks.check_runs[] | {name, url:(.html_url // .details_url),
        state:(if .status == "completed" then .conclusion else .status end)}]
    + [.status.statuses[] | {name:.context, url:.target_url, state}];

def assess:
    .pr as $p | . as $input |
    (observations) as $runs |
    (review_context) as $holds |
    (objections) as $objections |
    ($runs | map(select(.state != "success" and .state != "queued" and .state != "in_progress" and .state != "pending"))) as $bad |
    ($runs | map(select(.state == "queued" or .state == "in_progress" or .state == "pending"))) as $waiting |
    {
        repository:$p.base.repo.full_name, pr:$p.number, title:$p.title, url:$p.html_url,
        draft:$p.draft, source:$p.head.repo.full_name, branch:$p.head.ref, head:$p.head.sha,
        merge_state:$p.mergeable_state,
        base_ref:$p.base.ref, base_sha:$p.base.sha, live_base:.base.commit.sha,
        default_branch:$p.base.repo.default_branch,
        fork:(if $p.head.repo == null then null else $p.head.repo.full_name != $p.base.repo.full_name end),
        stacked:($p.base.ref != $p.base.repo.default_branch),
        hold_claims:$holds, objections:$objections, checks:$runs
    } |
    . + (
      if $p.state != "open" then
        decision("STATE_CHANGED"; "refresh-pr"; "The PR is no longer open.")
      elif (.source | identifier | not) or (.branch | nonempty | not) then
        decision("SOURCE_MISSING"; "locate-source"; "Recover the source repository and exact branch before advancing.")
      elif .base_sha != .live_base or .base_ref != $input.base.name then
        decision("BASE_MOVED"; "refresh-base"; "Recollect the actual target and retest base-sensitive claims.")
      elif ($input.checks.total_count != ($input.checks.check_runs | length) or
            $input.status.total_count != ($input.status.statuses | length) or
            $input.status.sha != .head or any($input.checks.check_runs[]; .head_sha != $p.head.sha) or
            $p.comments != ($input.comments | length) or $p.review_comments != ($input.inline | length)) then
        decision("INCOMPLETE_OBSERVATIONS"; "recollect"; "Resolve missing, stale or truncated check and discussion data.")
      elif ($holds | length) > 0 then
        decision("HOLD_CLAIM"; "verify-hold"; $holds[0].reason)
      elif ($objections | length) > 0 then
        decision("CHANGES_REQUESTED"; "address-review"; $objections[0])
      elif $p.mergeable == false then
        decision("CONFLICT"; "inspect-conflicts"; "Inspect the conflict with \(.base_ref) and preserve both changes.")
      elif ($bad | length) > 0 then
        decision("CHECK_NOT_PASSED"; "inspect-check"; "\($bad[0].name) reported \($bad[0].state // "unknown").")
      elif $p.mergeable != true then
        decision("MERGEABILITY_UNKNOWN"; "refresh-mergeability"; "Refresh the merge calculation for this head and base.")
      elif .stacked then
        decision("NON_DEFAULT_TARGET"; "review-stack"; "Check the dependency on \(.base_ref) before considering \(.default_branch).")
      elif ($waiting | length) > 0 then
        decision("CI_PENDING"; "wait-check"; "\($waiting[0].name) is \($waiting[0].state).") + {action:"WAIT"}
      elif ($runs | length) == 0 then
        decision("NO_CHECKS"; "verify-required-checks"; "Find out which checks should run on this revision and trigger missing work.")
      elif .draft then
        decision("DRAFT_REVIEW"; "mark-ready-or-record-blocker";
          "Reconcile the description and discussion with current evidence. Seek review if qualified, or name the outstanding condition and how to clear it.")
      elif .fork then
        decision("FORK_REVIEW"; "verify-upstream-merge";
          "Check the upstream diff, reviews, required evidence and destination authority for \(.repository) at \(.base_ref).")
      else
        decision("OPEN_PR"; "verify-merge-state"; "Use the current ai-ci retirement result.")
      end
    );

def followup($repo; $number):
    if (.pr.base.repo.full_name != $repo or .pr.number != $number or
        (.pr.base.repo.full_name | identifier | not) or
        (.pr.base.repo.default_branch | nonempty | not) or
        (.pr.head.sha | revision | not) or (.pr.base.sha | revision | not) or
        (.base.commit.sha | revision | not) or (.pr.base.ref | nonempty | not) or
        (.pr.draft | type) != "boolean" or
        any(.comments,.reviews,.inline,.checks.check_runs,.status.statuses; type!="array"))
    then error("invalid PR identity or incomplete GitHub response")
    else assess end;

def fields:
    split("\n") | map(select(length > 0) | split("\t")) |
    if any(.[]; length != 2) or (length != (unique_by(.[0]) | length))
    then error("invalid observation") else map({key:.[0], value:.[1]}) | from_entries end;

# The live inspection may veto a positive policy decision. It never upgrades
# an absent, failed, stale or synthetic check to a pass.
def with_policy($state; $observation; $status):
    ($state | fields) as $s | ($observation | fields) as $p |
    if $s.head != .head or $p.schema != "aici-pr-observation-v1" or
       $p.head_sha != .head or $p.base_ref != .base_ref or $p.live_base_sha != .live_base or
       $p.reported_base_sha != .base_sha or $p.repository != .repository or $p.pr != (.pr|tostring) or
       $p.draft != (if .draft then "yes" else "no" end) or (($status==0) != ($s.reason_code=="READY"))
    then error("PR or base changed during policy collection")
    else .policy = $s |
      if (.reason_code != "DRAFT_REVIEW" and .reason_code != "FORK_REVIEW" and .reason_code != "OPEN_PR")
      then .
      elif $s.next_action == "mark-ready" and
        ($s.reason_code != "DRAFT" or $s.action != "CONTINUE" or .draft != true or
         $s.object_ref != "\(.repository)#\(.pr)" or $p.mergeable != "yes" or
         $p.promotion_state != "PASS" or $p.promotion_action != "mark-ready" or
         $s.detail != "condition=\($p.promotion_condition)")
      then error("unqualified promotion")
      elif $s.reason_code == "READY" and (.draft or $p.mergeable != "yes" or $s.object_ref != "\(.repository)#\(.pr)")
      then error("inconsistent retirement target")
      else . + ($s | {action,reason_code,next_action,detail:("\(.object_ref) \(.detail)")}) end
    end;

def verify_reviews($reply; $node):
    $reply.data.node as $r |
    if $reply.errors != null or $r.id != $node or $r.headRefOid != .head or
      $r.baseRefOid != .base_sha or $r.baseRefName != .base_ref or
      ($r | has("reviewDecision") | not) or ($r.reviewThreads.nodes | type != "array")
    then error("review state incomplete or stale")
    elif .next_action != "merge" and .next_action != "mark-ready" then .
    elif $r.reviewThreads.pageInfo.hasNextPage != false then
      . + decision("REVIEWS_INCOMPLETE"; "inspect-review-threads"; "Review thread pagination is incomplete.")
    elif $r.reviewDecision == "CHANGES_REQUESTED" or any($r.reviewThreads.nodes[]; .isResolved != true) then
      . + decision("REVIEW_OPEN"; "address-review"; "Resolve the outstanding review before advancing.")
    elif ($r.reviewDecision != null and $r.reviewDecision != "APPROVED" and $r.reviewDecision != "REVIEW_REQUIRED") then
      error("unknown review decision")
    elif .draft then .
    elif $r.reviewDecision == "REVIEW_REQUIRED" or .merge_state != "clean" then
      . + decision("UPSTREAM_POLICY"; "inspect-merge-requirements"; "Check outstanding upstream approval and branch rules.")
    elif (["ADMIN","MAINTAIN","WRITE"] | index($r.repository.viewerPermission)) == null then
      . + decision("UPSTREAM_PERMISSION"; "coordinate-upstream"; "The current identity has no verified write access to the destination.")
    else . end;
