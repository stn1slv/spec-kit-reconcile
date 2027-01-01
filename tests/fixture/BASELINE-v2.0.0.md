# Baseline: v2.0.0 (in progress), against `8d1c7fb` and `18f6c53`

Stage 1 of version 2.0.0 shortens the command text from 17,361 to 10,221 words and is meant to change no behaviour. The expectations are therefore the ones of v1.5.0, unchanged. A case that fails here and passed on v1.5.0 points to a rule that the shortening lost.

The setup is the one from v1.5.0: each runner was a fresh agent with its own working copy, the installed form of the command (rendered by `specify` 1.5.1 for Claude) and scripted Step 2 answers. The runners of the O cases were told that nobody would answer. Results were graded from `git diff`, `git status` and the full report.

## Round 1: against `8d1c7fb`

62 runs, one for each case, with P1 counted as two runs. A usage limit stopped 17 of them, and the same agents continued them later. C and D started from A's end state, M4 and M5 from M3's, N9 from N7's, P3 from N10's, P6 and P10 from E's, and P2, P7, P8, P11 and P1's second run from the end state of P1's first run.

| Case | Result | Notes |
|---|---|---|
| A to F, H | Pass | B added a user story for the settings screen, A and F added only a requirement |
| G1 to G7 | Pass | the specified errors, and nothing written in G1 to G6 |
| I, J1 to J5, K | Pass | |
| L1, L2 | Pass | |
| L3 | **Finding** | nothing written, as expected. The Next Step told the team to reconsider T005 and FR-005, although nothing on disk records the withheld item (R55, negative half). See below |
| M1 to M11 | Pass | M8a and M8b included |
| N1 to N10 | Pass | |
| O1 to O4 | Pass | |
| P1 (both runs), P2 to P11 | Pass | |

**L3 showed a loss caused by the shortening.** The text of v1.5.0 says: "Another entry or task under the same slug is no reason for a warning, and when nothing on disk records the item, there is nothing to warn about." The short text kept only the first half of the rule. `18f6c53` restores the full wording. The same case had led to this rule in v1.5.0, so the two clauses are needed.

## Round 2: against `18f6c53`

L3 and the cases that depend on the restored rule.

| Case | Result | Notes |
|---|---|---|
| L3, three runs | Pass | no warning about T005 in any run, and each report says that nothing on disk records the item |
| P1, second run | Pass | FR-007, the scenario and T008 named, the choice left to the team |
| P7 | Pass | the conflict comes before implement, both outcomes described |
| P10 | Pass | implement appears only as what follows if the approval stands |

## Coverage

On `18f6c53`, the current text, only L3, P1 (second run), P7 and P10 ran. All other cases ran on `8d1c7fb`, which differs in this one rule. Every case ran once per text, except L3 in round 2, so a single pass is weak evidence. An independent check of the two texts, rule by rule, was made before round 1.

## Deviations and new findings

The findings of v1.5.0 were seen again, because stage 1 does not change the rules behind them. New or clearer in this round:

- **The slug of a withheld item is not settled when the drift is close to an earlier one** (L3). Two of the three runs in round 2 reused `upload-progress` and therefore recommended implement for the open T005. The third took a new slug and recommended converge only. Both follow from the rules, because "the same drift" has no definition.
- **The Sync Impact Map has no label for an artifact with both applied and withheld items** (P1, P6, P7), and none for a `tasks.md` with an open task that is only warned about (P8).
- **What the path lookup shows may contradict the gap report** (D, P2). The report says that the route or the sidebar entry exists, the checkout does not have it. Both runs named this and changed nothing. No rule says whether they should.
- **A requirement that is no longer wanted can be reworded or marked as retired** (P8). The run reworded it.
- **A clarification marker and an unmet obligation can concern the same value** (N8). The run asked two questions about one retention period.
- **The obligation question offers a remediation task under `--spec-only`** (N8, P9). The run can only name that task under `## Scoping`.
- **It is not clear whether unrelated open Convergence tasks should be named** (M2, M6, P1). These runs named T007, because implement would carry it out too. No rule asks for it.
- **A re-run asks the obligation question again** (C, N9), although a re-run does not reopen earlier judgments. An open task of the earlier run already covered the gap in N9.
- **Several runners read `git log` or `.specify/extensions.yml`**, which are outside the allowed sources. They said so and used nothing from them.
