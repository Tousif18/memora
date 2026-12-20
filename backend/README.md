# Memora API

The initial backend foundation uses FastAPI and exposes a liveness endpoint.

## Requirements

- Python 3.12 or newer
- pip

## Setup (Windows PowerShell)

From the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
Copy-Item backend/.env.example backend/.env
```

The current configuration reads optional values from the process environment. The
example file documents the names; loading a dotenv file is not configured yet.

## Run

From the repository root:

```powershell
$env:PYTHONPATH = "backend"
python -m uvicorn app.main:app --app-dir backend --reload
```

Open the interactive API documentation at http://127.0.0.1:8000/docs and the
liveness endpoint at http://127.0.0.1:8000/health.

## Test

```powershell
$env:PYTHONPATH = "backend"
python -m pytest backend/tests
```

The health endpoint confirms that the API process responds. It does not yet
validate database, authentication, AI-provider, or notification dependencies.
