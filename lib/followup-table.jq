# Flatten GitHub's nested data at the command boundary. One row per decision.
def links: map(select(. != null)) | unique | join(" ");
def text: if . == null or . == "" then "-" else tostring end;
(["action","reason_code","next_action","detail","repository","pr","title","url",
  "head_repository","head_ref","head","base_ref","base_sha","live_base","default_branch",
  "draft","fork","ahead_by","behind_by","related_prs","hold_claims","checks","evidence_urls"],
 (.[] |
  [.action,.reason_code,.next_action,.detail,.repository,.pr,.title,.url,
   (.source // .head_repository),(.branch // .head_ref),.head,.base_ref,(.base_sha // .base),
   .live_base,.default_branch,.draft,.fork,.ahead_by,.behind_by,
   ([.pull_requests[]?.url] | links),([.hold_claims[]?.reason] | join(" | ")),
   ([.checks[]? | "\(.name)=\(.state)"] | join(" ")),
   ([.hold_claims[]?.url,.objections[]?,.checks[]?.url] | links)] | map(text))) | @tsv
