"""Local configuration example.

Copy this file to `config.local.py` (which is gitignored) and fill in values.
Then run:

  python main.py --config_path config.local.py --branch_name main

Alternatively, keep using `config.py` and provide secrets via environment variables.
"""

AZURE_CONFIG = {
    "organization": "YOUR_ORG_NAME",
    "project": "YOUR_PROJECT_NAME",
    "pat": "YOUR_AZURE_DEVOPS_PAT",
}

LOGGING_CONFIG = {
    "log_level": "INFO",
    "log_to_file": True,
    "log_to_console": True,
    "log_dir": "logs",
    "log_filename": "artifact_release_tool",
    "log_filename_api": "artifact_release_api",
}

EXCEL_CONFIG = {
    "file_path": "Release-details.xlsx",
    "sheet_name": "Sheet1",
    "column_name": "Repositories",
    "output_file_path": "artifact_release_output.xlsx",
}
