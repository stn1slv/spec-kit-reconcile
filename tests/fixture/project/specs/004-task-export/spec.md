# Feature Specification: Task Export

**Feature Branch**: `004-task-export`

**Created**: 2026-08-20

**Status**: Completed

**Input**: User description: "Let a member download the tasks they own as a file."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Export my tasks (Priority: P1)

A member asks for an export of the tasks they own and downloads the finished file.

**Why this priority**: The export itself is the whole feature.

**Independent Test**: Request an export, wait for it to finish, and open the downloaded file.

**Acceptance Scenarios**:

1. **Given** a member who owns tasks, **When** they request an export, **Then** they receive a CSV file listing those tasks and nobody else's.
2. **Given** an export that is still running, **When** the member asks for it, **Then** they see its status instead of a file.

### Edge Cases

- A member who owns no tasks requests an export.
- A task is archived while the export is running.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST let a member request an export of the tasks they own.
- **FR-002**: System MUST deliver the export as a CSV file.
- **FR-003**: System MUST report whether an export is queued, running, finished or failed.
- **FR-004**: System MUST delete an export file and its job record 7 days after it finishes.

### Key Entities

- **ExportJob**: one requested export, with its owner, its status and the location of the finished file.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An export of 1,000 tasks finishes in under 30 seconds.

## Assumptions

- A member needs at most one export at a time.
