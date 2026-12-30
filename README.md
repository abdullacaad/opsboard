# OpsBoard

A DevOps operations dashboard that runs entirely on your machine: service health, live metrics, threshold alerts, deployment history and logs. No cloud account or payment card.

![Overview in light mode](docs/screenshots/overview-light.png)

| Metrics, dark mode | Alerts and deployments | Mobile |
|---|---|---|
| ![Metric charts](docs/screenshots/metrics-dark.png) | ![Alerts and deployments](docs/screenshots/operations-light.png) | ![Mobile layout](docs/screenshots/mobile-dark.png) |

## Features
- CPU, memory, request rate, error rate and latency charts over 5, 15 or 60 minutes
- Service health cards, deployment timeline, log viewer with level filter and search
- Threshold alert rules that fire and resolve on their own, and write log events
- Dark and light mode, remembered between visits; responsive layout
- Clearly labelled demo data if the API is unreachable

## Architecture
```mermaid
flowchart LR
  B[Browser] --> W["nginx (Docker) or Vite (local)"]
  W -->|static files| UI[React dashboard]
  W -->|/api| API[FastAPI]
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

**Stack:** React, Vite, Tailwind CSS, Recharts, FastAPI, SQLAlchemy, psutil, pytest, Vitest, Docker Compose, GitHub Actions.

## Run with Docker
```bash
docker compose up --build
```
Open http://localhost:8080. Stop with `docker compose down` (add `-v` to delete the data).

### PostgreSQL profile
Copy `.env.example` to `.env`, uncomment `POSTGRES_PASSWORD` and `COMPOSE_DATABASE_URL`, then:
```bash
docker compose --profile postgres up --build
```
The password is applied when the database volume is first created.

## Run locally
Needs Python 3.11+ and Node 22.22.2+.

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
cd frontend
npm install
npm run dev                      # http://localhost:5173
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
cd frontend && npm test && npm run build
```
Set `TEST_DATABASE_URL` to an empty, disposable database to test against PostgreSQL.

[The workflow](.github/workflows/ci.yml) runs backend tests on SQLite and PostgreSQL, frontend tests and build, then starts the Docker stack and smoke tests it. To also publish images to GitHub Container Registry from `main`, set the repository variable `PUBLISH_IMAGES` to `true`. There is no server deployment.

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
frontend/src/{components,hooks,lib,test} Dashboard and tests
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
