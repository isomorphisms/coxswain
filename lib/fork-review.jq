def review_fork:
  .fork.full_name as $fork | .fork.parent.full_name as $upstream |
  .source.name as $branch | .source.commit.sha as $head |
  .target.name as $target | .target.commit.sha as $base |
  .comparison as $graph |
  def decision($code; $step; $detail):
    {action:"CONTINUE", reason_code:$code, next_action:$step, detail:$detail};
  def uncertain:
    decision("FORK_UNKNOWN"; "refresh-fork"; "Recheck source, parent, pull requests and comparison before proposing integration.");
  def count: type == "number" and . >= 0 and . == floor;
  def sha: type == "string" and test("^[a-f0-9]{40}$");
  def same_branch: .head.ref == $branch and .head.repo.full_name == $fork;
  ([.pulls[] | select(same_branch and (.state == "open" or .head.sha == $head)) |
    {number,title,url:.html_url,state,head:.head.sha,base:.base.ref}] | sort_by(.number)) as $prs |
  [$prs[] | select(.state == "open")] as $open |
  {repository:$upstream,base_ref:$target,base:$base,live_base:$base,default_branch:$target,
   fork:true,head_repository:$fork,head_ref:$branch,head:$head,
   url:"https://github.com/\($upstream)/compare/\($base)...\($head)",pull_requests:$prs,
   ahead_by:$graph.ahead_by,behind_by:$graph.behind_by} as $identity |
  $identity + (
    if .fork.fork != true or $fork == $upstream or $target != .fork.parent.default_branch or
       ([$head,$base] | all(sha)|not) or any(.pulls[];
         .base.repo.full_name != $upstream or .head.ref != $branch or
         (.state != "open" and .state != "closed") or (.head.sha|sha|not) or
         (.head.repo.full_name == null and (.state == "open" or .head.sha == $head))) then uncertain
    elif ($open|length) > 0 then
      (($open | map(select(.base == $target)) | first) // $open[0]) as $pr |
      decision(if $pr.base == $target then "FORK_PR_OPEN" else "FORK_PR_STACKED" end;
        "follow-pr"; "Inspect the existing PR against \($pr.base) with grease bin/pr-followup.grease \($upstream) \($pr.number).")
      + {pr:$pr.number,title:$pr.title,url:$pr.url}
    elif ($prs|length) > 0 then
      decision("FORK_PR_CLOSED"; "inspect-closure"; "This head already had a closed PR. Check the outcome before proposing it again.")
      + {pr:$prs[-1].number,title:$prs[-1].title,url:$prs[-1].url}
    elif $graph.base_commit.sha != $base or ([$graph.ahead_by,$graph.behind_by] | all(count)|not) then uncertain
    elif ($graph.status == "identical" and $base == $head and $graph.behind_by == 0 and $graph.ahead_by == 0) or
         ($graph.status == "behind" and $base != $head and $graph.behind_by > 0 and $graph.ahead_by == 0 and $graph.merge_base_commit.sha == $head) then
      decision("FORK_CONTAINED"; "-"; "The upstream default branch contains this head.") + {action:"DONE"}
    elif $graph.commits[-1].sha != $head or $graph.ahead_by < 1 or $head == $base then uncertain
    elif $graph.status == "diverged" and $graph.behind_by > 0 then
      decision("FORK_DIVERGED"; "inspect-divergence"; "Check overlapping changes and reconcile the branch before proposing integration.")
    elif $graph.status == "ahead" and $graph.behind_by == 0 and $graph.merge_base_commit.sha == $base and
         ($graph.files | type == "array" and length > 0) then
      decision("FORK_AHEAD"; "review-diff-for-pr"; "Review scope, diff and tests for an upstream PR against \($target). Ancestry alone grants no merge authority.")
    else uncertain end
  );
