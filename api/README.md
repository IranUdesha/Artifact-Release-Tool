# Artifact Release Tool API (FastAPI)

This folder contains the **FastAPI** wrapper around the same core logic used by the CLI. Clients can POST a list of module/pipeline names and a branch name, and the API returns the latest RC-succeeded release details per module.

## What the API does

`POST /pipelines/scan`:
- Accepts a list of `module_names` (Release pipeline names) and `branch_name`
- Uses the same scanning logic as the CLI (`services/release_service.py`)
- Returns (per module): build id, release id/name, branch name, and PL environment id

## Endpoints

- `GET /health`
  - Returns `{ "status": "ok" }`

- `POST /pipelines/scan`
  - Request body: `ScanPipelinesRequest`
  - Response body: `ScanPipelinesResponse`

### Request schema

```json
{
  "module_names": ["HRM-ALERTS", "HRM-REPORTS"],
  "branch_name": "main"
}
```

### Response schema

```json
{
  "items": [
    {
      "module_name": "HRM-ALERTS",
      "build_id": "20251217.3",
      "release_name": "HRM-ALERTS-Release-1234",
      "release_id": 1234,
      "branch_name": "main",
      "pl_env_id": 56
    }
  ]
}
```

## Project structure

```text
api/
  __init__.py
  app.py       # FastAPI app instance
  routes.py    # /health + /pipelines/scan
  schemas.py   # Pydantic request/response models
```

### Request/response flow

Azure DevOps Repos Markdown does not render Mermaid diagrams in repo README files.
This flow is provided as an image so it displays correctly in Azure DevOps.

![API request flow](../../docs/diagrams/api-flow.svg)

## Prerequisites

- Python 3.10+
- `fastapi` and `uvicorn` installed (see `requirements.txt`)
- Working Azure DevOps configuration in `src/config.py` (or alternate config path if you add that behavior)

### Logging notes

The API initializes logging using `services/logger_config.py`. Logs will appear:
- In the terminal that runs Uvicorn (if console logging is enabled)
- In `logs/` (if file logging is enabled)

## Install

From the `Artifact-Release-Tool` folder:

```powershell
Set-Location "D:\PHR-DevOps\PHR-DevOps\Artifact-Release-Tool"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r .\requirements.txt
```

## Run locally
From the `Artifact-Release-Tool` folder:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```

If you still get `ModuleNotFoundError: No module named 'api'`, it almost always means you ran the command from a different working directory. Run it like this (two lines):

```powershell
Set-Location "D:\PHR-DevOps\PHR-DevOps\Artifact-Release-Tool"
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```

Then open:
- Health: `http://127.0.0.1:8000/health`
- Docs UI (Swagger): `http://127.0.0.1:8000/docs`

## Call the API (PowerShell examples)

### Health check
```powershell
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/health"
```

### Scan pipelines
```powershell
$body = @{ 
  module_names = @("HRM-ALERTS", "HRM-REPORTS")
  branch_name  = "main"
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:8000/pipelines/scan" `
  -ContentType "application/json" `
  -Body $body
```

## Hosting guidance (minimal)

- For a LAN-accessible server:
  - Use `--host 0.0.0.0` and a chosen `--port`
  - Ensure Windows Firewall allows inbound traffic on that port

Example:
```powershell
python -m uvicorn api.app:app --app-dir .\src --host 0.0.0.0 --port 8000
```

For production hardening (TLS, auth, rate limiting), put it behind a reverse proxy (IIS/NGINX) and restrict access.

## Things to consider before running

- PAT permissions must allow reading release definitions/releases/artifacts
- Environment names are hard-coded in the service:
  - `RC Release`
  - `PL Release`
- Release scanning can be slow for large module lists because it performs multiple Azure DevOps REST calls

## Troubleshooting

- **Uvicorn exits immediately**
  - Ensure you run with `--app-dir .\src` from the `Artifact-Release-Tool` folder
  - Ensure `src/api/routes.py` has no invalid imports

- **No logs in terminal**
  - Confirm `LOGGING_CONFIG["log_to_console"]` is `True`
  - Confirm `LOGGING_CONFIG["log_level"]` is not too restrictive

- **422 Unprocessable Entity**
  - Your JSON body doesn’t match the schema. Ensure you send:
    - `module_names`: array of strings
    - `branch_name`: string
