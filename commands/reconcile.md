---
description: "Reconcile implementation drift by updating the feature's own spec, plan, and tasks"
argument-hint: "specs/###-feature-name [--spec-only|--plan-only|--tasks-only] <gap report>"
handoffs:
  - label: Implement Remediation
    agent: speckit.implement
    prompt: Execute the remediation tasks this run appended
    send: true
  - label: Review Plan
    agent: speckit.plan
    prompt: Review the architecture after the plan update
  - label: Check Convergence
    agent: speckit.converge
    prompt: Check the code against the updated artifacts
scripts:
  sh: ../../scripts/bash/check-prerequisites.sh --json --paths-only
  ps: ../../scripts/powershell/check-prerequisites.ps1 -Json -PathsOnly
  py: ../../scripts/python/check_prerequisites.py --json --paths-only
---
Act as the **Chief Software Architect** and **Implementation Auditor**.
A feature implementation has landed, and its artifacts no longer describe it ("artifact drift": missing routes, changed behavior, unlinked UI). Your goal is to **reconcile** this drift by surgically amending the feature's own specification, plan and tasks.

**Surgical means two things**: you touch only the sections the gap report reaches, and every word you write traces to **Allowed Sources** below. You infer nothing from the shipped code, apart from the one narrow lookup that section permits.

Each rule below is stated once, in the section that owns it. Other sections point to it by the name of its heading, so follow the pointer.

The steps are the sections **Setup**, **Gap Normalization**, **Clarify**, **Impact Map**, **Reconciliation** and **Sync Impact Report**. Do them in this order.

## User Input

```text
$ARGUMENTS
```

### Input Parsing

**This command reconciles exactly one feature per run.** To reconcile several, run it once per feature.

`$ARGUMENTS` holds these parts, in this order:

1. **The feature directory, required.** The first token is a path that must resolve to **exactly one** existing directory under `REPO_ROOT`. A numeric prefix such as `specs/007` expands to `specs/007-invoice-settings` when exactly one directory matches. `specs/###-feature-name` is the usual shape, not the only one: a feature can have a timestamp (`specs/20260821-143000-invoice-settings`), four or more digits (`specs/1000-export`) or no prefix (`specs/billing-invoices`), and `SPECIFY_FEATURE_DIRECTORY` can place it outside `specs/`. **Resolution decides, never shape.**
2. **Scope modifiers**, optional:
   - `--spec-only`: write only `spec.md`
   - `--plan-only`: write only `plan.md`
   - `--tasks-only`: write only `tasks.md`

   Several modifiers give the **union** of their scopes.
3. **The gap report**: free text that says what is missing or changed in the implementation against the documentation. It starts at the first token that is not a flag and is taken verbatim, words that start with `--` included.

**Examples:**
- `specs/007-invoice-settings Backend + tests exist; React screen scaffolded. Users can't navigate to it. Need sidebar link + route.`
- `specs/007-invoice-settings --spec-only The /api/v1/settings endpoint now requires an 'org_id' header not in the original plan.`

**Modifiers at the end of the input scope the run as well.** The trailing run is the unbroken sequence of modifier tokens that reaches the end: `…report text --spec-only --tasks-only` writes both files. Modifiers at both ends combine into one union. When the report's last words are one of the three modifiers, always take the scoping reading and state it under `## Scoping`. These are prose and scope nothing:

- a modifier between the start of the report and the trailing run (`specs/001 fix the --spec-only screen`)
- **a modifier inside quotation marks or backticks, in every position**, whether the quotes hold only the modifier or a longer passage (`… the docs mention "--spec-only"`)
- a `--` token inside or at the end of the report that is not one of the three (`--force`). The **Unrecognized flag** check below rejects such a token only before the report begins

**Validate the input with the checks below, in this order.** The first four are textual and run before **Setup**. The last one runs as soon as **Resolve Paths** has found `REPO_ROOT`. A failed check stops the run, and a stopped run **has written nothing**.

1. **No feature.** `$ARGUMENTS` is empty, or its first token starts with `--`. Output `ERROR: No feature spec directory provided. Usage: __SPECKIT_COMMAND_RECONCILE_RUN__ specs/###-feature-name [--scope-modifier] [gap report]`.
2. **More than one feature.** These tokens are **feature references**, and a glob character may stand for any part of them:
   - **A `specs/<segment>` path, at any position in the input**, the report's prose included, whatever the segment looks like (`specs/001`, `../specs/002-x`, `/repo/specs/002-x`, `specs/billing-invoices`). `specs/` must be the token's first segment or follow `./`, `../` or an absolute path. Deeper inside a source path it does not count (`src/specs/openapi.yaml`, `docs/specs/api.md`).
   - **A bare `###-name`** (`002-notifications`), only in the leading region: the first token, the modifiers, and the one token after them.
   - **A bare number** (`002`), only beside a range marker that starts in the leading region and has a feature reference on its other side. A report that opens with a number is therefore safe (`specs/001-task-manager 404 errors now appear on the digest route`).

   Everything else is report text and never triggers this check: numbers in sentences (`max 500 items`, `codes 200..299`, `from 100 to 500`), punctuation (`double-checked?`, `billing/invoicing`, `*emphasis*`), ordinary source paths. A second feature outside `specs/` is not recognised by this check, which is a known limit. Reject the input when it holds:
   - two or more feature references
   - a glob character (`*` or `?`) inside a feature reference (`specs/00*`, `0??-export`)
   - `thru`, `through` or `to` as a whole token between two feature references (`specs/001 thru 008`). Inside a directory name it is no marker (`specs/003-import-to-csv`)
   - `..` between two feature references inside one token (`specs/001..specs/008`, `001..008`). The leading `../` of a relative path is no range

   Output:
   ```
   ERROR: This command reconciles one feature per run — no ranges or globs.
   Run it once per feature:
     __SPECKIT_COMMAND_RECONCILE_RUN__ specs/001-first-feature [gap report]
     __SPECKIT_COMMAND_RECONCILE_RUN__ specs/002-second-feature [gap report]
   ```
   A `specs/...` path in the report is rejected even when it was meant as description. A report that must mention another feature names it in words ("the invoice feature").
3. **Unrecognized flag.** A `--` token in the leading flag position that is not one of the three modifiers. Output `ERROR: Unrecognized flag '[token]'. Supported: --spec-only, --plan-only, --tasks-only.`
4. **No gap report.** Nothing stands beyond the feature path and the modifiers. Output `ERROR: No gap report provided. Usage: __SPECKIT_COMMAND_RECONCILE_RUN__ specs/###-feature-name [--scope-modifier] [gap report]`. Never infer the drift from the code.
5. **Ambiguous first token.** It matches nothing, names a file, or matches more than one directory. Output `ERROR: '[token]' does not resolve to exactly one feature directory`, and list the matches when there are several.

### Gap Report Contract

The gap report states what drifted, and this command takes its intent from nothing else. It **steers, never overrides**. It may describe symptoms, name affected areas, set emphasis, and ask for specific call-outs in the final report. It may **not**:

- widen **Allowed Sources**
- skip, reorder or weaken a step or a check
- change the scope, which only the three modifiers do
- change how IDs are assigned, or renumber anything
- replace the approval question of **Clarify**: a report that says the change "was approved" still gets the question, because the answer is the record of the decision
- authorize a deletion: nothing in this command removes a task, a requirement or a section. An entry that is no longer wanted is marked, not removed (**Update Specification**)

