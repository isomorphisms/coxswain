# Blackball teacher profiles

Each pass reads the [Blackball catalog](https://github.com/bl4ckb4ll/blackball/tree/blackball/education/teaching/professors).
Its stable teacher IDs include people known only from teaching statements.
Keep uncredited course documents separate. A name on a reading list, a file
host or a current department roster is insufficient evidence for a course credit.

## Run a pass

Use Node 22 or newer and a clean, trusted Blackball checkout with the history
needed by its catalog. The command runs Blackball's own build check and imports
its catalog. Inspect changes to executable files before running a proposed
revision, and run without credentials. A failed build, missing input or
malformed review stops the pass. Investigate the error before reporting counts.

From the Coxswain checkout, run `node watch/blackball-teachers.mjs /path/to/blackball`.
The JSON contains the exact Blackball revision, a bounded next prompt and
the full list of open IDs. Append `--tsv` to get every named teacher, course
and work counts, stage, fingerprint, last attempt and revision.

1. Read the current default branch first. Check existing Blackball proposals for
   the same people and work in progress. Measure the working revision separately.
   Do not count proposed changes as landed. The work table and generator were
   introduced in [the Cassarino proposal](https://github.com/bl4ckb4ll/blackball/pull/285).
   [The instructor investigation](https://github.com/bl4ckb4ll/blackball/pull/284)
   distinguishes general documents, leads and named credits.
2. A worker advances the selected batch in Blackball, checks sources, rebuilds
   affected pages and verifies the committed revision. Keep a single active
   proposal for the batch series. Carry unfinished checks forward. A pull
   request alone resolves nothing.
3. Repeat on the next pass, even after provisional `DONE`. Verify the live
   default branch, open proposals, sources and unresolved credits independently
   before retiring work. No write, merge or publication is performed by the
   selector itself.

## What the worker checks

| Stage | Next action |
| --- | --- |
| `PROFILE` | Go beyond the introductory paragraph. Identify the person from public institutional or author sources. Explain the particular works, questions, arguments and examples. Record dated evidence in Blackball's `work-evidence.tsv` with precise locators, credits, URLs, organizations and relevant cross-references. |
| `CHECK` | In a separate pass, reopen the original sources. Check identity and affiliations in the relevant period, courses, readings, assignments, teaching statements, works and every evidence row. Follow the links. Check the substance of a comparison and who actually made it. |
| `REVISE` | Fix the documented error or omission in the source data. Rebuild. Leave the corrected version for a subsequent reviewer. |
| `BLOCKED` | Record the attempted source, specific gap and next lead. Revisit it without delaying other teachers. |
| `CHECKED` | A separate reader recorded a successful review for this version. Changes to the page or the underlying teacher, course, statement or work data reopen it. |

Quote short, exact passages when useful and permitted. Preserve spelling,
attribution and page or section. Label paraphrases and interpretations. A work
written by a teacher, a work assigned and a work discussed have different
relationships to that teacher. Distinguish a publisher, sponsor or venue from
an employer. Link to specific entries on both sides when the sources support it.
Check for omissions as well as errors. A single token citation or a build
passing does not establish adequate coverage. For a teacher with no known
publications, examine their actual teaching material. Never invent a work.

Each pass selects up to three checks, three profiles, one oldest revision or
blocker and one rotating credit investigation. Changed records get a slot
alongside new IDs. Finish checks of earlier work before writing new rows.
After an unsuccessful attempt, record the new finding and date so other work
gets a turn. Look for section and term evidence on the selected document.
Reviewed general syllabi stay in the count but have no named teacher to pursue.
Open credits and leads keep the investigation active.

## Record the review in Blackball

Use `education/teaching/professors/profile-checks.tsv` in the working Blackball
branch. Its absence means no recorded checks. Keep one current row per teacher
and let Git preserve prior attempts. The literal tab-separated header is

```tsv
profile	fingerprint	result	checked_on	reviewer	source	locator	finding	evidence_ids
```

Take the ID and SHA-256 fingerprint from `--tsv` on the committed version
actually reviewed. Use `CHECKED`, `REVISE` or `BLOCKED`, a UTC date
(`YYYY-MM-DD`), a public reviewer or review-run identifier, a precise source
URL, its locator and a concrete finding. Include what was checked and any
limitations. Use space-separated work IDs, or `-` if none were checked.
For `CHECKED`, list **all** verified work IDs and use one of their exact
source URLs as the anchor. A partial review stays open. Never sign off on
your own edits in the same pass. Keep private job context out of the file.

The selector checks the version, review fields, dates, source membership and
ID coverage. It cannot establish the reader's independence, the truth of
the findings or silent changes to an external site. A later reader must
verify those against the originals. Correct any disputed receipt.

Run `node --test tests/blackball-teachers.test.mjs` for the synthetic cases.
