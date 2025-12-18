# Artifact Release Tool

A small Python tool that scans **Azure DevOps Release Pipelines** for the latest release where the **"RC Release"** stage succeeded, then triggers the **"PL Release"** stage for that release.

It can be used in two ways:
- **CLI (main.py)**: reads pipeline/module names from an Excel file, scans Azure DevOps, triggers PL stage, and exports results to Excel.
- **FastAPI (api/)**: exposes the same scan logic over HTTP.

---

## What this project does

For each release pipeline name (module) you provide:
1. Fetch the release definition from Azure DevOps.
2. List releases for the requested branch (`refs/heads/<branch>`).
3. Pick the latest release where the environment named **"RC Release"** has status `succeeded`.
4. Find the environment id of **"PL Release"**.
5. Read the build number from the release artifacts.
6. (CLI only) Trigger the **PL Release** environment for that release.
7. Export results to an Excel output file.

---

## Project structure

```text
Artifact-Release-Tool/
  main.py                 # CLI entrypoint
  config.py               # Non-secret defaults (uses env vars for secrets)
  requirements.txt

  api/                    # FastAPI wrapper
    app.py
    routes.py
    schemas.py
    README.md

  classes/
    devops.py             # Azure DevOps REST client + Pipeline model

  config/
    config_manager.py     # Loads config.py (or --config_path), validates, provides accessors
    validators.py

  services/
    args_config.py        # CLI args
    excel_config.py       # Reads module/pipeline names from Excel
    logger_config.py      # Logging setup
    release_service.py    # Core scan logic (shared by CLI + API)
```

---

## Requirements

- Windows / macOS / Linux
- Python **3.10+** (recommended)
- Azure DevOps **Personal Access Token (PAT)** with permissions to read releases/definitions/artifacts and trigger environments
- An Excel file that contains your release pipeline names

Python packages are listed in `requirements.txt`:
- `pandas`, `openpyxl` (Excel I/O)
- `requests` (Azure DevOps REST API)
- `fastapi`, `uvicorn` (API mode)

---

## Before you run

### 1) Create a PAT in Azure DevOps
Create a PAT and keep it secret. Recommended scopes typically include access to Releases.

Important: **never commit your PAT into Git**.

### 2) Configure environment variables (recommended)
This repo ships with safe defaults and expects secrets via env vars.

Set these in PowerShell:

```powershell
$env:AZURE_DEVOPS_ORG = "YOUR_ORG_NAME"
$env:AZURE_DEVOPS_PROJECT = "YOUR_PROJECT_NAME"
$env:AZURE_DEVOPS_PAT = "YOUR_PAT"
```

Optional:

```powershell
$env:ARTIFACT_RELEASE_EXCEL_PATH = "Release-details.xlsx"
$env:ARTIFACT_RELEASE_OUTPUT_PATH = "artifact_release_output.xlsx"
```

You can also copy `.env.example` to `.env`, but note: this project does not auto-load `.env` files unless you export them into your shell environment.

### 3) Prepare the Excel input
By default the tool reads `Release-details.xlsx`.

- Sheet name: `Sheet1`
- Column name: `Repositories`
- Each cell in that column should contain a release pipeline name (module), for example:
  - `HRM-ALERTS`
  - `HRM-REPORTS`

---

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

## Run (CLI)

CLI requires a branch name:

```powershell
python main.py --branch_name main
```

Optional: use a local config file (gitignored) instead of env vars:

```powershell
Copy-Item .\config.local.example.py .\config.local.py
# edit config.local.py with your values
python main.py --config_path .\config.local.py --branch_name main
```

Output:
- Triggers PL stage for each matching pipeline/release
- Writes an Excel file (default: `artifact_release_output.xlsx`)

---

## Run (API)

Start the FastAPI server:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```

Endpoints:
- `GET http://127.0.0.1:8000/health`
- `POST http://127.0.0.1:8000/pipelines/scan`

Example request body:

```json
{
  "module_names": ["HRM-ALERTS", "HRM-REPORTS"],
  "branch_name": "main"
}
```

---

## Notes / assumptions

- The release environment names are currently expected to be exactly:
  - `RC Release`
  - `PL Release`
- If your environment names differ, update the lookup in `services/release_service.py`.

---

## Security notes

- This repository intentionally keeps `config.py` **non-sensitive** and reads the PAT from `AZURE_DEVOPS_PAT`.
- If you previously committed a PAT to Git, **revoke it immediately** in Azure DevOps and create a new one.
