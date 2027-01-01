# jq -s. Keep the single-response check from fix/evaluation-evidence.
def nonblank: type == "string" and test("\\S") and (index("\u0000") == null);
if length == 1 and (.[0] |
    type == "object" and
    keys == ["action","evidence_gaps","human_question","next_prompt","rationale"] and
    (.rationale | nonblank) and
    (.evidence_gaps | type == "array" and all(.[]; type == "string")) and
    (if .action == "CONTINUE" then
        (.next_prompt | nonblank) and .human_question == null
     elif .action == "HUMAN" then
        .next_prompt == null and (.human_question | nonblank)
     else (.action == "WAIT" or .action == "DONE") and
        .next_prompt == null and .human_question == null end)
) then .[0] else error("invalid supervisor result") end
