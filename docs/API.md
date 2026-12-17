# SchemeSathi REST API

Swagger UI is available at `/docs`. Machine-readable OpenAPI is served at `/openapi.json`. API paths below are relative to `/api`. Authenticated routes use a bearer access token. Refresh replaces the previous refresh token and revokes it for further refresh requests. The client keeps the current tokens in memory.

| Route | What it returns or changes |
| --- | --- |
| `GET /health`, `GET /metadata` | Status and bilingual categories and states |
| `GET /schemes` | Catalog with optional `q`, `category`, `state`, `level`, `window`, and `benefit_type` |
| `POST /search`, `GET /discover` | Private-body keyword search and public trending and recently reviewed scheme IDs |
| `GET /schemes/{id}`, `GET /schemes/compare?ids=a&ids=b` | Scheme detail or two to three distinct schemes |
| `POST /extract` | Optional profile answers inferred from English or Hindi text |
| `POST /recommendations` | Ranked status, criteria score, and recursive eligibility breakdown |
| `POST /assistant` | Catalog-based answer with official citations or a directory link |
| `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout` | Session lifecycle |
| `GET /auth/me` | Current email and role |
| `GET /profiles`, `POST /profiles`, `PUT /profiles/{id}`, `DELETE /profiles/{id}` | Account-owned family profiles |
| `GET /activity`, `PATCH /activity/{scheme_id}` | Saved schemes, document ticks, tracker stage, and notes |
| `GET /reminders`, `GET /calendar.ics` | Confirmed upcoming deadlines for saved schemes |
| `POST /schemes/{id}/feedback` | Acknowledgement, correction report, or self-reported application |
| `GET /account/export`, `DELETE /account` | Private export and account deletion |
| `GET /admin/schemes`, `PUT /admin/schemes/{id}`, `POST /admin/schemes/{id}/archive` | Catalog editor |
| `GET /admin/schemes/{id}/versions` | Version history |
| `GET /admin/stale`, `GET /admin/reports`, `POST /admin/reports/{id}/review` | Review and freshness queues |
| `GET /admin/export?format=csv`, `POST /admin/import`, `POST /admin/import/csv` | Dataset exchange |
| `GET /admin/analytics` | Aggregate top returned schemes, confirmed profile types, and evaluated match rate |

## Requests and responses

For extraction, send `POST /api/extract` with the search sentence.

```json
{"text":"I am a B.Tech student from Bihar, SC category, income 2 lakh"}
```

The service suggests editable prefill. It does not save the sentence.

```json
{"state":"Bihar","category":"SC","income_annual":200000,"occupation":"student","education_level":"undergraduate","course":"B.Tech"}
```

To evaluate a profile, send `POST /api/recommendations` with the confirmed answers. An optional `scheme_id` limits the evaluation to one scheme. A missing answer remains unknown. User-confirmed conditions from the official guidelines live in an optional `source_checks` object keyed by the relevant criterion’s `check_key`. Each key has a Boolean answer. The engine treats an absent key as unknown.

```json
{"scheme_id":"pm-jay-70","profile":{"age":71,"indian_citizen":true}}
```

The list contains a scheme ID, classification, score, and criterion-level status. The score is the share of satisfied criteria under the rule group policy. It represents rule coverage.

```json
[
  {
    "scheme_id":"pm-jay-70",
    "status":"eligible",
    "score":100,
    "breakdown":{
      "operator":"and",
      "status":"met",
      "rules":[
        {"field":"age","label":{"en":"Age 70 or above","hi":"आयु कम से कम 70 वर्ष"},"status":"met"},
        {"field":"indian_citizen","label":{"en":"Indian citizen","hi":"भारतीय नागरिक"},"status":"met"}
      ]
    }
  }
]
```

To update tracker data for an account that has signed in, send `PATCH /api/activity/pm-kisan`. It records a timestamp when the stage changes. Concurrent edits to the same record can return `409`.

```json
{"saved":true,"status":"collecting","documents":["land-records"],"note":"Ask the revenue office for an updated land record.","reference":"Family farm application"}
```