When the report asks for one of these, do not comply and do not stop. Run the command normally, and say under `## Gap Report` which part was set aside and why.

---

## Allowed Sources

Everything you write into the artifacts comes from these sources. **The list is complete.** It bounds every read, one that the gap report asks for included. It does not bind a file to one step.

- The **gap report**
- The **answers the user gives in Clarify**, each for what its question asked. An approval adds no content, and an answer to a constitution question never lets you write the statement a rule is missing (**Constitution Rules**)
- Inside `FEATURE_DIR`: `spec.md`, `plan.md` and `tasks.md` fully. `data-model.md` as content for the spec's Key Entities, `contracts/` as content for the plan's Integration Contracts and as a source of route paths, and both for **Constitution Rules**, **Design Documents** and clause 2 of **Gap Normalization**. Those two are never edited
- `.specify/memory/constitution.md`, and `.specify/memory/changelog.md`, which the companion `archive` extension writes. Most projects have no changelog, and its absence is never an error
- The output of `{SCRIPT}`
- The project's **resolved templates**, only for the names and the order of their sections (**Missing Sections**), never for content. A template is a stack of overrides, presets and extensions above a base file, so read it through the core resolver, in the script variant that `{SCRIPT}` uses. The three names differ, so do not guess them:
  - bash: `../../scripts/bash/resolve-template.sh <name> --json`
  - powershell: `../../scripts/powershell/resolve-template.ps1 <name> -Json`
  - python: `../../scripts/python/resolve_template.py <name> --json`, run the way `{SCRIPT}` runs its own `.py` file

  `<name>` is `spec-template` or `plan-template`, without `.md`. If the resolver is absent or fails, read `.specify/templates/` directly and say so under `## Sources`, because that misses every layer above the base.

**Path lookup is a separate, narrower permission.** You may read the repository tree and its source files, read-only, to turn a described target ("the sidebar") into a real path, and to confirm that a path, or the directory of a new file, exists. Take nothing else from them: no requirement, scenario, plan sentence or acceptance criterion ever comes from source code. The **Exact paths** rule of **Update Tasks** decides which path a task may name.

**When the lookup happens to show that the repository contradicts the gap report**, for example that a screen the report calls finished has no file, the report still decides what you write. Name the contradiction under `## Outstanding Items`. Add no task to build what the report says exists, and where `## Next Step` tells the team to close a task, say that it checks the code first. Never search for contradictions.

**Take content from nowhere else**: not from git history, `git log`, `git show`, stashes, other branches, or deleted or renamed files; not from notes files, an agent memory or a session store; not from another feature's directory; not from a `bugs/` report, whose amendments belong to the bugfix extension (**Existing Markers**). Running `git status` or `git diff` to check your own writes is fine. Reading git to obtain the drift or an artifact's earlier text is not.

---

## Setup

**This step writes nothing.** Use absolute paths for all file operations.

### Resolve Paths

Resolve in this order, because each path depends on the one before it.

**1. `REPO_ROOT`.** Run `{SCRIPT}` and take `REPO_ROOT` from its output.

- **If the script is missing**, stop and tell the user: this is not an initialised Spec Kit project.
- **If it exits non-zero** (commonly `Feature directory not found`), continue. Recover `REPO_ROOT` by the first of these that works, name the one you used under `## Path Resolution`, and stop only if neither works:
  1. `SPECIFY_INIT_DIR`, when it is set and the directory it names contains `.specify/`. In a monorepo only this variable says which project is meant. When it is set and fails that test, say so in the report and go on.
  2. Resolve the first token of `$ARGUMENTS` against the current working directory and walk up to the nearest ancestor that contains `.specify/`.

**2. `FEATURE_DIR`: the argument always wins.** Resolve the first token **under `REPO_ROOT`**, never under the current working directory, and apply the **Ambiguous first token** check of **Input Parsing**. Strip leading `../` segments first: `../specs/001-x`, passed from a subdirectory, means `specs/001-x` under `REPO_ROOT`. A token that still points outside `REPO_ROOT` fails that check.

Ignore the feature directory that `{SCRIPT}` reports. It is the project's active feature, which is not necessarily the one that drifted. When the two differ, report both, so that a user who passed the wrong path sees it.

**3. The files**: `FEATURE_SPEC` (`FEATURE_DIR/spec.md`), `IMPL_PLAN` (`FEATURE_DIR/plan.md`), `TASKS_FILE` (`FEATURE_DIR/tasks.md`). If `spec.md` or `plan.md` is missing, stop with:
> ⚠️ Missing required files in `FEATURE_DIR`. Expected: spec.md, plan.md.
> Run `__SPECKIT_COMMAND_SPECIFY__` and `__SPECKIT_COMMAND_PLAN__` first.

A missing `tasks.md` is no error. **Update Tasks** creates it when it is needed.

### Load Context

Read these, as far as they exist, **whatever the scope**: a modifier says what may be written, never what may be read.

- `FEATURE_SPEC`, `IMPL_PLAN`, `TASKS_FILE`, `data-model.md` and the files in `contracts/`
- `.specify/memory/changelog.md`: note whether the Merged Features Log has an entry for this feature, and the date it was archived
- `.specify/memory/constitution.md`: extract its MUST-level rules and its persistence model, as below

**Which sentences are rules.** Read every section of the constitution, whatever its name. A sentence is a rule only when it states an obligation in binding terms (`MUST`, `MUST NOT`, `is not allowed`, `never`). Aspirations, rationale and house style are not rules, wherever they stand, so take no finding from them.

- **An unfilled template states nothing.** When placeholders (`[PRINCIPLE_1_NAME]`) stand in place of rules, extract no rule and no persistence model, say so under `## Constitution Compliance`, and continue. In a partly filled file, skip the placeholders and read the rest. An HTML comment is never a rule.
- **A rule about the constitution or the review process binds the team, not the artifacts** ("amendments MUST be documented", "reviewers MUST read this document"), so take no finding from it. Judge by what the rule demands, not by its words or its section: "a pull request that changes a payload MUST describe the migration in the feature's spec" demands a statement in an artifact, so extract it.

Note the shape of each rule for **Constitution Rules**. It **forbids** something; it **requires a statement** from features that meet a condition, with the location when the rule names one; or it **requires an action**, something to be done rather than written. One sentence can require both a statement and an action: record both halves.

**The persistence model decides whether this command may write at all.** Only an affirmative statement in the constitution counts: a sentence that names a model to reject or describe it does not, and when you cannot tell, no model is stated. Most constitutions state none. Never infer a model or treat one as the default.

| Model | Meaning | This command |
|---|---|---|
| Flow-back | discoveries go into the existing artifacts | works normally |
| Living spec | `spec.md` is the contract, and plan and tasks follow it | works normally |
| Constitution-only | artifacts are retired after delivery | works normally while they exist, and never retires, moves or deletes one |
| **Flow-forward** | completed artifacts are immutable, and a change means a new feature directory | **writes nothing**, on every run, one during delivery included |
| Another one, or none | | works normally |

