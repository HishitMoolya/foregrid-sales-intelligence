# Foregrid

[![Foregrid checks](https://github.com/HishitMoolya/foregrid-sales-intelligence/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/HishitMoolya/foregrid-sales-intelligence/actions/workflows/checks.yml)

Foregrid turns a sales export into a forecast by store or product. It validates the source data, compares models on later dates and lets a reviewer choose which forecast to use.

[Live app](https://foregrid-sales-intelligence.onrender.com/) · [Validation notebook](notebooks/forecast_validation.ipynb) · [Interactive API docs](https://foregrid-sales-intelligence.onrender.com/docs)

## What to inspect first

In the [validation notebook](notebooks/forecast_validation.ipynb), compare the final 28 days for two fictional stores. The random forest reduced weighted absolute percentage error from **5.91% to 5.22%**. The per-store breakdown shows whether the pooled result hides an uneven trade-off.

## Project overview

Foregrid demonstrates an end-to-end forecasting workflow for businesses that sell through products, locations, or other distinct series:

1. Create a company workspace and upload CSV or Parquet sales history.
2. Profile the data before modeling: fields, missingness, duplicates, date coverage, and value ranges.
3. Map the date, sales measure, series identifiers, timezone, and missing-period policy.
4. Normalize the source into time-series observations while retaining import lineage.
5. Compare candidate forecasting algorithms with chronological validation and a seasonal-naive baseline.
6. Review and promote a model explicitly, then generate and export a forecast.

The public site includes an **About Foregrid** section with the project scope and technology overview. The live application has a public landing page; visitors create their own workspace to use the private forecasting workspace. The API schema is available at `/docs`.

## Forecasting approach

The trainer compares HistGradientBoosting, Random Forest, and Ridge regression using lag, seasonal, rolling-window, and calendar features. It selects the candidate with the best pooled WAPE across expanding walk-forward validation windows when enough history is available; shorter histories fall back to a chronological holdout. The seasonal-naive model provides a transparent reference. A candidate must be reviewed and promoted before it becomes the default model.

## Can a forecast beat repeating last week?

[Open the executed Jupyter notebook](notebooks/forecast_validation.ipynb) to inspect the input checks, SQL coverage report, model comparison and forecast chart. It uses Foregrid’s importer and trainer with two synthetic stores. The final 28 days stay outside model selection and training.

| Method | Mean absolute error in units per store-day | Weighted absolute percentage error |
| --- | ---: | ---: |
| Repeat the last observed week | 6.29 | 5.91% |
| Random forest | 5.55 | 5.22% |

The model reduced pooled error by 0.69 percentage points in this one simulation. Performance on real stores remains an open question.

To reproduce the analysis from the repository root in a virtual environment, run the following commands. The second command starts a fresh Jupyter kernel and leaves the saved notebook untouched.

```sh
python -m pip install -r requirements-notebook.txt
python tests/check_notebook.py
```

## Architecture

```mermaid
flowchart LR
  B[Browser workspace] --> A[FastAPI application]
  A --> P[(PostgreSQL)]
  A --> Q[Durable job queue]
  Q --> W[Background worker]
  W --> S[Profile and normalize]
  W --> M[Train and validate models]
  A --> F[Forecast and backtest API]
  S --> P
  M --> P
  F --> P
  W --> O[(Private object storage)]
```

The frontend is served by FastAPI from `frontend/`; no separate frontend build is required. PostgreSQL stores tenant-scoped datasets, imports, observations, model versions, forecast runs, and durable jobs. Production raw uploads and model artifacts use private object storage. Tenant checks in the API are backed by PostgreSQL row-level security.

### Main technologies

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic
- **Data and modeling:** PostgreSQL, pandas, scikit-learn, joblib
- **Frontend:** semantic HTML, responsive CSS, and vanilla JavaScript
- **Hosting:** Render web service and Supabase PostgreSQL/private storage

## Run locally

Requirements: Python 3.11 or newer and Docker Compose.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
docker compose up -d db
alembic upgrade head
uvicorn app.main:app --reload
```

Open [http://localhost:8000](http://localhost:8000) for the site, [http://localhost:8000/docs](http://localhost:8000/docs) for the API schema, and [http://localhost:8000/health/ready](http://localhost:8000/health/ready) for the readiness check.

For macOS or Linux, activate the environment with `source .venv/bin/activate` instead of the PowerShell command. Local uploads and artifacts are stored under `work/` and are ignored by Git.

## Run the backend checks

```sh
python -m unittest discover -s tests -v
```

The tests cover organization setup, uploads, profiling, mapping, ingestion, forecasting, backtests, model promotion, tenant isolation, and deletion using an isolated SQLite database. [GitHub Actions](https://github.com/HishitMoolya/foregrid-sales-intelligence/actions/workflows/checks.yml) runs this suite on Python 3.11 and 3.12 and executes the notebook on Python 3.12. A separate job applies the Alembic migrations on a disposable PostgreSQL 17 instance and checks that the application role only reads and updates its own company’s datasets. The job uses local stand-ins for Supabase roles and bucket metadata. Live storage operations are outside its scope.

## Security and data handling

- Organization API keys are shown once, stored as hashes, and sent to the API in the `X-API-Key` header.
- Dataset operations are scoped to the authenticated organization; PostgreSQL row-level security provides a second tenant boundary.
- Production configuration uses server-side environment variables. Never commit `.env`, database credentials, API keys, service-role keys, uploads, or trained artifacts.
- The app currently uses organization API keys rather than named user accounts, member invitations, or role-based access control.

See [`.env.example`](.env.example) for configuration names and placeholder values. Do not put production secrets in this file.

## Repository map

```text
app/                 API, database models, ingestion, forecasting, storage, workers
frontend/            Public landing page and authenticated workspace UI
migrations/          Alembic schema history
supabase/migrations/ PostgreSQL roles, row-level security, storage, and job policies
notebooks/           Executed forecast validation and data quality analysis
tests/               Backend, PostgreSQL and notebook checks
work/                Research and model evaluation notes
```

## Current scope and limitations

Foregrid is a portfolio and product prototype. Forecast quality depends on the history, selected grain, and validation window. The notebook uses synthetic sales data and a single forecast cutoff. The hosted demo runs on Render's free plan and may take a short time to wake after inactivity. Named users, organization roles, invitations, and a full production support process are not implemented.

## License

No license has been added. Contact the repository owner before reusing or redistributing this source.
