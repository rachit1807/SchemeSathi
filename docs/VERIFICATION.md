# Local phase verification

| Phase | Evidence |
| --- | --- |
| 1. Setup | The local launcher checks both listeners and opens Safari. The workspace build runs at `http://localhost:5188` with its API at `127.0.0.1:8188`. |
| 2. Dataset and rules | Release validation passes with 100 entries, including programs for Uttar Pradesh, Bihar, Maharashtra, Rajasthan and Delhi. Entries include bilingual guidance, official links and review dates. Tests assert category coverage and review date handling. |
| 3. Matching, extraction and search | Boundary tests cover nested AND/OR rules, unknown answers, source confirmation isolation and 36 English and Hindi extraction cases. Live Safari search returned PM-KISAN and the scenario checker reported missing criteria. |
| 4. Backend API | API tests exercise access and refresh lifecycle, private search, profile ownership, saved schemes, checklists, tracker history, account export and deletion, admin authorization, versioning, feedback and CSV import/export. |
| 5. Assistant and deadlines | Safari displayed a catalog answer with the official PM-KISAN link. Tests cover unsupported questions, application windows, 1/3/7-day reminder logic and calendar export. |
| 6. Frontend | Safari loaded the full catalog, moved a guest scheme to the tracker, retained the checked document in Saved and switched the scheme and checklist to Hindi. Component flow tests cover the wizard, cards, tracker, search privacy, confirmations and state directory. |
| 7. Integration and PWA | The live React UI talked to the local FastAPI process. Offline tests verified the shell fallback, public catalog caching and exclusion of authenticated and private search calls. PWA installation and microphone recognition were outside this Safari check. |
| 8. Tests and quality | 58 backend tests, 8 frontend tests, ESLint, Black, the production build, SQLite migration upgrade and downgrade, and offline generation of PostgreSQL migration SQL passed. |
| 9. Deployment | Render Blueprint and Vercel settings are included. The deployment guide specifies new workspaces. Live PostgreSQL, Docker execution and hosted smoke tests are pending. |
| 10. Handover | Setup instructions, API examples, source review guidance, demo steps, résumé bullets and viva notes are included. |

## Checks

```sh
cd backend
python -m pytest -q
python -m app.scripts.validate_dataset --launch
python -m app.scripts.stale_check
python -m alembic check
```

```sh
cd frontend
npm run lint
npm test
npm run build
```
