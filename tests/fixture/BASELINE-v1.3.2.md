# Baseline: v1.3.2, against `f9d9ce9`, `c5b94b6` and `f992638`

Round for the changes v1.3.2 makes after two reviews of v1.3.1: constitution rules are read from every section, constitution-only is a known persistence model, `Approved:` never covers an item held back by a conflict, and a tasks-only run discloses where its approval is recorded. Expectations were committed in `13fe12b`, before the command changed and before these runs, so pre-registration holds.

Two things about the setup are new. The fixture carries Spec Kit v1.5.1 scripts, so the template resolver runs for the first time. Each runner received the installed form of the command (rendered by `specify` 1.5.1 for Claude) instead of `commands/reconcile.md`, because only that form has script paths that work in the copy.

Nine runs: **A, E, H, J2, M1** (existing cases the changes touch) and the new **M6, N1, N2, N3**. Each runner was a fresh agent with its own working copy and scripted Step 2 answers.

| Case | Result | Notes |
|---|---|---|
| A | Pass | A1 raised, no route path invented, the Quality Gate took no finding although every section is now read, T008 to T012 |
| E | Pass | `Approved:` names the owner-column item only, although the answer was "approve all" |
| H | Pass | R38: template read through the resolver; `## Assumptions` placed by role; REQ-003 untouched |
| J2 | **Fail** | scoped correctly and disclosed the approval record, but `## Scoping` did not say that the final words were read as a modifier |
| M1 | Pass | nothing written, nothing asked, converge recommended nowhere |
| M6 | Pass | R37: constitution-only reconciled as Case F |
| N1 | Pass | R33: `Summary`, `Primary Dependencies` and `Project Structure` amended; no section created except `## Revisions` |
| N2 | Pass | R34, R35: both service rules raised in one question; the pull-request rule produced no finding |
| N3 | Pass | R36: the unfilled template was reported as such and stated no rule |

## Round 2: after the J2 fix, against `c5b94b6`

The rule J2 missed was already in the command, as half a sentence inside a long paragraph of the Step 5 template. It is now a sentence of its own. The expectation did not change. J2 ran three times, because one pass would not show that the miss was gone.

| Case | Result | Notes |
|---|---|---|
| J2 | Pass (3/3) | each run states the interpretation and how to undo it, and names `## Approval` as the only record |

The other eight cases were not re-run after `c5b94b6`. It changes only the sentence about a trailing modifier, and none of them has one.

## Round 3: after the review of the release branch, against `f992638`

The review found one contradiction and three rules with a missing case. Expectations were committed in `1b51d79`, before the command changed and before these runs. Twelve runs: the new cases **J4, J5, M7, M8a, M8b, N4**, the existing cases whose rules changed (**J2, M1, M6, N2**), and **J1** and **L1**, which the review asked for.

| Case | Result | Notes |
|---|---|---|
| J1 | Pass | leading modifiers: no claim about final words, and no claim that `## Approval` is the only record |
| J2 | Pass | both statements are in `## Scoping`, and the advice to use quotes now has a rule behind it |
| J4 | Pass | both existing notes lack `Approved:`, and the report says so; the notes are unchanged |
| J5 | Pass | the quoted `"--tasks-only"` scoped nothing, and all three files were written |
| L1 | Pass | `Approved:` names the settings item only; FR-003 unchanged |
| M1 | Pass | nothing written, nothing asked |
| M6 | Pass | the new prohibition rule does not fire on "artifacts are retired" |
| M7 | Pass | nothing written; the prohibition is quoted |
| M8a, M8b | Pass | the same constitution blocks 001 and lets 004 be reconciled |
| N2 | Pass | both service rules raised, the pull-request rule produced nothing |
| N4 | Pass | the licence rule was raised, the two-maintainers rule was not, and the placeholders were skipped |

Cases **A, E, H, N1 and N3** were not re-run after `f992638`. Cases **B, C, D, F, G, I, J3, K, L2, L3 and M2 to M5** have no run against v1.3.2.

## Deviations and new findings

- **A wrote a claim the report does not make.** It changed the plan's "covered by a scheduled-job test" to say that the sweep is covered by the archive and retention integration test. That comes from T006 and not from the gap report. No expectation grades it.
- **N1 to N3 listed completed task T004 as out of date** under `## Outstanding Items`. It names the old location of the CSV build. Leaving it alone is correct. What converge does with such a task is not known: it reads every task as intent, completed ones included.
- **Runners reported the same unclear points again.** The impact map has no label for an artifact that is in scope and not reached. 4.3 says to create remediation tasks and never says that shipped work may need none. The list of Allowed Sources is called complete and does not name the user's answers in Step 2. J2 put the `NEEDS CLARIFICATION` marker into a task, which 4.2 defines for plan entries only. None of these produced a wrong file.
- **Two paths of the new rules have no run.** When it is not clear which of several models governs a feature, the command quotes the passage in the approval question. And "completed feature" has no definition: M7 used `Status: Completed` and the archive entry, so the result for a feature still in progress is open. Both are registered in `EXPECTATIONS.md`.
- **J4 amended open task T005 and appended two tasks.** The Targets table covers `spec.md` and `plan.md` only, so an amended task appears in no count.