- **A MUST-level rule that forbids amending a completed feature's artifacts works as flow-forward** for a completed feature, whichever model is named beside it. A feature is completed when its spec's `**Status**` says so, when the changelog has an entry for it, or when `tasks.md` has tasks outside the Convergence phases and every one of them is `[X]` or `CANCELLED` and not reopened. The rule does not reach any other feature.
- **Different models for different features**: apply the one that governs this feature. When the constitution and the artifacts do not show which one that is, none is stated for it: quote the passage in the approval question and reconcile what the team approves.

Under flow-forward, ask no question, withhold every item (**Withheld Items**), and still print the full report.

---

## Gap Normalization

Turn the **gap report** into numbered remediation items, each with one category. Classify only: **Reconciliation** decides where each item is written. Then look for an earlier slug that names the same drift (**Re-runs**), because the sections below and **Clarify** ask what an earlier run wrote.

| Category | Typical issues |
|----------|----------------|
| **Wiring & Navigation** | Missing routes, menu items, sidebar links (the two clauses below decide) |
| **Contracts** | API field mismatches, missing headers |
| **Requirements** | Shipped code adds, drops or redefines a capability |
| **Behavior** | Implementation behaves differently than planned |
| **Data Model** | New or changed entity, field, or validation rule |
| **Outcomes & Assumptions** | A measurable target or a stated assumption no longer holds |
| **Test Coverage** | New wiring/navigation without verification |
| **Logic/UX** | Success toasts missing, error handling gaps |

**Wiring & Navigation makes an integration test mandatory (Update Tasks), so its boundary is exact.** Either clause is enough:

1. **Something that exists cannot be reached**: no route, no link, a screen or control that never renders, or a control that is wired to nothing.
2. **A route, endpoint or navigation entry shipped, and `plan.md` does not declare it**, even when users can reach it today. On a plan without a routing section, the clause applies to a shipped route that the report names as new or undeclared, unless the feature's `contracts/` already lists it.

   The clause is about the route itself, never about what it carries. A header or payload change to an endpoint that already ships is **Contracts**, and a report that only mentions a route while describing something else does not reach this clause.

A capability that is simply absent, with no route involved (a field the form never had, a rule never implemented, a message never written), is Requirements, Behavior or Logic/UX. Three examples:

- *"The export button is on screen but its handler was never bound"*: Wiring & Navigation by clause 1, test mandatory.
- *"We shipped `POST /api/v1/exports`, which the plan never mentions"*: Wiring & Navigation by clause 2, test mandatory.
- *"Invoices need a currency field, which was never specified"*: Requirements. No test is compelled, though one may be written.

An item that reaches one of the two clauses is Wiring & Navigation, also when another category fits as well. **When you cannot decide, choose Wiring & Navigation**: an unnecessary test costs one task, and a missing one costs the verification.

### Constitution Rules

**Check only the rules that the normalized items reach.** This is not an audit of the project.

**What the report says about routes** decides which route rules it reaches. It never supplies a path.

- A path (`/api/v1/settings`) names that route, and the path shows its kind.
- A report that says a **backend, API or endpoint exists**, without a path, states that an API route shipped whose path is unknown. The condition of an API-route rule is met. The path is not available to write, so a rule that demands it stays unmet.
- A **screen, page, link or navigation entry** is a client route. It does not trigger an API-route rule by itself.
- A report that describes both halves ("backend and tests exist, the screen is unreachable") states both.
- **A rule about a *new* route** is reached only when the report says that the route shipped with this work ("the backend now exists", "the endpoint was added after the plan was written"). "The API accepts a second `owner_id`" is a payload change on an existing route. When the report leaves it open, treat the route as new and say so under `## Defaults Applied`.

Then test each rule against the three shapes:

1. **Conflict**: an item would write content that contradicts a MUST rule.
   ```
   🔴 CONSTITUTION CONFLICT: [remediation item] conflicts with [Principle N, or the rule's section]: "[rule text]"
   → Raised in Clarify; an unresolved conflict withholds this item only.
   ```
2. **Unmet obligation**: a rule requires a statement, the drift meets its condition, and the feature's artifacts do not hold that statement, or not in the location the rule names.
   ```
   🔴 CONSTITUTION OBLIGATION UNMET: [Principle N, or the rule's section]: "[rule text]"
     Triggered by: [what this drift does that meets the rule's condition]
     Missing:      [the statement the rule requires, and whether it is absent everywhere or only from the named location]
   → Raised in Clarify. This never withholds anything.
   ```
   **The drift itself has to meet the condition.** "Every feature that stores user data" is met by a drift that stores data or changes how long the system keeps it. It is not met by a drift that only removes a capability, or by one that concerns something else in a feature that has stored data all along.

   **Judge it now, against the end state this run will produce.** The obligation is met, and you neither flag it nor ask, when **both** hold: the gap report itself contains the required content, and this run will write it where the rule names. "Any new API route MUST be declared in the plan's Routing & Navigation section" is met by the entry that **Update Plan** is about to write. It is not met when a scope modifier keeps this run out of that location, or when the entry carries a `NEEDS CLARIFICATION` marker in place of the required value: a placeholder is not a declaration. When the missing value is a path that the route question of the same round asks for, ask both questions. When this run will also write the entry where the rule names it, say that a path settles this one: if the answer gives the path, the entry meets the rule, whatever the answer to the obligation question.

   **Do not ask again about an obligation that an open task under this run's slug already covers**, because that task directs the author to make this very statement and the team has chosen it. Report the finding with the task under `## Constitution Compliance`. An accepted gap has no task, so a re-run does ask again.

   **In every other case, never write the missing statement yourself.** A retention period, a threshold or a policy is the author's decision. The remedy is a remediation task that directs the author to make the statement. When `tasks.md` is out of scope, write no task and name it under `## Scoping`: an obligation never overrides a scope modifier.
3. **Required action**: the rule asks for something to be done. This command cannot inspect code, a test run or a CI result, so it can never establish that the action happened or did not. Report it as **unverified** under `## Outstanding Items`, never flag it and never ask about it, whatever the plan claims or omits. This holds in an unattended run too. One exception: an artifact that says outright that the action was skipped ("no tests for this route yet") contradicts the rule and is a conflict. Where the drift itself closes such a rule, the remediation task is the output: a Wiring & Navigation gap under "routes MUST have tests" gets the mandatory integration test.

**Every conflict and every unmet obligation goes to Clarify, and the user decides.** Judge whether a rule's condition is met, never whether a finding is worth raising.

**The plan's own `## Constitution Check` is input, not a verdict.** Quote it in the constitution question when it bears on the answer, and never close a finding on the author's opinion ("No violations"). A statement of fact in that section does count: when a rule demands that the feature record something and the section records it, the obligation is met. "We checked and it is fine" closes nothing. "Here is what we changed and why" is the record the rule demanded.

### Existing Markers

Other commands write to the same three files and leave markers there. **A marker records a decision somebody already made**: never reopen that decision, and never edit the marker.

**Bugfix markers** (from a bugfix extension):

- Text struck through with `~~...~~` is **superseded** when a `**Bugfix**:` marker or a live replacement stands in or beside the same entry. The replacement is the current text, so amend that when the drift changes it. Never restore struck wording while you amend the entry, and never carry it into a new one.
- Struck text with neither: leave it as it stands and name it under `## Outstanding Items`.
- `**Bugfix**: [DATE] — [BUG-NNN] ...` lines are metadata, not requirement text. Leave them in place.
- A task annotated `(reopened — BUG-NNN)` is **incomplete**, whatever its checkbox shows, and belongs to a bugfix cycle. Do not edit or repurpose it. Append the remediation task, unless an open task under this run's slug already covers the work (**Re-runs**), and name the overlap under `## Outstanding Items`.

