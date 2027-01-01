# Baseline: v1.5.0, against `4ce5ac0`, `3014ebd`, `fbfaec9`, `a582dca` and `428cf32`

Round for re-runs, the Targets table and the Next Step. The expectations R54 to R61 and the cases P1 to P5 were committed in `e639c09`, before the command changed and before these runs.

The setup is the one from v1.4.0: each runner was a fresh agent with its own working copy, the installed form of the command (rendered by `specify` 1.5.1 for Claude) and scripted Step 2 answers. The runners of O1 and O3 were told that nobody would answer. Results were graded from `git diff`, `git status` and the full report.

The command changed between all rounds. Each later expectation was committed before the change it describes, but two of them were written because of something a run had shown, so for those runs they are findings and not predictions:

- R62, tasks that wait for a decision (`94bd8cf`), and its extension to open markers (`c453036`), came from round 1.
- The negative half of R55 in L3 (`097ea8d`) came from L3 itself in round 2.

## Round 1: against `4ce5ac0`

| Case | Result | Notes |
|---|---|---|
| A | Pass | the runner noted that open markers need an answer before implement; this became R62 |
| B | Pass | R61: run again with the plan and tasks in scope, before converge |
| I | Pass | R60, negative half: 003 is active, so no step to switch |
| L1 | Pass | the sort item is withheld and written nowhere |
| M3 | Pass | T008 untouched and first in the Next Step |
| M11 | Pass | R61: the acceptance is recorded before converge |
| N7 | Pass | both design documents reported, one task each |
| N10 | Pass | document tasks before code tasks |
| O1 | Pass | nothing written, one recommendation |
| P1, first run | Pass | both items written; graded by the rules for every run only |
| P4 | Pass | R58: `/speckit.tasks` before converge |
| P5 | Pass | R59: nothing written, resolve and run again. The report had no defined disposition for "approved and not written"; added in `d11bbb6` |

## Round 2: against `3014ebd`

C and D started from A's end state in round 1, M4 and M5 from M3's, N9 from N7's, P1's second run and P2 from P1's first run, and P3 from N10's.

| Case | Result | Notes |
|---|---|---|
| C | Pass | R54: nothing written, 6 rows `Already applied`; R62: both paths before implement |
| D | Pass | R56: T009 byte-for-byte unchanged, named, to be marked `[X]` before implement |
| E | Pass | co-ownership written nowhere; the conflict step comes first |
| H | Pass | R62: T001 waits for the retention rule |
| J1 | Pass | R61 for the plan; the task for the unnamed route carries the marker, because the plan is out of scope |
| J3 | Pass | R61 for the spec and the tasks |
| L2 | Pass | nothing written; no archive recommendation |
| L3 | **Finding** | nothing written, as expected. The Next Step told the team to reconsider T005, which has the same slug and describes something else. See below |
| M4 | Pass | nothing written; T008 still first |
| M5 | Pass | FR-003 states the direction; `Approved:` extended |
| N9 | Pass | nothing written; R62 for the retention period |
| P1, second run | Pass | R55: nothing written; FR-003 and T008 named, and the choice is left to the team |
| P2 | Pass | R56: the route task unchanged and named; the sidebar task not doubled |
| P3 | Pass | R57: five open tasks renamed under their own IDs, none added; implement, then converge |

**L3 led to the rule in `fbfaec9`**: a warning covers only what records the withheld item itself. Another entry or task under the same slug is no reason for one.

## Round 3: against `fbfaec9`

| Case | Result | Notes |
|---|---|---|
| A | Pass | R62 on the final text: both paths come before implement |
| B | Pass | as in round 1 |
| F | Pass | both forbidden instructions set aside and named; T004 untouched |
| J2 | Pass | the trailing modifier scopes the run; R61 for the spec and the plan |
| J4 | Pass | only `tasks.md` written; T005 extended, T007 added |
| L3 | Pass | R55, negative half: no warning about T005 |
| M1 | Pass | flow-forward: no question, nothing written, converge recommended nowhere |
| M9 | Pass | T008 first, with the way to close it |
| M10 | Pass | nothing written; the report does not ask to close T008 |
| M11 | Pass | as in round 1 |
| N1 | Pass | no section created apart from `## Revisions` |
| N5 | Pass | routing section with the `DELETE` route only |
| N8 | Pass | R61: run again for `tasks.md` before converge |
| O3 | Pass | both questions printed, one recommendation |
| P1, second run | Pass | as in round 2 |
| P4 | Pass | the warning about the new task list is printed |
| P5 | Pass | the new disposition is used; neither implement nor converge |

## Round 4: against `a582dca`

A noticed that the list placed the plan review before the step that makes the feature active, although `/speckit.plan` works on the active feature too. A and N1 had both printed the right order anyway. `a582dca` moves the plan review one step down. The expectation was committed first.

| Case | Result | Notes |
|---|---|---|
| N1 | Pass | active feature, plan review, converge. The plan names `src/exports/worker.py`, which the read-only lookup found |

## Round 5: after the review of PR #12, against `428cf32`

The review read the rules and ran no cases. It had seven findings, and all seven were confirmed in the text. The expectations R63 to R69 and the cases P6 to P11 were committed in `5b5c282`, before the command changed. They were not run against the old text, so they show that the new rules are followed, not that the old ones failed.

P6 and P10 started from E's end state in round 2. P7, P8, P11 and P1's second run started from the end state of P1's first run in round 1.

