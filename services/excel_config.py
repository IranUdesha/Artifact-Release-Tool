import logging

import pandas as pd


def get_release_pipeline_names(
    excel_file_path: str,
    sheet_name: str = 'Pipelines',
    column_name: str = 'PipelineName',
    logger=None,
) -> list:
    """Read release pipeline names from an Excel file and return them as a list."""
    log = logger or logging.getLogger(__name__)

    try:
        log.info(f"Reading Excel file: {excel_file_path}")
        df = pd.read_excel(excel_file_path, sheet_name=sheet_name)

        # Strip whitespace from column names
        df.columns = df.columns.str.strip()

        log.debug(f"Looking for '{column_name}' column in sheet '{sheet_name}'")
        log.debug(f"Available columns: {df.columns.tolist()}")

        if column_name not in df.columns.tolist():
            error_msg = (
                f"'{column_name}' column not found in sheet '{sheet_name}'. "
                f"Available columns: {df.columns.tolist()}"
            )
            log.error(error_msg)
            raise ValueError(error_msg)

        pipeline_names = df[column_name].dropna().astype(str).tolist()
        log.info(f"Successfully retrieved {len(pipeline_names)} items from column '{column_name}'")
        return pipeline_names

    except Exception as e:
        log.error(f"Error reading pipeline names from Excel file: {e}", exc_info=True)
        return []
