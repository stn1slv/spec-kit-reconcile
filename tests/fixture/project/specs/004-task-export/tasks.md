# Tasks: Task Export

**Input**: [Design documents](./)

**Prerequisites**: plan.md (required), spec.md (required for user stories), data-model.md, contracts/

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 Add the export settings to the API configuration in `src/api/exports.py`

## Phase 2: Foundational (Blocking Prerequisites)

- [X] T002 Create the `ExportJob` model in `src/api/models.py` (data-model.md `ExportJob.status`, `ExportJob.file_path`)

**Checkpoint**: Foundation ready

## Phase 3: User Story 1 - Export my tasks (Priority: P1) 🎯 MVP

**Goal**: A member requests an export and downloads the file.

- [X] T003 [US1] Add the request and status routes in `src/api/exports.py`
- [X] T004 [US1] Build the CSV and delete expired exports in `src/api/exports.py`

## Phase 4: Polish & Cross-Cutting Concerns

- [X] T005 [P] Document the export format in `docs/exports.md`

## Dependencies & Execution Order

- Phase 2 depends on Phase 1. Phase 3 depends on Phase 2. Phase 4 comes last.
