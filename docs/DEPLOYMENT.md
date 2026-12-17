# Deploy SchemeSathi in new workspaces

Use a newly created **SchemeSathi** workspace on Render, and create a separate **SchemeSathi** team or workspace in Vercel's team switcher. Select the new scope before connecting any repository. If the account only offers a paid Vercel team plan or the new Render workspace requires a billing action you have not authorized, pause there. The project brief requires free services and a separate workspace on both platforms.

- [Vercel accounts and team creation](https://vercel.com/docs/accounts)
- [Render workspace creation](https://render.com/docs/team-members)
- [Render free instance limits](https://render.com/docs/free)

## Render API and database

1. From the new workspace, create a Blueprint from the project's Git repository using `render.yaml`. Confirm the Web Service and Postgres plans both display **Free** before provisioning. This creates a Docker service rooted at `backend/` and a dedicated Postgres database.
2. Set `CORS_ORIGINS` to the exact preview frontend origin initially. Update it to the exact Vercel production origin when that deployment is ready. Join approved origins with commas. The Blueprint generates `JWT_SECRET` and supplies the internal `DATABASE_URL`.
3. The container applies Alembic migrations before launching Uvicorn. Confirm the service responds at `/api/health`, and check the migration and startup logs.
4. The bundled seed is read on startup. Register a designated administrator account and use `python -m app.scripts.create_admin <email>` against the deployment database through a trusted operator environment.
5. Run `python -m app.scripts.stale_check` daily from a free scheduler already available to your environment. The script checks file-based seed content. The admin Stale view checks the effective catalog, including database edits. Compare the two if you use admin overrides.

Free Render Postgres expires after 30 days. Use it for a short-lived demonstration and export any data you need before expiration. A long-lived service needs a PostgreSQL plan with appropriate durability. Free Render web services also have cold starts. [Render free instance limits](https://render.com/docs/free)

## Vercel frontend

1. In the new Vercel scope, import the same Git repository. Choose **Vite**, set the root directory to `frontend`, use `npm ci` to install and `npm run build` to build. The output directory is `dist`.
2. Set `VITE_API_BASE` to the HTTPS origin of the Render API, without a trailing path. It becomes a public build-time value.
3. Deploy and update Render's CORS allowlist with the final frontend origin. Verify requests from exactly that origin.
4. Verify a direct refresh of `/find` and a scheme detail route. In a browser that supports installation, load the catalog, check the manifest and service worker, turn off networking and reload a visited public page. Enable voice permission and test both English and Hindi on a supported browser.

## Before public launch

- Run `python -m app.scripts.validate_dataset --launch` and verify the catalog contains at least 80 complete scheme entries.
- Review every benefit, eligibility rule, deadline, application step, and link against the official program source. Record the real review date. A year-specific deadline needs a year-specific source.
- Test registration, sign-in, profile changes, saved schemes, export, deletion and administrator authorization on the deployed Postgres instance.
- Check the public endpoint logs and database backup or retention strategy. The provided free deployment is intended for a short-lived demo.

The assistant uses lexical retrieval and formats answers from catalog-backed fields. For optional multilingual semantic catalog search, install `requirements-search.txt`, download an approved local copy of `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, and set `SEMANTIC_MODEL_PATH` to its folder. Leave the setting empty on a small host to use TF-IDF. Ollama-based paraphrasing is an optional extension and is currently outside the running service.
