# Data Model: Task Export

## ExportJob

| Field | Type | Constraints |
|---|---|---|
| `id` | UUID | primary key |
| `owner_id` | UUID | required; references `User.id` |
| `status` | enum | required; one of `queued`, `running`, `finished`, `failed` |
| `file_path` | string | nullable; max length 255; set when `status` is `finished` |
| `finished_at` | timestamp | nullable; the retention period of FR-004 starts here |
