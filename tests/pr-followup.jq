include "pr-followup";

def read: followup("team/example"; 7);
def expect(code):
    read as $row |
    if $row.reason_code == code and $row.next_action != "merge" and $row.next_action != "mark-ready"
    then true else error("expected \(code), got \($row)") end;

("a"*40) as $head | ("b"*40) as $base |
{pr:{number:7,node_id:"node",draft:true,state:"open",title:"Trial",mergeable:true,mergeable_state:"clean",
     body:"CI is still pending",comments:0,review_comments:0,html_url:"https://example.invalid/7",
     head:{sha:$head,ref:"trial",repo:{full_name:"author/example"}},
     base:{sha:$base,ref:"example",repo:{full_name:"team/example",default_branch:"example"}}},
 base:{name:"example",commit:{sha:$base}},
 checks:{total_count:1,check_runs:[{name:"verify",head_sha:$head,status:"completed",conclusion:"success"}]},
 status:{sha:$head,total_count:0,statuses:[]}, comments:[],reviews:[],inline:[]} |
{data:{node:{id:"node",headRefOid:$head,baseRefOid:$base,baseRefName:"example",
             repository:{viewerPermission:"WRITE"},reviewDecision:null,
             reviewThreads:{pageInfo:{hasNextPage:false},nodes:[]}}}} as $review |
def gate($r):
    .pr.draft=false | read | .next_action="merge" | verify_reviews($r;"node") | .next_action;
[
  expect("DRAFT_REVIEW"),
  (.pr.draft=false | expect("FORK_REVIEW")),
  (.pr.head.repo=null | expect("SOURCE_MISSING")),
  (.pr.state="closed" | expect("STATE_CHANGED")),
  (.pr.base.ref="main" | .base.name="main" | expect("NON_DEFAULT_TARGET")),
  (.base.commit.sha=$head | expect("BASE_MOVED")),
  (.pr.mergeable=false | expect("CONFLICT")),
  (.pr.mergeable=null | expect("MERGEABILITY_UNKNOWN")),
  (.pr.body="Remains a draft for visual review." | expect("HOLD_CLAIM")),
  (.pr.body="Keep this draft out of integration." | expect("HOLD_CLAIM")),
  (.pr.title="[WIP] Trial" | expect("HOLD_CLAIM")),
  (.pr.body="- [ ] Run on device" | expect("HOLD_CLAIM")),
  (.pr.labels=[{name:"on hold"}] | expect("HOLD_CLAIM")),
  (.pr.comments=1 | .comments=[{body:"Do not merge until the pilot concludes"}] | expect("HOLD_CLAIM")),
  (.reviews=[{state:"CHANGES_REQUESTED",user:{login:"reviewer"},html_url:"review"}] | expect("CHANGES_REQUESTED")),
  (.checks={total_count:0,check_runs:[]} | expect("NO_CHECKS")),
  (.checks.check_runs[0].head_sha=$base | expect("INCOMPLETE_OBSERVATIONS")),
  (.checks.total_count=130 | expect("INCOMPLETE_OBSERVATIONS")),
  (.status.total_count=1 | .status.statuses=[{context:"gate",state:"failure"}] | expect("CHECK_NOT_PASSED")),
  (.checks.check_runs[0].status="in_progress" | expect("CI_PENDING")),
  (["failure","skipped","cancelled","neutral","action_required",null][] as $bad |
    .checks.check_runs[0].conclusion=$bad | expect("CHECK_NOT_PASSED")),
  (gate($review) == "merge"),
  (gate($review | .data.node.repository.viewerPermission="READ") == "coordinate-upstream"),
  (gate($review | .data.node.reviewThreads.pageInfo.hasNextPage=true) == "inspect-review-threads"),
  (gate($review | .data.node.reviewThreads.nodes=[{isResolved:false}]) == "address-review"),
  (gate($review | .data.node.reviewDecision="REVIEW_REQUIRED") == "inspect-merge-requirements"),
  (try gate($review | .data.node.headRefOid=$base) catch "refused") == "refused"
] | if all(.[]; .==true) then "PASS \(length) PR follow-up cases" else error("review gate failure") end
