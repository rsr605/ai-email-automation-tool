# Schema

## tables

### categories
| col | type | notes |
|-----|------|-------|
| id | int PK | autoincrement |
| name | varchar(40) | unique; e.g. `work` |
| label | varchar(80) | human label; e.g. `Work` |
| description | varchar(255) | nullable |

Seeded: work, personal, billing, support, marketing, social, security, other.

### emails
| col | type | notes |
|-----|------|-------|
| id | int PK | |
| message_id | varchar(255) | nullable, unique-ish (IMAP); used for dedupe |
| sender | varchar(255) | required |
| recipient | varchar(255) | nullable |
| subject | varchar(500) | nullable |
| body | text | required |
| category_id | int FK → categories.id | nullable until analyzed |
| urgency | enum(low,normal,high,urgent) | default normal |
| status | enum(pending,analyzed,responded,closed) | default pending |
| entities | json | extracted entities {dates:[],amounts:[],contacts:[]} |
| received_at | datetime | default now |
| responded_at | datetime | nullable |
| ai_used | bool | whether AI was used for categorization |
| created_at | datetime | |
| updated_at | datetime | |

### replies
| col | type | notes |
|-----|------|-------|
| id | int PK | |
| email_id | int FK → emails.id | cascade delete |
| body | text | the draft/final reply text |
| tone | enum(professional,friendly,concise) | |
| used | bool | default false (was this draft sent) |
| sent_at | datetime | nullable |
| ai_used | bool | |
| created_at | datetime | |

### follow_ups
| col | type | notes |
|-----|------|-------|
| id | int PK | |
| email_id | int FK → emails.id | cascade delete |
| due_at | datetime | when reminder fires |
| status | enum(pending,sent,done,overdue,cancelled) | default pending |
| notes | varchar(500) | nullable |
| created_at | datetime | |
| updated_at | datetime | |

### metrics_snapshots (optional, reserved for future rollups)
| col | type | notes |
|-----|------|-------|
| id | int PK | |
| captured_at | datetime | |
| payload | json | rolled-up metrics |

(Analytics computed live; snapshots table reserved.)

## API endpoints
- `GET /api/health` — health check
- `GET /api/categories` — list categories
- `GET /api/emails?category=&urgency=&status=&q=&page=&size=` — paginated list
- `POST /api/emails` — ingest single email
- `GET /api/emails/{id}` — detail with replies + active follow-up
- `POST /api/emails/{id}/analyze` — categorize + suggest replies + schedule follow-up
- `GET /api/replies?email_id=` — list replies
- `POST /api/replies/{id}/send` — mark sent; updates email status
- `GET /api/follow-ups?status=` — list follow-ups
- `POST /api/follow-ups/{id}` — update status (done/cancelled)
- `GET /api/analytics` — dashboard data
- `POST /api/imap/fetch` — trigger IMAP pull (if configured)
- `POST /api/seed/demo` — seed demo inbox
