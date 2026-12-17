# SchemeSathi demo and interview notes

## Five-minute demonstration

| Time | Persona and flow |
| --- | --- |
| 0:00–1:00 | A farmer searches PM-KISAN. Open its details and use the scenario checker to enter land ownership and the result of checking the official exclusions. Show the criteria and source link. |
| 1:00–2:15 | A B.Tech student in Bihar types a description with SC category and annual family income. Confirm the extracted fields, open a scholarship, and show how a change in an eligibility answer affects the result. Point out that the listed Bihar 2026–27 window has passed. |
| 2:15–3:15 | A 44-year-old widow with two children looks for national widow pension support. Set the widow and BPL answers through the scheme scenario checker, review the checklist, then switch to Hindi. |
| 3:15–4:30 | Save a scheme, check a document and add it to the tracker. Move it through two stages and show the recorded timeline. Open Deadlines and the calendar for saved schemes. |
| 4:30–5:00 | Ask the assistant for required documents and open its source. Ask a question outside the catalog and show the fallback. |

## Résumé bullets

- Built a bilingual scheme-discovery app with React and FastAPI, using nested JSON eligibility rules to explain satisfied, missing and unmet criteria.
- Built English/Hindi profile extraction, TF-IDF retrieval and a catalog-grounded assistant with official government source links.
- Implemented account-scoped family profiles, document readiness, a Kanban tracker, deadline reminders, calendar export, and a versioned content review workflow.

## Viva questions

| Question | Answer |
| --- | --- |
| How does the engine handle partial answers? | A missing field produces an unknown result. AND fails on a known unmet criterion. OR passes on a known met criterion. The grouped result and score are returned together with each rule’s outcome. |
| Can the match score predict acceptance? | The score summarizes which catalog rules have matching answers. The issuing department makes the final decision, with its own evidence and current requirements. |
| How do you handle data freshness? | Store official sources and a dated review per entry. Flag expired deadlines and source reviews older than 90 days. Display unconfirmed windows as requiring a source check. |
| How do you handle identity documents? | Store only user-selected checklist ticks. The app has no document upload route. Free text is checked for common identifier and verification-number patterns. |
| How is the assistant grounded? | It retrieves catalog entries and uses predefined answer formats for benefits, steps, documents and dates. It points to the official directory when the catalog offers no relevant result. |
| How does the app discourage fraud? | Scheme detail pages display a persistent warning and take the user to an allow-listed official government host for application instructions. |

## Limitations and future work

The 100-entry catalog covers central and state programs and is strongest in scholarships. State and union-territory pages may show central schemes only when there is no state-specific record. Some administrative controls are English-only. Extraction handles common English and Hindi profile statements and requires user confirmation. Speech recognition depends on browser support and permission. The multilingual embedding option needs a local compatible model. SQLite runs the integration tests. Live PostgreSQL, Docker and production PWA installation need a compatible runtime to verify. Free Render Postgres is suitable for a temporary demonstration.
