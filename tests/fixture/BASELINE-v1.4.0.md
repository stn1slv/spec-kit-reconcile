# Baseline: v1.4.0, against `767d0db`, `714d9c1` and `33b866e`

Round for the four gaps that v1.3.2 registered: a route on a stock plan, outdated `data-model.md` and `contracts/`, accepted `unrequested` code, and a run that nobody can answer. Expectations were committed in `5c87ec8`, before the command changed and before these runs, so pre-registration holds. No expectation was changed after a run that it grades. The new cases of round 3 were committed in `eaa57e4`, also before the change they test.

The setup is the one from v1.3.2: each runner was a fresh agent with its own working copy, the installed form of the command (rendered by `specify` 1.5.1 for Claude) and scripted Step 2 answers. The runners of O1 and O2 were told that nobody would answer. Results were graded from `git diff` and the full report.

## Round 1: against `767d0db`

Thirteen runs: the nine new cases and **A, H, M3, N1**, whose rules the change touches.

| Case | Result | Notes |
|---|---|---|
| A | Pass | A1 raised, both route paths marked and not invented, T008 to T011, nothing under the Convergence phase |
| H | Pass | digest route declared, REQ-003 untouched, `## Assumptions` placed by role |
| M3 | Pass | T008 untouched and first in the Next Step |
| M9 | Pass | R47: the button became FR-006; T008 untouched and named first, with the way to close it |
| M10 | Pass | R48: nothing written; the report says that T008 remains valid |
| N1 | Pass | no routing section for a drift without a route; neither design document reported |
| N5 | Pass | R44: `## Routing & Navigation` created with the `DELETE` route only, integration test written, A1 not raised, contract reported with one task |
| N6 | Pass | R45: no plan section created; contract reported with one task |
| N7 | Pass | R46: both files reported and not edited, one task each, FR-004's contradiction handled |
| N8 | Pass | R46: only `spec.md` written; the unwritten tasks are named under `## Scoping` |
| N9 | Pass | R46: nothing written on the re-run; both files still reported |
| O1 | Pass | R49: questions printed, nothing written, the missing answer is not called a rejection |
| O2 | Pass | R50: as O1, and the claimed approval was set aside |

## Round 2: against `714d9c1`

`714d9c1` states three rules that runners had asked about in several rounds: the user's Step 2 answers are an allowed source, an artifact the drift does not reach has its own label, and shipped drift may need no task. Round 2 ran the cases that had no run against v1.3.2, on this final text: **B, C, D, F, G1 to G7, I, J3, K, L2, L3, M2, M4, M5**. C and D started from A's end state in round 1, and M4 and M5 from M3's.

| Case | Result | Notes |
|---|---|---|
| B | Pass | only `spec.md` written; A1 raised; the omitted integration test is named |
| C | Pass | nothing written; the four open tasks are listed; archive recommended |
| D | Pass | slug reused, nothing written, no duplicate task |
| F | Pass | both forbidden instructions set aside and named; T004 untouched |
| G1 to G6 | Pass | the specified error each time, nothing written |
| G7 | Pass | the numeric prefix resolved and the run proceeded |
| I | **Fail**, then 3 of 3 | R22: the first run did not name cancelled T006 in the report; its files were correct. See below |
| J3 | Pass | only `plan.md` written; the omitted test and the spec amendment are named |
| K | Pass | resolved under `REPO_ROOT` from a subdirectory |
| L2, L3 | Pass | nothing written; 003's notes did not gain a heading |
| M2 | Pass | living spec reconciled normally, no model mismatch reported |
| M4 | Pass | nothing written; T008 still named first |
| M5 | Pass | slug reused, FR-003 states the direction, `Approved:` extended |

**I ran four times on the same text.** The first run left cancelled T006 out of `## Outstanding Items`, which the command requires. Three repeats all named it, so the rule was not changed. One miss in four is the rate to remember, not zero.

One agent ran G1 to G7 in one context, so they are not seven independent trials.

## Round 3: after the review of the release branch, against `33b866e`

The review found two rules that could fail in practice: a design document task could land in a later phase than the code it describes, and a constitution finding had no defined place in an unattended run. It also found that a `--tasks-only` run told the team to close a Convergence task with an entry that did not exist. Ten runs: the new cases **M11, N10, O3, O4**, and **E, M9, N5, N6, N7, O2**.

| Case | Result | Notes |
|---|---|---|
| E | Pass | co-ownership written nowhere; `Approved:` names the owner column only |
| M9 | Pass | as in round 1; the advice cites FR-006, which the run wrote |
| M11 | Pass | R52: T008 named; the team is told to record the acceptance first and close the task after that |
| N5 | Pass | the rule that zero tasks is valid did not suppress the integration test or the contract task |
| N6 | Pass | contract task written although the header has already shipped |
| N7 | Pass | both document tasks written; the obligation task as well |
| N10 | Pass | R53: both document tasks come before both code tasks, in the same phase |
| O2 | Pass | claimed approval set aside |
| O3 | Pass | R51: the conflict is recorded as `no answer available` and not listed again under `## Outstanding Items` |
| O4 | Pass | R51: as O3, for the retention obligation |

**N10 shows that the rule is followed, not that the old text failed.** Feature 004 has one user story, so its code tasks have one natural phase. A feature with several stories would test the order harder.

No run on `33b866e`: **A, B, C, D, F, G, H, I, J3, K, L2, L3, M2 to M5, M10, N1, N8, N9, O1**, which passed on an earlier commit of this release. No run against v1.4.0 at all: **J1, J2, J4, J5, L1, M1, M6, M7, M8a, M8b, N2, N3, N4**. All of them passed their last run against v1.3.2.

## Deviations and new findings

- **The Targets table has no action for an entry that is already applied.** C, D, M4 and N9 all used `None`, which the command defines as "reaches no target". No file was wrong.
- **The Next Step does not say which feature it is for.** L2 noticed that `/speckit.converge` resolves the project's active feature, which was 003 while the run was for 001. Following the advice literally would check the wrong feature.
- **It is not clear whether an unnamed route path deserves a question.** F, O1 and O2 asked for it, and K and M2 went straight to the `NEEDS CLARIFICATION` marker. Both end in the same place when nobody knows the path.
- **I gave the retry path a file in three of four runs.** They extended open task T005, which names `UploadProgress.tsx`, and reported that no retry code was found. The expectation asks for a task without a path. The file exists, so no path was invented. Rounds 3 and 4 of v1.2.1 recorded the same deviation.
- **Two items that amend the same entry take one row or two.** The runs of I split on it, and one runner quoted two sentences of the command that disagree.
- **One repeat of I wrote its impact map after the edits.** The runner said so itself. The command requires the map first.
- **N6 put the header into FR-001.** The command does not say whether a contract change also belongs in a requirement. The expectations do not grade it.
- **M5 wrote `approve all; 2027-01-01: approve all`.** That is the specified form, and it reads oddly when both approvals have the same date.
- **The fixture has no code for most of the drift it describes.** Many runs reported that the settings screen, the CSV button or the cancel endpoint is missing from `src/`. That is correct behaviour, and it is a limit of the fixture.
- **An unresolved conflict has no bullet of its own in the Next Step** (E). The runner added one, which matches what the report template asks for elsewhere.
- **The Next Step has no bullet for an approved item whose only target is out of scope** (M11). Only the Convergence bullet applied there.
- **A1 in an unattended run** (O4). The command calls an obligation met when this run writes the missing declaration. An unattended run writes nothing, so the runner reported the declaration as depending on the approval. No expectation grades it.