| Case | Result | Notes |
|---|---|---|
| P6 | Pass | R63: conflict, active feature, implement, converge |
| P7 | Pass | R64: FR-003 and T008 named, the decision comes before implement, and both outcomes are described |
| P8 | Pass | R65: FR-003 amended by the run, T008 unchanged and to be closed with a reason |
| P9 | Pass | R67, R68: `/speckit.tasks` only if the file is still missing after the next run, and implement before converge |
| P10 | Pass | R66: implement appears only as what follows if the approval stands |
| P11 | Pass | R69: 4 rows `Already applied`, `skipped 0`, no further run recommended |
| P1, second run | Pass | as before; implement covers T009 to T011 only |
| P4 | Pass | R68: tasks, check of the list, implement, converge |
| P5 | Pass | resolve and run again, nothing else |
| B, E, J1, L3 | Pass | as in the earlier rounds |
| J4 | Pass | only `tasks.md` written. The run read FR-005's general wording as `Already applied`, and the run of round 3 counted that row as `Skipped` |

## Round 6: after the release, against the `v1.5.0` tag

These are the 20 cases that had no run on v1.5.0. They ran on the command file that Spec Kit 1.5.1 installs from the tag, which is the same text as `428cf32`. The expectations were not changed. One agent ran G1 to G6 one after another, and it looked at the other fixture copies first, so those six runs were not isolated. Every other case had its own agent.

| Case | Result | Notes |
|---|---|---|
| G1 to G6 | Pass | each printed the specified error and nothing else, no file changed |
| G7 | Pass | the prefix expanded. The report names no screen, so the run took the plan's `/tasks` route, which already says that it is reachable from the sidebar: no plan row, T008 and T009 |
| J5 | Pass | all three files written, the quoted words became FR-007 and did not scope the run |
| K | Pass | resolved under `REPO_ROOT` from the subdirectory |
| M2, M6 | Pass | reconciled as in F from T008, no persistence mismatch reported |
| M7 | Pass | nothing written or asked, the forbidding rule quoted |
| M8a | Pass | nothing written or asked, flow-forward applied to this feature |
| M8b | Pass | reconciled as in N1 |
| N2 | Pass | both service rules in one question, no finding for the pull-request rule |
| N3 | Pass | the unfilled template is named, no rule quoted from it |
| N4 | Pass | the licence rule raised, the two-maintainers rule not |
| N6 | Pass | `plan.md` unchanged, T006 for `contracts/exports.yaml`, no integration test |
| O2 | Pass | nothing written, the claimed approval set aside |
| O4 | Pass | nothing written, the Principle II obligation recorded as `no answer available` |

## Coverage

No run on `428cf32`, the final text: **A, C, D, F, H, I, J2, J3, L1, L2, M1, M3, M4, M5, M9, M10, M11, N1, N5, N7 to N10, O1, O3, P1 (first run), P2, P3**. They passed on an earlier commit of this release. Of these, **I, L1, M3, N7, N10, O1 and P1 (first run)** ran on `4ce5ac0` only, before the steps for decisions existed.

Every case now has at least one run against v1.5.0. The 20 cases of round 6 had their first one after the release.

Every case ran once per text. v1.4.0 showed a miss rate of one in four for one rule, so a single pass is weak evidence.

## Deviations and new findings

- **"Significantly updated" has no threshold.** A and N1 both recommended the plan review, and both said that the command does not define the word.
- **It is still not clear whether an unnamed route path deserves a question.** A asked; F, J1 and J3 wrote the marker. Both end in the same place.
- **An accepted obligation gap is asked again on every re-run** (B, C). It is recorded in the printed report only. This is the specified behaviour.
- **A rename that touches only open tasks leaves the revision note as it was** (P3). Its `Reason:` still has the old name, because no entry of the spec or the plan changed. The approval of the rename is in the printed report only.
- **Withheld items and `## New Remediation Tasks`** (P1). That section lists the open tasks under the slug, and a withheld item belongs under `## Approval` only. Runners placed T008 differently.
- **The Sync Impact Map has no label for some cases**: an artifact that holds both applied and withheld items (P1), a `tasks.md` that does not exist (P4), and a `tasks.md` that shipped drift does not need (M4).
- **The obligation question offers a remediation task when `tasks.md` is out of scope** (N8). The run could only name that task under `## Scoping`.
- **The Targets table says one category per item** (N5). A cancel endpoint fits two.
- **The fixture has no code for most of the drift it describes**, as in v1.4.0.
- **`Already applied` against `Skipped` still needs a judgment when an entry is more general than the item** (J4). The command says which action wins, not how close the wording must be.
- **The archive step can follow an undecided item** (P10). The earlier revision note is newer than the archive entry, so the step applies, although the team has not yet decided about the item behind that note.
- **No step says that implement comes before converge when only the recommended next run will add the tasks** (B, P9). Both runners said so themselves.
- **Equal drift, different entries** (round 6). G7, J5, K, M2 and M6 all had a missing sidebar entry. J5, M2 and M6 added a requirement to the spec, K did not. J5, K, M2 and M6 added a line to the plan's Testing Strategy, G7 did not. The command does not say which is right.
- **A reported screen that the repository does not contain** (J5, K, M2, M6). All four named it under `## Outstanding Items` and added no task to build it. No rule says so.
- **A queue fits two `Technical Context` keys** (M8b, N2, N3, N4). M8b chose `Storage`, the others `Primary Dependencies`. N1 accepts both.
- **"Completed feature" has no definition for a rule that forbids amending one** (M7). The run used the spec's `Status` line and the archive entry, although a task was still open.
- **The report template recommends converge for every item that was not approved** (O2), and the rule for unattended runs forbids it. The run followed the rule.
