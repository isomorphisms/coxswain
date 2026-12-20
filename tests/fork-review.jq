# jq -L lib -ne -f tests/fork-review.jq
include "fork-review";

def expect(code):
  review_fork as $result |
  if $result.reason_code == code and
     $result.action == (if code == "FORK_CONTAINED" then "DONE" else "CONTINUE" end) and
     $result.next_action != "merge" then true
  else error("expected \(code), got \($result)") end;

("a"*40) as $head | ("b"*40) as $base |
{fork:{fork:true,full_name:"team/fork",parent:{full_name:"owner/project",default_branch:"project"}},
 source:{name:"work/one",commit:{sha:$head}},target:{name:"project",commit:{sha:$base}},
 comparison:{status:"ahead",base_commit:{sha:$base},merge_base_commit:{sha:$base},
             ahead_by:1,behind_by:0,commits:[{sha:$head}],files:[{filename:"one"}]},
 pulls:[]} |
{number:7,title:"Fixture",html_url:"https://github.com/owner/project/pull/7",state:"open",
 head:{ref:.source.name,sha:$head,repo:{full_name:.fork.full_name}},
 base:{ref:"project",repo:{full_name:.fork.parent.full_name}}} as $pr |
[
  expect("FORK_AHEAD"),
  (.pulls=[$pr] | expect("FORK_PR_OPEN")),
  (.pulls=[$pr] | .pulls[0].base.ref="another" | expect("FORK_PR_STACKED")),
  (.pulls=[$pr] | .pulls[0].state="closed" | expect("FORK_PR_CLOSED")),
  (.pulls=[$pr] | .pulls[0].state="closed" | .pulls[0].head.sha=$base | expect("FORK_AHEAD")),
  (.pulls=[$pr] | .pulls[0].head.repo=null | expect("FORK_UNKNOWN")),
  (.pulls=[$pr] | .pulls[0].head.repo.full_name="team/other" | expect("FORK_AHEAD")),
  (.comparison += {status:"diverged",behind_by:3,merge_base_commit:{sha:("c"*40)}} | expect("FORK_DIVERGED")),
  (.comparison += {status:"behind",ahead_by:0,behind_by:1,commits:[],merge_base_commit:{sha:$head}} | expect("FORK_CONTAINED")),
  (.comparison += {status:"behind",ahead_by:0,behind_by:1,commits:[]} | expect("FORK_UNKNOWN")),
  (.source.commit.sha=$base | .comparison += {status:"identical",ahead_by:0,commits:[]} | expect("FORK_CONTAINED")),
  (.comparison.commits[0].sha=$base | expect("FORK_UNKNOWN")),
  (.comparison.base_commit.sha=$head | expect("FORK_UNKNOWN")),
  (.comparison.files=[] | expect("FORK_UNKNOWN")),
  (.comparison.behind_by=null | expect("FORK_UNKNOWN")),
  (.target.name="main" | expect("FORK_UNKNOWN"))
] | "PASS \(. | length) fork comparisons"