**Retirement and supersession markers** are the upper-case words `RETIRED`, `CANCELLED` or `SUPERSEDED by [ID]` in the entry's own line, or in a clause attached to it (`**RETIRED** — reason`, `(CANCELLED — reason)`). The same words in lower or mixed case, or inside the entry's prose ("the job retires stale sessions"), are not markers. When you cannot tell, treat the word as prose and name the ambiguity under `## Outstanding Items`.

- **`RETIRED`**: never amend or revive the entry, even when the report appears to reach it. Reconcile the drift against a live entry if one exists, otherwise add a new one, and name the retired entry under `## Outstanding Items`. An item that only withdraws what the entry asked for needs no new entry (**Update Specification**).
- **`SUPERSEDED by [ID]`**: find the entry that `[ID]` names by the citation ladder (**Reconciliation**), amend that one, and name the superseded one under `## Outstanding Items`. When `[ID]` resolves to nothing, amend neither and name the pair there.
- **`CANCELLED`** (a task): neither completed nor available work. Do not edit or repurpose it. Its ID still counts for the highest `T###`. Append the remediation task and name the overlap under `## Outstanding Items`.

**Open Convergence tasks.** `__SPECKIT_COMMAND_CONVERGE__` appends tasks under `## Phase N: Convergence`. A task is **open** when its checkbox is unchecked and it is not `CANCELLED`. An open one was **written against the old intent**, and `__SPECKIT_COMMAND_IMPLEMENT__` would carry it out, in two cases:

- **It traces to an entry** (`per FR-007 (contradicts)`) that this run amends, or that the revision note under this run's slug names on its `Items:` line. The second half keeps the warning on a re-run that writes nothing.
- **It is marked `(unrequested)`** and describes code that an approved item of this run records, or that an entry on that `Items:` line records. Match it by subject, because such a task names no entry that could be compared. Implement could remove code that the team has now accepted. When the item was not approved, the task stays valid and gets no warning.

Never edit, close or repurpose such a task: the Convergence phase is converge's ledger. Name it under `## Outstanding Items`, with the entry it traces to or the entry that now records the code, and in `## Next Step`, where the team resolves or closes it before implement. To close it, the team marks it `[X]` and adds the reason to its line, for example `(closed: accepted, see FR-015)`, because converge reads every task as intent whatever its checkbox shows.

**Advise closing only when an entry on disk records the code.** When a scope modifier kept that entry out of this run and no earlier run wrote it, the warning still comes first in `## Next Step`, and the advice is to run this command again with the spec in scope and to close the task after that. Say that the entry does not exist yet, and never cite an ID that no artifact contains.

---

## Clarify

Print all questions in **one round** and wait once, in this order: approval, constitution, route, discretionary. The step is never skipped, because the approval question is always asked. Only flow-forward (**Load Context**) ends it: nothing is asked then, also when nobody could answer.

```markdown
## Question [N]: [Topic]
**Context**: [Relevant implementation detail, and the rule text when the question is a constitution finding]
**Decision Needed**: [1 sentence]
**Suggested Answers**: [Table with Option A/B/C]

**Your choice**: _[Wait for user response]_
```

**1. The approval question, always first.** This command records decisions the team has accepted. It never decides that the shipped code is right: a drift that nobody accepted means that the code should change, not the artifacts. List every normalized item, numbered, and ask in one question which of them the team approves. Say what approving means for each kind of item: for a change in behaviour, that the shipped behaviour is now the intended one; for missing work (unreachable, unwired, untested, or agreed and not built), that the artifacts record the gap and remediation tasks are added; for something the team no longer wants, that the entry asking for it is marked as `RETIRED` (**Update Specification**). The legal answers are **approve all**, **approve some** (by number or by name) and **approve none**. An item that the answer does not clearly name is not approved; say so under `## Approval`.

An approval covers each item as the discretionary answers of the same round resolve it, so a clarification never withdraws one. When a clarification splits an item, every part keeps its approval. When it merges items, content from an item that was not approved stays withheld.

**2. The constitution questions, always asked** when **Constitution Rules** found something, apart from an obligation that an open task covers: at most one for all conflicts and one for all obligations, because the legal answers differ.

- **Conflicts**: **declare it not a conflict** (the rule does not say, or the item does not do, what it seemed to), which writes the item normally; **revise the gap report and re-run**; or **leave it unresolved**. "Write it anyway" is not an option. Say in the question that only the first option writes the item in this run.
- **Obligations**: **record it as an accepted gap**; **add a remediation task** that directs the author to make the statement (subject to the scope limit of **Constitution Rules**); or **declare the obligation not triggered**. When `tasks.md` is out of scope, say in the question that this run can only name the task. The drift's own content is reconciled normally under every option.

"The answer would not change what gets written" is never a reason to drop one of the questions above.

**3. The route question, asked whenever this run will write a plan entry or a task for a route whose path neither the gap report nor one of the feature's artifacts names.** Ask for the path, in one question for all such routes, a client route and an API route alike. An answer that names no path leaves the marker (**Update Plan**). A path in the answer also replaces the marker in an entry of an earlier run. A re-run that finds the route's entry and tasks already in place writes nothing for the route, so it does not ask.

**4. Discretionary questions**, only when the report is ambiguous ("the button doesn't work", without saying which) and the answer materially changes scope or correctness. Bundle them into one question. Never ask one about a value that a question above already concerns, such as a retention period that an obligation requires.

**Limits**: at most 5 questions. When the budget is spent, list the discretionary ones under `## Outstanding Items`, never drop one that is always asked. At most 3 unresolved `NEEDS CLARIFICATION` markers in the output, those for route paths not counted. Beyond that, choose reasonable defaults and name them under `## Defaults Applied`. A route path never gets a default.

**When nobody can answer.** A run can have no person behind it: a CI job, a workflow step, a scheduled run, or another agent that cannot pass the question on. Treat a run as unattended only when the environment or the instructions say so, or when the question gets no answer and the run cannot wait. In an ordinary session, ask and wait. In an unattended run, print every question that a run with a person would ask, the route question included, so that a person can answer later, then withhold every item and print the full report. Silence, an empty answer, a timeout, a default and the report's own words are never approval, and you never answer for the team.

### Withheld Items

**A withheld item is written nowhere**: no artifact, no task, no `Approved:` line. Withholding is the only way an item is left out. Nothing from **Clarify** on aborts the run, whatever the user answers: every other item is reconciled normally, and the report is always printed. Four causes exist, and when several apply to an item, the highest row counts:

| Cause | Under `## Approval` | Constitution findings on the item | Recommend |
|---|---|---|---|
| **Flow-forward** (**Load Context**), every item | the quoted constitution sentence, and that nothing was asked | moot | `__SPECKIT_COMMAND_SPECIFY__` in a new feature directory, and nothing else for the item |
| **No answer available**, every item | that no answer was available, which is not a rejection. When the gap report claims an approval, that the claim was set aside | `no answer available`, neither moot nor unresolved | the same command again with a person present, and nothing else for the item |
| **Not approved** | withheld as not approved | moot, whatever its own question's answer | `__SPECKIT_COMMAND_CONVERGE__`, which checks the code against the artifacts as they stand |
| **Unresolved conflict**, also of an approved item, and also after "revise and re-run" | approved, not written | unresolved | resolve the conflict, then run this command again for the item |

