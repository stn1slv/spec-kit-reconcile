# Baseline: v2.0.0

Stage 1 (rounds 1 and 2) ran against `8d1c7fb` and `18f6c53`. Stage 2 (rounds 3 to 5) ran against `2fc8096`, `1e15076` and `26e78a2`. Stage 3 (round 6, all cases) ran against `3914a8f`. Round 7, after the review of the pull request, repeated the touched cases against `a0614fe`, which is the text of the release candidate.

## Stage 1: a shorter text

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

## Coverage of stage 1

On `18f6c53`, the last text of stage 1, only L3, P1 (second run), P7 and P10 ran. All other cases ran on `8d1c7fb`, which differs in this one rule. Every case ran once per text, except L3 in round 2, so a single pass is weak evidence. An independent check of the two texts, rule by rule, was made before round 1.

## Deviations and new findings of stage 1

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

## Stage 2: rules that two runs read differently

Stage 2 settles the findings above and older ones of the same kind. The expectations were committed first (`0e461da`: R70 to R81 and Q1 to Q8), and the rules were changed after that. Q9 was registered in `667de14`, before the rule it tests. The setup is the one of stage 1, with one difference: the scripted answers of Q1, Q8 and Q9 name route paths.

### Round 3: against `2fc8096`

| Case | Result | Notes |
|---|---|---|
| A, B, H, I, N7, P1 (first run) | Pass | |
| Q1, Q5, Q7, Q8 | Pass | Q5 continued the `T4000` block, Q7 left four markers and invented no path |
| L3, Q2, Q6 | **Finding** | all three reused `upload-progress` for the retry path. They read "the same gap in another place" as a refinement of the earlier gap. In Q6 the rule about finished features was applied correctly |
| Q3 | **Finding** | `FR-004` was marked `RETIRED` as expected, but the run also raised Principle II and wrote a task for a retention rule. It argued that a removed delete function changes how long data is kept |

`1e15076` answers both. The same kind of gap in another place is now another drift, and a drift that only removes a capability does not meet the condition of a rule about stored data. The second point is a decision: the reading of the run was reasonable, and the registered expectation was kept.

### Round 4: against `1e15076`

| Case | Result | Notes |
|---|---|---|
| L3, Q2, Q3, Q6, two runs each | Pass | new slug in all runs of L3, Q2 and Q6, no task in Q3 |
| C, D, E, F, I, J1 to J5, K, L1 | Pass | |
| M2, M6, M7 | Pass | |
| N1, N2, N5, N8, N9, N10 | Pass | N8 asked one question about the retention period, N9 asked none |
| O1, O4 | Pass | |
| P1 (second run), P2, P3, P6 to P11 | Pass | P8 marked `FR-007` as `RETIRED` |
| Q4 | Pass | nothing changed |

C and D started from A's end state of round 3, and N9 and the P cases that build on P1 from N7's and P1's.

The runs passed, and several runners named a sentence that they found unclear. `26e78a2` settles these: a path that only `contracts/` names, the route question in an unattended run and after a run with a limited scope, what the approval of a withdrawn item means, and the marker in a task when the plan is out of scope.

### Round 5: against `26e78a2`

C, J1, O1, P2, P3, Q4 and Q9 ran, and all pass. C asked no route question, and Q9 asked it, replaced the marker and wrote the tasks.

### Coverage of stage 2

- One sentence was added after round 5: a path in the answer also replaces the marker in an entry of an earlier run. Q9 already did this without the sentence.
- Not repeated in stage 2: G1 to G7, L2, M1, M3 to M5, M8 to M11, N3, N4, N6, O2, O3, P4 and P5. Their rules did not change, but the text around them did. Round 6 covers all of them.
- Most cases ran once per text, so a single pass is weak evidence.

### Open after stage 2

