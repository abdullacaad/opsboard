# OpsBoard — Streamlit DevOps Console

Replacement Streamlit frontend for the existing OpsBoard FastAPI backend.

## Run locally

```bash
pip install -r requirements.txt
export API_BASE_URL="http://localhost:8000"   # optional; defaults to http://localhost:8000
streamlit run streamlit_app/app.py
```

If the FastAPI backend is unreachable, the console automatically switches to **simulated/demo data** with a clear banner badge.

## Run with Docker

```bash
docker build -t opsboard-streamlit .
docker run --rm -p 8501:8501 -e API_BASE_URL="http://host.docker.internal:8000" opsboard-streamlit
```

## Run tests

```bash
pytest -q
```