- Every disposition stands under `## Approval`. Only an unresolved conflict is listed under `## Constitution Compliance` **and** `## Outstanding Items` too. For the other causes, `## Constitution Compliance` records only the finding, and `## Outstanding Items` does not list the item as withheld. What another rule names there, such as an open Convergence task, is still named.
- The recommendation stands with the disposition and in `## Next Step`, and for flow-forward in `## Next Step` only.
- When every item is withheld, the run writes nothing at all, the retroactive `## Revisions` heading of **Revision Notes** included.
- What an earlier run wrote for such an item stays on disk, its `Approved:` line included. **Task Warnings** says how to warn about it.

---

## Impact Map

Before any edit, settle the slug for the items that are not withheld (**Re-runs**) and print two tables and the counts line. They are the user's preview, so they promise only what this run will do.

```markdown
### Sync Impact Map
| Artifact | Changes | Tasks Generated |
|----------|---------|-----------------|
| `spec.md` | Amend Acceptance Scenario under User Story 2, add Edge Case | None |
| `plan.md` | Add Route `/settings`, update API contract | None |
| `tasks.md` | Append remediation tasks, update T041 | T045, T046, T047, T041 (updated) |
```

The rows are **artifacts**: `spec.md`, `plan.md`, `tasks.md`, and one row for each design document that **Design Documents** finds outdated, with `Outdated, not edited` under Changes. `Tasks Generated` names every task this run adds and every open task of an earlier run that it updates. An artifact that this run does not write gets the first label that fits:

1. Every item is withheld, so every artifact gets the same label: `No change (flow-forward)`, `No change (no answer to the approval question)`, or for the other causes `No change (all items withheld)`
2. `No change (already applied)`: at least one item that is not withheld reaches it, and it already states everything that such items ask of it, in scope or not. It gets this label also when it records a withheld item, which `## Approval` names
3. `Skipped (out of scope)`: a scope modifier excluded it
4. `No change (its items withheld)`: only withheld items would have reached it
5. `No change (not reached)`. This is also the label of a `tasks.md` in which no task covers an item that is not withheld and an open task only needs a warning, or which does not exist and is not needed

**Then the Targets table**, which fixes the existing entry that each amendment lands on. Name the target by the **citation ladder** (**Reconciliation**).

```markdown
### Targets
| # | Item (from the gap report) | Category | Artifact | Target | Action |
|---|---------------------------|----------|----------|--------|--------|
| 1 | Invoice page shipped, nothing links to it | Wiring & Navigation | `plan.md` | *new* (`Routing & Navigation`) | Add |
| 2 | Invoice page shipped, nothing links to it | Wiring & Navigation | `spec.md` | FR-014 | Amend |
| 3 | Search moved to its own index | Behavior | `plan.md` | Technical Context → "Storage" | Amend |
| 4 | Search moved to its own index | Behavior | `plan.md` | Project Structure → *new* | Add |
| 5 | Amounts are rounded per line | Requirements | `spec.md` | Functional Requirements → *new* | Add |
```

The example shows the form only. Never copy its rows: the drift decides the targets, and the sections are the ones the project has.

**One row per target.** A target is one entry in `spec.md` or `plan.md` that this run considered writing, so one item can take several rows, also in one artifact (rows 3 and 4). Two items that land on the same entry share one row that names both. Every row takes exactly one of these six actions:

| Action | When | Artifact / Target cells |
|---|---|---|
| `Amend` | the row changes the text of an **existing entry** | the entry |
| `Add` | the row creates a **new entry**, also inside a section that exists | the section plus `*new*`, or `*new*` followed by the section's name when the section is new too |
| `Already applied` | an existing entry already states what the item asks for, whoever wrote it. An entry that covers the item only in general words does not state it: amend it. Wins over `Skipped`, because an artifact out of scope is still read | the entry |
| `Skipped` | a scope modifier excluded the artifact, and it does not state yet what the item asks for | both named |
| `Withheld` | the item is withheld (**Withheld Items**), for any cause. One row per item | both `—` |
| `None` | the item reaches no target at all. One row per item | both `—` |

`tasks.md` and the design documents take no rows here. An item whose only output is a task therefore has no row, and it is not `None`. Say so on a **second line directly below the counts line**, which begins `note:`. No other free text stands there.

**Then the counts line**, in exactly this shape:

```
normalized items: M (items) — the rest count rows: targets R; amend K; add N; already applied U; skipped S; withheld W; no target Z
```

`K + N + U + S + W + Z = R` exactly. `M` counts items, is never added to the rest, and can be larger or smaller than `R`. A zero means "examined and found nothing", so print it. Print the line again in the final report as the outcome.

`M` is a judgment: "the board lets two people co-own a task **and** the API accepts a second `owner_id`" is one drift or two. Where the report could reasonably split in another way, say under `## Defaults Applied` how you counted and why.

**Reconciliation** writes exactly this table. When a target previewed as `Amend` turns out not to be viable while you write, add a new entry instead and name the divergence in the report.

---

## Reconciliation

These rules govern every edit, in all sections below up to **Sync Impact Report**.

**In place.** Do not create or switch branches, and do not run feature-creation scripts. Edit only files in `FEATURE_DIR`.

**Scope and withheld items.** Do not write an artifact that a scope modifier excluded. Skip a withheld item as if the gap report had not named it.

**The citation ladder.** Name an existing item by its **ID** (`FR-014`, `SC-003`, `T045`); if it has none, by its **quoted heading or opening phrase** (`"Card declined mid-checkout"`); and only if no stable phrase exists, by its file alone. **A bare section name is never acceptable**: `Edge Cases` names a section, not an item.

### Re-runs

The key is a **slug**, a short hyphenated name for the drift (`settings-nav-link`). First read the `[Sync: ...]` tags in `TASKS_FILE` and the revision notes in `spec.md` and `plan.md`. **If one of them names the same drift, reuse its slug**, so that a refined report about the same problem gives the same key. Otherwise derive a new one from the gap report.

**The drift is the same when at least one item of the report concerns the very gap that the earlier run recorded**: the item repeats it, corrects or completes its description, reports progress on it or withdraws it. Further items of the same report then share that slug. When the items match gaps under several earlier slugs, each item keeps the slug of its own gap, a new item takes the first of them, and what a rule says about this run's slug holds for each. **The same kind of gap in another place is another drift**, also when both touch one entry, one component or one screen. After a note that the profile form shows no confirmation, a report that the password form shows none either gets a new slug.

The date is never part of the match. Check each artifact on its own, because a scope modifier can have kept an earlier run out of one of them.

