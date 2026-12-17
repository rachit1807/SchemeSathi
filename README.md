<div align="center">
  <img src="frontend/public/compass.svg" width="76" height="76" alt="SchemeSathi compass" />
  <h1>SchemeSathi</h1>
  <p><strong>Find government schemes in India and prepare to apply with confidence.</strong></p>
  <p>English and Hindi · 100 scheme entries · Official source links</p>
  <p><a href="https://schemesathi-6gks.onrender.com/"><strong>Launch live demo ↗</strong></a></p>
</div>

## Overview

SchemeSathi helps people search by keyword or describe their situation, review the eligibility rules they meet, build a document checklist, and track their applications. Scheme pages link to official portals. The department running each scheme makes the final eligibility decision.

| Feature | What it offers |
| --- | --- |
| Bilingual discovery | Browse by state, category, or life situation, and search in English or Hindi. |
| Explainable eligibility | See which criteria you meet, which ones you do not meet, and which answers are still missing. |
| Application preparation | Save schemes, check off documents, follow the official steps, and track progress. |
| Scheme assistant | Ask catalog questions and follow the official source links in the answers. |
| Reference and review | View source review dates, report outdated content, and manage catalog versions as an administrator. |

## Technology

| Layer | Tools |
| --- | --- |
| Frontend | ![React](https://img.shields.io/badge/React-087EA4?style=flat-square&logo=react&logoColor=white) ![Vite](https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-8B6B03?style=flat-square&logo=javascript&logoColor=white) ![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-087EA4?style=flat-square&logo=tailwindcss&logoColor=white) ![React Router](https://img.shields.io/badge/React%20Router-A83736?style=flat-square&logo=reactrouter&logoColor=white) ![Recharts](docs/assets/recharts-badge.svg) ![Lucide](https://img.shields.io/badge/Lucide-9C3E2C?style=flat-square&logo=lucide&logoColor=white) |
| API | ![Python](https://img.shields.io/badge/Python-326A94?style=flat-square&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-087F70?style=flat-square&logo=fastapi&logoColor=white) ![Uvicorn](https://img.shields.io/badge/Uvicorn-3C6587?style=flat-square&logo=python&logoColor=white) ![Pydantic](https://img.shields.io/badge/Pydantic-A92C4D?style=flat-square&logo=pydantic&logoColor=white) ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-9C3028?style=flat-square&logo=sqlalchemy&logoColor=white) ![Alembic](https://img.shields.io/badge/Alembic-536881?style=flat-square&logo=python&logoColor=white) ![JWT](https://img.shields.io/badge/JWT-3D4164?style=flat-square&logo=jsonwebtokens&logoColor=white) ![bcrypt](https://img.shields.io/badge/bcrypt-465564?style=flat-square&logo=letsencrypt&logoColor=white) |
| Data and search | ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-355D85?style=flat-square&logo=postgresql&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-32667A?style=flat-square&logo=sqlite&logoColor=white) ![scikit-learn optional](https://img.shields.io/badge/scikit-learn%20optional-A85C1F?style=flat-square&logo=scikitlearn&logoColor=white) ![Sentence Transformers optional](https://img.shields.io/badge/Sentence%20Transformers%20optional-926C06?style=flat-square&logo=huggingface&logoColor=white) |
| Toolchain and hosting | ![Node.js](https://img.shields.io/badge/Node.js-3F702A?style=flat-square&logo=nodedotjs&logoColor=white) ![npm](https://img.shields.io/badge/npm-A12B2B?style=flat-square&logo=npm&logoColor=white) ![Vitest](https://img.shields.io/badge/Vitest-477A27?style=flat-square&logo=vitest&logoColor=white) ![pytest](https://img.shields.io/badge/pytest-4D607E?style=flat-square&logo=pytest&logoColor=white) ![ESLint](https://img.shields.io/badge/ESLint-5640AA?style=flat-square&logo=eslint&logoColor=white) ![Prettier](https://img.shields.io/badge/Prettier-365564?style=flat-square&logo=prettier&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-1767A0?style=flat-square&logo=docker&logoColor=white) ![Render](https://img.shields.io/badge/Render-272439?style=flat-square&logo=render&logoColor=white) ![Vercel](https://img.shields.io/badge/Vercel-292929?style=flat-square&logo=vercel&logoColor=white) ![GitHub](https://img.shields.io/badge/GitHub-343837?style=flat-square&logo=github&logoColor=white) |

## Catalog breakdown

| Entries by category | Central and state entries |
| --- | --- |
| ![Bar graph of scheme counts by category](docs/assets/catalog-by-category.svg) | ![Pie chart of 45 central and 55 state scheme entries](docs/assets/catalog-by-level.svg) |

The charts use the bundled [scheme catalog](backend/app/data/schemes.json). Some schemes have more than one category. Regenerate both visuals with `python3 scripts/plot_catalog.py`.

## How a recommendation works

```mermaid
flowchart TD
    Start["Search or answer the questionnaire"] --> API["FastAPI request"]
    API --> Mode{"Request type"}
    Mode -->|Search| Retrieve["Retrieve matching scheme records"]
    Mode -->|Eligibility| Evaluate["Evaluate criteria against profile answers"]
    Catalog[("Bilingual catalog")] --> Retrieve
    Catalog --> Evaluate
    Retrieve --> Results["Scheme cards with official links"]
    Evaluate --> Results
    Results --> Track["Save schemes and track applications"]
    Track --> Store[("SQLite or PostgreSQL")]
```

## Run locally

Requirements are Python 3.11, Node.js 24 or a current Vite-compatible LTS release, and npm.

**Terminal 1**

```sh
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m alembic upgrade head
python -m uvicorn app.main:app --reload --port 8000
```

**Terminal 2**

```sh
cd frontend
npm ci
npm run dev
```

Open [SchemeSathi locally](http://localhost:5173) and the [interactive API reference](http://127.0.0.1:8000/docs). Vite proxies requests to FastAPI during development. SQLite is the default database. Environment variables are documented in the two `.env.example` files. Export backend variables in your shell when overriding the defaults.

### Open in Safari on macOS

After installing the dependencies and applying the migrations, run `./scripts/run-local.sh --safari` from the project root. It starts both loopback services, checks their responses, and opens [localhost:5187](http://localhost:5187). Keep its Terminal window open while using SchemeSathi. Set `SCHEMESATHI_API_PORT` or `SCHEMESATHI_WEB_PORT` to use different ports.

### Quick check

```sh
cd backend
python -m pytest
python -m app.scripts.validate_dataset --launch
python -m app.scripts.stale_check
```

```sh
cd frontend
npm run lint
npm test
npm run build
npm run preview
```

The service worker is registered by the production build. To verify the PWA locally, visit the preview site and load the catalog, switch the browser offline, and reload. The app shell and previously loaded public catalog can be used offline. Live matching, assistant answers and account updates require the API.

## How the project is organized

```text
SchemeSathi/
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── data/       Bilingual scheme content, categories, and states
│   │   ├── routers/    Catalog, auth, workspace, and admin REST routes
│   │   ├── scripts/    Seed generation, validation, and source freshness
│   │   └── services/   Eligibility, extraction, search, assistant, and calendar
│   ├── tests/
│   └── Dockerfile
├── frontend/
│   ├── public/         PWA manifest, service worker, and brand assets
│   └── src/            React pages, components, translations, and tests
├── docs/
└── render.yaml
```

- [Local phase verification](docs/VERIFICATION.md)
- [API examples and data contracts](docs/API.md)
- [New-workspace deployment guide](docs/DEPLOYMENT.md)
- [Five-minute demo, résumé bullets, and viva notes](docs/HANDOVER.md)
- [Scheme research and source-review process](docs/DATA.md)

## Author

Built by [Rachit Tripathi](https://github.com/rachit1807).
