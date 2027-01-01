# Implementation Plan: Task Export

**Branch**: `004-task-export` | **Date**: 2026-08-20 | **Spec**: [spec.md](./spec.md)

## Summary

A member requests an export, the API process builds the CSV in the background, and the member downloads the file when it is finished.

## Technical Context

**Language/Version**: Python 3.12

**Primary Dependencies**: FastAPI 0.115

**Storage**: PostgreSQL 16 for export jobs; local disk for finished files

**Testing**: pytest

**Target Platform**: Linux server

**Project Type**: web-service

**Performance Goals**: 1,000 tasks exported in under 30 seconds

**Constraints**: single region

**Scale/Scope**: 200 concurrent users

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Single Ownership: an export lists only the tasks its requester owns. Pass.
- Retention Is Explicit: FR-004 states the retention rule. Pass.

## Project Structure

### Documentation (this feature)

```text
specs/004-task-export/
├── plan.md
├── data-model.md
├── contracts/
│   └── exports.yaml
└── tasks.md
```

### Source Code (repository root)

```text
src/
└── api/
    ├── models.py
    └── exports.py

tests/
└── integration/
```

**Structure Decision**: The feature lives in the existing API package, because it adds one router and one table.