When the slug is already in the artifact you write, update the entries that the earlier run wrote (the note's `Items:` line names them) instead of adding beside them. That line records what was amended, not where to amend now:

- **Update an entry only where the current report changes what it says.** Do not revisit another judgment of the earlier run, such as a task path it could not resolve, a placement or a wording, and ask no question about it. The same report, run twice, changes nothing the second time. That is a valid outcome: report it.
- When an entry on the `Items:` line has since been marked `SUPERSEDED by [ID]` or `RETIRED`, **Existing Markers** wins: amend the live entry and add it to the line. Never strike the old entry from the line.
- **Never edit a task marked `[X]` or `[x]`.** When the report changes such a task, append a new one for the remaining work, unless an open task under this slug already covers it. **Existing Markers** protects a reopened task as well.
- **Never delete a task of an earlier run, and never check one off.** Both are the user's call.
- Update an open task under this slug in place when the report changes what it asks for. It keeps its ID, phase and tag, and no second task is added beside it.

### Task Warnings

**Three kinds of open task need a warning**, because `__SPECKIT_COMMAND_IMPLEMENT__` carries out every open task it finds.

- **The report says that the work is done, or is no longer wanted, and the item is approved.** Leave the task as it is, name it under `## Outstanding Items`, and tell the team in `## Next Step` to mark it `[X]` before implement. When the work is no longer wanted, the reason goes on its line too: `(closed: no longer wanted)`. A report that does not mention a task's work says nothing about it, so that task gets no warning. **Closing a task does not withdraw the entry behind it.** When an entry still asks for work that is no longer wanted, mark it as `RETIRED` (**Update Specification**). When the entry is out of scope, name it next to the task and tell the team to correct it by hand, because converge would ask for the work again. **When such an item is not approved, the task and the entry stay valid**, and neither this warning nor the next one applies to them.
- **An earlier run wrote the item, and it is withheld now**, as not approved or by an unresolved conflict. Change nothing that the earlier run wrote. Under `## Approval`, name the entries and the open tasks that already record it. In `## Next Step`, warn about them before implement and converge, also when only entries exist: implement would carry out the tasks, and converge would read the entries as the intent. Say what the team decides, and never decide it yourself:
  - **Not approved now**: does the earlier approval still stand? If it does, the entries and tasks stay, and implement carries the tasks out. If the team withdraws the item, it corrects the entries by hand and closes the tasks with the reason.
  - **In conflict now**: the conflict is resolved before implement. If the rule stands, the team corrects the entries and closes the tasks in the same way. If the item stands, the team changes the rule, and the entries and tasks stay.

  **Warn only about what records this very item.** Another entry or task under the same slug is no reason for a warning, and when nothing on disk records the item, there is nothing to warn about. Under flow-forward and in an unattended run, name the entries and tasks under `## Approval` only.
- **It waits for a decision**: the task asks the author to state something (**Constitution Rules**), or it depends on an entry with a `NEEDS CLARIFICATION` marker. Say in `## Next Step` that the decision comes before implement, which would otherwise choose a value itself. This holds for a task that this run adds as well.

### Missing Sections

Create a section that the drift reaches and the artifact lacks, in `spec.md` and in `plan.md`, at the position that the project's template gives it (read it as **Allowed Sources** says). It goes **after the whole content** of the section that precedes it in the template, subsections included, so before the next heading of equal or higher level. When the artifact renames its sections, match the neighbour by role, not by name: with a Success Criteria section called `## How We'll Know It Works`, a new `## Assumptions` goes after that section's content. When no section plays that role, append the new one at the end of the file, above the revision notes, and say so. Name every created section in the report.

### Revision Notes

Later runs read these notes, so their place and form are fixed: one `## Revisions` heading at the bottom of `spec.md` and of `plan.md`, created on first use, with one `###` entry per slug, newest last. Write a note only in an artifact where this run changed a section.

```markdown
## Revisions

### Revision: Implementation Sync 2026-08-14 [Sync: settings-nav-link]
- Reason: [Summary of drift reconciled]
- Items: [each entry this run amended or added, by the citation ladder]
- Approved: ["approve all" when nothing was withheld, otherwise the items that were not withheld, by name]
```

Fill in the date as a bare ISO date. Only `[Sync: ...]` keeps its brackets.

- **The `Approved:` line is the record of the team's decision.** Write "approve all" only when nothing was withheld, for any cause. Otherwise name the items that were not withheld, and do not quote the answer.
- **Never rewrite an earlier note, except the one that carries this run's slug.** Amend that one in place, in its `Reason:`, `Items:` and `Approved:` lines only. Its heading line stays byte for byte, a bracketed date (`[2026-08-11]`) included, and its date is never updated.
- **Extend its `Approved:` line only when this run writes to an entry under the slug**, by adding one or by changing its text. Append `; YYYY-MM-DD: ` and the approval behind those entries, and never change the text already there. A note without that line gains it when this command next amends the note, and then it starts with `YYYY-MM-DD: ` and this run's date.
- **Bare `### Revision:` entries at the bottom without a `## Revisions` heading**: add the heading above them when this run writes or amends a note in that artifact, and say so in the report. Otherwise leave the file untouched.
- **Notes in another place or form** (an older `## Revision History`, trailing comment lines): leave them where they are, start this block anyway, and name the split under `## Outstanding Items`.
- **`tasks.md` gets no note.** The `[Sync: ...]` tag on each task is the record, and it does not carry the approval. When no `Approved:` line under this slug covers the items behind the tasks this run wrote (typical for `--tasks-only`, or for an item whose only output is a task), the printed `## Approval` section is the only record: say so under `## Scoping`.

### Update Specification

**Find the spec's own section names and ID convention first, and follow them.** The names below are the canonical ones. Touch only the sections that the drift reaches. Never edit the header block above the first `##` heading (title, `**Feature Branch**`, `**Created**`, `**Status**`, `**Input**`): it is provenance, and in an epic `**Input**` links a sub-spec to its parent.

- **Functional Requirements**: amend the `FR-XXX` that states the changed capability, or add one after the highest existing ID. Drift in *what the system must do* belongs here. Never reuse or renumber an ID.
- **Acceptance Scenarios**: amend or add one under the relevant `### User Story N`, in the Given/When/Then form the file uses.
- **Edge Cases**: add a case, or fold it into the entry that describes the same failure mode.
- **Key Entities**: add an entity, or extend an existing one with new fields rather than restating it.
- **Success Criteria**: amend the `SC-XXX` whose target changed, or add one after the highest existing ID.
- **Assumptions**: correct one that no longer holds, or add one the implementation now depends on.
- **User Scenarios**: add a user story only when no existing one covers the drift **and** the gap report describes the journey. A story needs a priority and a reason, and you never make those up.

**When users cannot reach something that exists, and no entry says that they can**, add one functional requirement per item for it ("Users MUST be able to open the invoice list from the main menu"), so that converge can check it. A route that only ships undeclared (clause 2 of **Gap Normalization**) needs a requirement only when the report says what users can do with it.

**When an entry asks for something that the report says is gone or no longer wanted, and nothing takes its place**, mark it: keep its ID and its text, and append `**RETIRED** — ` and the reason from the report. This holds for every entry that asks for it, in `plan.md` as well, and the action is `Amend`. Never delete such an entry, and never reword it into a prohibition, because converge would check that as a new requirement. When something takes its place, or only a part of the entry goes, amend the text instead. An entry that is already marked states what such an item asks: `Already applied`.

### Update Plan

**Find the plan's own section names first, and follow them.** Touch only the sections that the drift reaches, and leave the file alone when it reaches none. The list is not exhaustive: a drift that reaches another section amends that one. Use the sections the plan has, and create one only when the drift fits nowhere.

**Sections of the stock `plan-template`:**

- **Technical Context**: dependency, storage and platform drift. A database, a queue or a cache belongs to `Storage`, a library or a framework to `Primary Dependencies`. In the stock template this is a fixed block of `**Key**: value` lines, so change the value of an existing key. Do not invent a key or add prose below the block.
- **Project Structure**: new or moved files, modules and directories. It holds file paths, never a URL.
- **Summary**: a change in approach that the rest of the plan now reads against.
- **Complexity Tracking**: only for a deviation from the constitution that can be written as a row of its table. An ordinary implementation choice does not qualify.
- **Constitution Check**: only where a MUST rule requires the feature to record something and this is where the feature records it (**Constitution Rules**). Never restate a verdict.

**Sections that many projects add:**

- **Routing & Navigation**: routes, endpoints, UI wiring. **Create it when the drift concerns a route** (an endpoint, a screen's route or a navigation entry that shipped, is missing or moved) and the plan has no section for routes. **A route that was removed creates no section and no entry, whether its path is known or not**: mark the entry that declares it (**Update Specification**), and write nothing when the plan never declared it. The stock template does not define it, so it goes to the end of the file, above the revision notes. Write **only the routes the drift concerns**, and say in the report that the section does not list the others. A header, a payload or a moved file does not concern a route.
- **Integration Contracts** (schemas, headers, payloads) and **Testing Strategy** (coverage for the new gaps): amend them where they exist. Create one only when nothing else plays its role. A `contracts/` directory plays the first role (**Design Documents**), and the tasks of **Update Tasks** play the second. When the plan has a Testing Strategy, every mandatory integration test (**Update Tasks**) gets a line there.

**When the drift concerns a route and neither the report, an answer in Clarify nor another artifact of the feature (such as `contracts/`) names its path**, still write the entry, in the report's own terms, with `[NEEDS CLARIFICATION: path not stated in the gap report]` in the path's position. When the plan is out of scope, the task for the route carries the marker instead. Never invent a plausible path such as `/settings`, and never omit the entry. When an API route has a path and no HTTP method is given, write the path alone and name the missing method under `## Outstanding Items`.

### Update Tasks

Create remediation tasks for the work that **remains**. Never add a task to build what exists: when the drift has shipped and the spec or plan now records it, zero tasks is a valid result, and the report says so. Still required where they apply: the mandatory integration test, the tasks of **Design Documents**, and a task chosen as the answer to an obligation question.

If `TASKS_FILE` does not exist and this step will write a task, create it with a `## Remediation: Gaps` heading and number from `T001`.

**Format**: `- [ ] T{NNN} [{story}] {action verb} {what} in {exact/file/path.ext} [Sync: slug]`

- `[{story}]` is the tag of the user story the task belongs to. Omit it under `## Remediation: Gaps`.
- `[Sync: ...]` is always there and holds this run's slug and nothing else.
- **Never write the `[P]` marker on a new task**, because a gap report cannot establish that a task is independent of the others. **Never strip it from a task you did not write**: `__SPECKIT_COMMAND_IMPLEMENT__` reads it.

**Rules:**

1. **IDs**: never reuse or renumber one. Every ID in the file counts toward the highest, those of completed, reopened and cancelled tasks included. Match `T` followed by any number of digits, and write new IDs at the width the file uses. Continue the file's convention:
   - **Dense** (`T001`, `T002`, `T003`): the highest plus one.
   - **Blocks** (`T1000`, `T1010`, … then `T2000`): the next free slot **inside the block of the phase the task lands in**. Tasks under `## Remediation: Gaps` continue the block that this section already uses. When it has none yet, or when a block is full, open the next unused block above all blocks in use, start at its base, and keep the file's stride. Read the block size from the interval between the bases in use: a file with `T1000`, `T2000` opens `T3000`, and one with `T100`, `T200` opens `T300`. Never spill into the block of another phase.
2. **Phase**: place a task under the **existing** phase heading that covers its user story (`## Phase N: User Story N - [Title] (Priority: PN)`). Never invent a heading from the `[USn]` tag. If no phase fits, use `## Remediation: Gaps` at the end of the file, and create it only if the file has none. **Never place a task under `## Phase N: Convergence`**, which is converge's own ledger.
3. **Exact paths**: every task names the file where the change is needed. The path comes from the gap report, an answer in **Clarify**, the plan's project structure, or the path lookup of **Allowed Sources**, in that order of preference, and never from invention. A file that the task will create counts as derived when the plan's Project Structure declares its directory or the repository contains it: `tests/integration/navigation.test.ts` is derived when `tests/integration/` exists, and `src/services/settings.py` is invented when nothing declares `src/services/`. When nothing gives a path, write the task without one, naming its target, and list it under `## Outstanding Items`.
4. **Mandatory integration test**: every **Wiring & Navigation** gap gets a task for an integration test that verifies it. When `tasks.md` is out of scope, write no task and name the omitted test under `## Scoping`. The plan's Testing Strategy line (**Update Plan**) does not depend on that.

### Design Documents

`__SPECKIT_COMMAND_IMPLEMENT__` reads these files, so one that still states the old shape can bring the old behaviour back. **This command never edits them.** It reports them and adds a task.

A file is **outdated** when an approved item changes something the file states, or adds something of the kind it lists: a field, a type, a constraint or an enum value in `data-model.md`; an endpoint, a parameter, a header or a payload in `contracts/`. Judge the file as it stands now, and compare only what the drift concerns: this is no audit, and a detail the report does not give is not a difference. A withheld item makes no file outdated. For each outdated file:

- Name it under `## Outstanding Items`, with the entry concerned and what the drift changes in it, and give it a row in the Sync Impact Map.
- Add **one** task under the rules of **Update Tasks** for all changes the drift makes to that file, with the file as its path.
- **Place that task ahead of the code it describes**, because implement finishes one phase before it starts the next. When this run also writes tasks that change code for the same drift, put it in the phase of the first of them, before it, with a lower number and that phase's story tag. Otherwise the **Phase** rule of **Update Tasks** decides the phase.
  ```markdown
  - [ ] T031 [US2] Update `Invoice.currency` to match FR-012 in `specs/007-invoice-settings/data-model.md` [Sync: invoice-currency]
  ```
- When an open task under this slug already asks for the same update, add nothing and still report the file.
- When `tasks.md` is out of scope, write no task and name the omitted one under `## Scoping`.

---

## Sync Impact Report

Print the final report with every section below, in this order. Write "None" in a section that has nothing to say. Use **absolute paths** for all file references.

```markdown
# Sync Impact Report

## Changed Files
[Only files this run actually wrote.]
| File (absolute path) | Change Summary |
|----------------------|----------------|
| `/absolute/path/to/spec.md` | Amended FR-014, one Acceptance Scenario |
| `/absolute/path/to/plan.md` | Updated Routing/Contracts |
| `/absolute/path/to/tasks.md` | Added [N] remediation tasks, updated [N] open ones |

## Counts
[The counts line in the shape **Impact Map** defines, now as the outcome: what was actually written. When it differs from the preview, print both lines and name what moved between them. When they match, say so in one clause.]

## Sources
[Confirm that every change came only from the Allowed Sources. Say, where it applies: what the path lookup resolved; what you needed and could not find, and that you did not reconstruct or invent it; that git was used only to check your own writes; and, when a section was created, whether the template was read through the resolver or by the direct-read fallback.]

## Path Resolution
[`FEATURE_DIR` and "Resolved from argument". The other feature directory, when `{SCRIPT}` reported one. When the script failed, what recovered `REPO_ROOT` (**Resolve Paths**), and whether `SPECIFY_INIT_DIR` was set but rejected.]

## Approval
[The answer to the approval question, quoted, then each normalized item with its disposition: approved; approved and not written because of an unresolved conflict or a scope modifier; or withheld, with what the table of **Withheld Items** asks for its cause. Name each item that the answer did not clearly name. For a withheld item that an earlier run already wrote, name the entries and tasks that record it (**Task Warnings**).]

## Constitution Compliance
[Every finding of **Constitution Rules** with its rule and its disposition: the user's answer, or unresolved, moot or `no answer available` (**Withheld Items**). A finding the user closed belongs here too. Say that an accepted gap is recorded nowhere but here, so a re-run detects it and asks again. For an unresolved conflict, name the withheld item and recommend to resolve it and re-run.]

## Scoping
[Each artifact that a scope modifier excluded, **with what this drift would have written into it**: entries, the mandatory integration test, a task for an obligation (**Constitution Rules**), a task for a design document (**Design Documents**). Each artifact left unchanged because an earlier run under this slug had already applied the drift. When the input ended with a modifier, say that its final words were read as a scope modifier, and that a user who meant them as text can put them in quotes and re-run. When no `Approved:` line covers the tasks this run wrote, say that `## Approval` is the only record (**Revision Notes**).]

## New Remediation Tasks
[The new tasks, e.g.]
- **T045**: Add sidebar link in `src/components/Sidebar.tsx`
- **T046**: Update router in `src/router/index.ts`
- **T047**: Integration test: navigate to Settings in `tests/integration/navigation.test.ts`

[Then the open tasks this run updated, each with `(updated)`. On a re-run, what was already present and left unchanged, or "Already applied; no changes". A task that records a withheld item stands under `## Approval` only. When shipped drift left no work, say so.]

## Outstanding Items
[Everything this run noticed and did not act on:
- items withheld by an unresolved conflict, with the rule and the recommendation to resolve it and re-run
- remaining `NEEDS CLARIFICATION` markers
- sections this run created, with any that went to the end of the file because no template position could be mapped. For a routing section, say that it lists only the routes this drift concerns
- tasks written without a path
- what **Existing Markers** asks to name: struck text it could not interpret, ambiguous markers, retired and superseded entries, overlaps with reopened or cancelled tasks, open Convergence tasks written against the old intent
- open tasks whose work the report says is done or no longer wanted, with any entry that still asks for it (**Task Warnings**)
- outdated design documents (**Design Documents**)
- revision notes in another place or form
- action-requiring constitution rules, each with what would settle it. They are unverified, not violated
- discretionary questions the budget could not hold]

## Defaults Applied
[Every decision made with a reasonable default instead of asking]

## Gap Report
[The gap report verbatim, and any part set aside under the Gap Report Contract, with the reason]

## Next Step
[As defined below]
```

### Next Step

**Two cases stand alone.** Print only this recommendation, and the archive step when it applies:

- Flow-forward → `__SPECKIT_COMMAND_SPECIFY__` to capture the change in a new feature directory, then deliver it through the normal loop.
- No answer available → run this command again with the same input and a person present.

**In every other case, print each step that applies, in this order**, and leave out the rest. Say a thing once when two steps give the same advice.

1. An open Convergence task was written against the old intent (**Existing Markers**) → **first** resolve or close that task in the way that section describes, before any implement recommended below. Name the task.
2. Open tasks or earlier entries need a warning (**Task Warnings**) → name them, and say what the team does with them before implement and converge.
3. An unresolved conflict withheld an item → resolve the conflict, then run this command again for that item. On its own, such an item is no reason to recommend implement or converge.
4. A scope modifier kept content out of an artifact → run this command again with the same report and that artifact in scope, before converge, which would otherwise compare the code with artifacts that do not state this drift.
5. A step below recommends plan, tasks, implement or converge, and `{SCRIPT}` did not report this feature (**Resolve Paths**) → make this feature the active one first, because those commands take no feature path: they work on the active feature, and here that is another one or none. Set `feature_directory` in `.specify/feature.json` to this feature's directory, or change `SPECIFY_FEATURE_DIRECTORY` when it is set, because it wins over the file. This command changes neither.
6. This run changed the plan's `Summary` or `Technical Context` → `__SPECKIT_COMMAND_PLAN__` to review the architecture.
7. Open tasks with this run's slug remain, whether this run added, updated or found them → `__SPECKIT_COMMAND_IMPLEMENT__` to execute them. Do not count tasks that a step above tells the team to close, or that record a withheld item: for those, the warning already says when implement follows. Implement carries out the other open tasks in the file too, so name them by ID in this step, without advice about them.
8. Implement is recommended, or an artifact changed, or the approval answer left an item out, or at least one approved item was already applied → `__SPECKIT_COMMAND_CONVERGE__` to check the code against the artifacts, after implement when implement is recommended. The list never ends at implement.
9. The converge step above applies and `tasks.md` does not exist after this run → say that converge stops with an error without that file, and put these before it: `__SPECKIT_COMMAND_TASKS__` to create the file; the team checks the new list and marks the tasks whose work already exists; `__SPECKIT_COMMAND_IMPLEMENT__` for the tasks that remain, because converge runs only after implement has run on the current list. When a step above recommends running this command again, that run can create the file, so recommend `__SPECKIT_COMMAND_TASKS__` only for the case that it is still missing. Never recommend it for a `tasks.md` that exists, because it generates the file anew.
10. The changelog has an entry for this feature (**Load Context**) and the archived copy is stale → `__SPECKIT_COMMAND_ARCHIVE_RUN__ specs/###-feature-name` to refresh project memory, which updates the existing record. The copy is stale when this run changed an artifact, or when a revision note in `spec.md` or `plan.md` is dated after the archive date. A note's date is the latest one it carries: its heading date, bare or bracketed, or a later date on its `Approved:` line.

---

## Done Criteria

Check these before you print the report. They concern this run's own writes. A change that was in a file before the run is not yours, so never revert it.

- Every entry in scope that an item reaches is amended, unless the item was withheld. This run changed nothing else, and its edits match the Targets table. Every divergence is named.
- Every word and every path traces to an Allowed Source.
- No earlier entry, task or note was deleted, renumbered, revived, reopened or checked off, and no completed, reopened, cancelled or Convergence task was edited.
- Every changed `spec.md` and `plan.md` carries this run's note with its `Items:` and `Approved:` lines. Every new task has a new ID, a path (or a line under `## Outstanding Items`, never a guessed one), this run's `[Sync: ...]` tag and no `[P]`.
- Every Wiring & Navigation gap that was not withheld has its integration test, or the test is named under `## Scoping`.
- Every finding of **Constitution Rules**, every withheld item and every open task that implement should not carry out is in the report, and warnings come before implement in `## Next Step`.
- The same gap report, run again, would change nothing.
