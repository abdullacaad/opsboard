# OpsBoard

An interactive Streamlit DevOps operations console that runs entirely on your machine: service health, live metrics, threshold alerts, deployment history and logs. No cloud account or payment card.

## Screenshots

![OpsBoard Streamlit console](docs/screenshots/streamlit-console.png)

## Features
- Dark interactive console: sidebar service/environment/time-range filters, red Refresh / Run Alert Scoring button, service drill-down — controls change the data and charts
- Gradient hero banner, KPI cards (services up, error rate, p95 latency, deploys today), blue request-rate / error-distribution / deployment-mix bar charts
- Priority alert queue, service inventory, deployment history, alert rules, log viewer with level and search filters
- Threshold alert rules that fire and resolve on their own, and write log events
- Clearly labelled simulated/demo data if the API is unreachable; live badge when connected

## Architecture
```mermaid
flowchart LR
  B[Browser] --> UI[Streamlit console]
  UI -->|/api| API[FastAPI]
  S[Background sampler] -->|psutil| H[Host CPU and memory]
  S --> M[(In-memory history)]
  S --> R[Alert rules]
  SIM[Traffic simulator] --> API
  SIM --> R
  M --> API
  R --> DB[(SQLite or PostgreSQL)]
  API --> DB
```
Design choices are explained in [docs/architecture.md](docs/architecture.md).

**Stack:** Streamlit, Plotly, pandas, FastAPI, SQLAlchemy, psutil, pytest, Docker Compose, GitHub Actions. The earlier React frontend remains in `frontend/` as legacy; Compose and CI now run the Streamlit console.

## Run with Docker
```bash
docker compose up --build
```
Open http://localhost:8501. Stop with `docker compose down` (add `-v` to delete the data).

### PostgreSQL profile
Copy `.env.example` to `.env`, uncomment `POSTGRES_PASSWORD` and `COMPOSE_DATABASE_URL`, then:
```bash
docker compose --profile postgres up --build
```
The password is applied when the database volume is first created.

## Run locally
Needs Python 3.11+.

Terminal 1:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```
Terminal 2:
```bash
cd streamlit
pip install -r requirements.txt
streamlit run streamlit_app/app.py   # http://localhost:8501
```
To use your own PostgreSQL, `pip install -r requirements-postgres.txt` and set
`DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/opsboard` in the shell.

## API
Interactive docs: http://localhost:8000/docs

| Endpoint | Query | Returns |
|---|---|---|
| `GET /api/health` | | API status and version |
| `GET /api/metrics` | `window` (1–60 min) | Current values and history |
| `GET /api/services` | | Service health |
| `GET /api/alerts` | `status`, `limit` | Firing alerts first |
| `GET /api/alert-rules` | | Thresholds and data source |
| `GET /api/deployments` | `limit` | Newest first |
| `GET /api/logs` | `level`, `service`, `q`, `limit` | Newest first |

## Tests and CI
```bash
cd backend && pytest
cd streamlit && python -m pytest tests -q
```
Set `TEST_DATABASE_URL` to an empty, disposable database to test against PostgreSQL.

[The workflow](.github/workflows/ci.yml) runs backend tests on SQLite and PostgreSQL, Streamlit console tests, then starts the Docker stack and smoke tests it. To also publish images to GitHub Container Registry from `main`, set the repository variable `PUBLISH_IMAGES` to `true`. There is no server deployment.

## Limitations
| Data | Source |
|---|---|
| CPU, memory and their alerts | **Real** (psutil). In a container this may describe the Docker host or VM |
| Request rate, error rate, latency and their alerts | **Simulated** waveforms |
| Services, deployments, initial alerts and logs | **Simulated** seed data that does not change |

- Metric history is in memory: one hour at most, lost on restart.
- Run one API process only.
- No login. Compose binds to localhost; do not expose it to a network as is.
- No database migrations or log and alert cleanup, so the database grows over long runs.

## Layout
```
backend/app/{api,core,models,services}   API, settings, tables, sampler and rules
backend/tests/                           API, sampler and rule tests
streamlit/streamlit_app/app.py           Interactive console
streamlit/tests/                         Console tests
frontend/                                Legacy React dashboard
docs/                                    Design decisions and screenshots
.github/workflows/ci.yml                 CI/CD
compose.yaml                             Whole stack
```

## Progress
- [x] 1. Architecture and scaffold
- [x] 2. API, real and simulated metrics, storage
- [x] 3. Dashboard layout and themes
- [x] 4. Background sampling and charts
- [x] 5. Alerts, deployments, logs
- [x] 6. Tests, Docker Compose, CI/CD
- [x] 7. Screenshots, architecture diagram, polish
- [x] 8. Interactive Streamlit console (sidebar filters, KPI cards, blue bar charts, alert queue, log viewer) replacing React as the Compose/CI frontend
