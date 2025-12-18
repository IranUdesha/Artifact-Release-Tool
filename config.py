"""
Configuration file for Azure DevOps Artifact Release Tool
This file contains all the configurable parameters for the application.
"""

import os

# Azure DevOps Configuration
AZURE_CONFIG = {
    # You can set these via environment variables instead of editing this file.
    # - AZURE_DEVOPS_ORG
    # - AZURE_DEVOPS_PROJECT
    # - AZURE_DEVOPS_PAT
    "organization": os.getenv("AZURE_DEVOPS_ORG", "YOUR_ORG_NAME"),
    "project": os.getenv("AZURE_DEVOPS_PROJECT", "YOUR_PROJECT_NAME"),
    # Keep this empty in the repo; provide the real PAT via env var (recommended)
    "pat": os.getenv("AZURE_DEVOPS_PAT", "")
}


# Logging Configuration
LOGGING_CONFIG = {
    "log_level": "DEBUG",  # Options: DEBUG, INFO, WARNING, ERROR
    "log_to_file": True,
    "log_to_console": True,
    "log_dir": "logs",
    "log_filename": "artifact_release_tool",
    "log_filename_api": "artifact_release_api"
}

EXCEL_CONFIG = {
    # Path to the Excel input that contains release pipeline names.
    # Recommended: keep it relative (project-local) for portability.
    "file_path": os.getenv("ARTIFACT_RELEASE_EXCEL_PATH", "Release-details.xlsx"),
    "sheet_name": "Sheet1",
    "column_name": "Repositories",
    "output_file_path": os.getenv(
        "ARTIFACT_RELEASE_OUTPUT_PATH",
        "artifact_release_output.xlsx",
    )
}