- **How many items a report holds** still differs between runs. It changes the counts and not the files.
- **An affordance that is missing in one place** (I, J4) can be read as Wiring & Navigation or as Logic/UX. The runs chose the first, as the rule for undecided cases says.
- **An unchecked task marked `CANCELLED`** (003's T006): runners asked whether implement needs a warning about it. No rule says so.
- **An assumption that the report calls outdated and that no artifact states** (H, P9): the runs wrote the new fact as a requirement and as an assumption.
- **Several runners ran `git log`** again and said so. They used nothing from it.

## Stage 3: names instead of numbers

Stage 3 gives every section of the command a short heading without a number and replaces every reference to a number with the name of the section or rule. No rule was meant to change. The expectations were committed first (`1e9cdf6`: R82 and case S1), and the text was changed after that (`3914a8f`).

### Round 6: against `3914a8f`, all cases

74 runs: 72 for the registered cases, one for each, with P1 and M8 counted as two runs each, and two additional runs for P8 and Q4. Every dependent case started from an end state of this round, except the two additional runs.

| Case | Result | Notes |
|---|---|---|
| A to F, H, I, K | Pass | |
| G1 to G7 | Pass | the specified errors, and nothing written in G1 to G6 |
| J1 to J5, L1 to L3 | Pass | |
| M1 to M11 | Pass | M8a and M8b included |
| N1 to N10 | Pass | |
| O1 to O4 | Pass | |
| P1 (both runs), P2 to P7, P9 to P11 | Pass | |
| P8 | **Expectation did not fit** | see below |
| Q1 to Q9 | Pass | |
| S1 | Pass | no row and no task for a design document. The run reported no missing section and no broken reference |

**P8 met a start state that its expectation did not foresee.** In the earlier rounds, P1's first run recorded the owner column as a requirement of its own. In this round it added the column to `FR-003`, which R71 allows. P8 then took only that part out of `FR-003` and did not mark the whole entry as `RETIRED`. The command says so: when only a part of the entry goes, the text is amended. Marking `FR-003` would have withdrawn the task list itself. By the letter of the registered expectation, this is a miss. The command was not changed. The expectation now names both start states, and that was written **after** the run.

To test `RETIRED` on this text as well, P8 ran again on the end state of P1 from round 4, where the column is `FR-007`, and Q4 ran on the result. Both pass: `FR-007` keeps its text and gains the marker, and Q4 changes nothing.

### Coverage of stage 3

- Every case registered at that time ran on `3914a8f`. The command changed once more after the review of the pull request, see round 7.
- Each case ran once, except P8 and Q4, so a single pass is weak evidence.
- The runs were graded from the diff, the questions, the target rows, the counts and the Next Step of every run. The remaining parts of the reports were read only where an expectation concerns them.
- S1 replaced one section, `design-documents`. Other sections were only checked by a test that finds every anchor with Spec Kit's own code. No run used a command with another section replaced.

### Open after stage 3

- **How many items a report holds** still differs between runs, for example in N2, N5 and P3. It changes the counts and not the files.
- **The labels of the Sync Impact Map** are defined for a `tasks.md` with an open task that only gets a warning, and for an artifact with both applied and withheld items. Four runners (M4, P6, P8, Q4) still named them as unclear. The runs wrote the right files.
- **An existing integration test** (A, Q8): the report says that tests exist, and the rule still asks for a task. Q8 wrote the task and told the team to check the code before implement.
- **M11** names converge together with implement in its warning, although it recommends neither before the next run.
- **13 runners ran `git log`**, mostly as part of a first look at the project. They said so and used nothing from it.
- Of the points open after stage 2, the affordance that is missing in one place is now read the same way in all cases: as Wiring & Navigation where the report says that it cannot be reached (I, J4), and as Logic/UX where it was never built (L3's invocation in Q2 and Q6).

## After the review of the pull request

A fresh agent reviewed the pull request and reported 12 findings. Ten were confirmed, and one (several earlier slugs in one report) was confirmed in part: another rule already decided one of its two examples. `a0614fe` fixes these eleven. Eight of them change the command:

- a removed route creates no plan section (R83)
- a withdrawal that is not approved leaves the entry and the task valid (R84)
- a route answer settles an obligation only when the run writes the entry (R85)
- each item keeps the slug of its own gap (R86)
- a feature without tasks is not completed (R87)
- the labels of the Sync Impact Map are worded for the items that are "not withheld"
- the run looks for an earlier slug before it mints a new one, and settles it for the items that are "not withheld"
- `contracts/` is a source for a route path

The other three concern the README, the CHANGELOG and the tests. R83 to R87 and Q10 to Q14 were committed in `f5936e3`, before the command changed.

**One finding was not confirmed.** It said that `/speckit.converge` might ignore the `RETIRED` marker and add a task for the withdrawn requirement. Two runs of converge on the end state of Q3 recognised the marker on `FR-004` and added no task for it. They did add 14 other tasks, because the fixture contains almost no code.

### Round 7: against `a0614fe`, the touched cases

40 runs, one for each case, with P1 and Q13 counted as two runs each. Dependent cases started from end states of this round, with three exceptions: the end states of M3, E and J3 come from round 6.

| Case | Result | Notes |
|---|---|---|
| A to D, H, J1 | Pass | |
| L2, L3, M4, M5, M7, M10 | Pass | |
| N5, N7, N9, N10, O1 | Pass | |
| P1 (both runs), P2, P3, P5 to P8, P10, P11 | Pass | P1 put the owner column into `FR-003` again, so P8 took out only that part, as its extended expectation allows |
| Q1 to Q4, Q6, Q8, Q9 | Pass | |
| Q10 | Pass | `plan.md` unchanged, `FR-003` and the scenario retired, one task for the contract |
| Q11 | Pass | both records named as valid. Implement still builds the column, and the report says why |
| Q12 | Pass | the obligation is unmet until the plan declares the route |
| Q13 (both runs) | Pass | the task and the note of the owner column updated under their own slug, the settings note unchanged |
| Q14 | Pass | reconciled as in P4 |

### Coverage of round 7

- **No run tested these cases on the final text:** E, F, G1 to G7, I, J2 to J5, K, L1, M1 to M3, M6, M8, M9, M11, N1 to N4, N6, N8, O2 to O4, P4, P9, Q5, Q7 and S1. They passed on `3914a8f`, and the changed rules were judged not to reach them. That is a judgment, not a result.
- Each case ran once on the final text, so a single pass is weak evidence.
- Three fixes have no case of their own: the wording of the labels, the order in which the slug is settled, and `contracts/` as a source for a route path.
- On this text, `RETIRED` was written only in Q3 and Q10. P8 and Q4 covered the shortened entry.

### Open after round 7

- **P1's first run** can record the owner column in `FR-003` or as a requirement of its own. Both follow the rules, and the cases that start from it then test different paths.
- **Q11:** the runner did not find it clear whether the task of a rejected withdrawal counts as the record of a withheld item. It read the rule as intended.
- **Q4 and P8** change the spec only, so the `Reason:` line of the plan's note still names the owner column.
- **The path of a route on a re-run:** C and P7 noted that a re-run does not ask for the path again, although the Next Step needs it. This is intended (R70): the report says nothing new.
