"""
Validation functions for configuration parameters.
Contains all validation logic for config files, paths, and settings.
"""
import os


_AZURE_PLACEHOLDER_LITERALS = {'<PAT>', '<TOKEN>', '<ORG>', '<PROJECT>'}


def _is_placeholder_value(value) -> bool:
    v = ('' if value is None else str(value)).strip()
    return (not v) or v.upper().startswith('YOUR_') or v in _AZURE_PLACEHOLDER_LITERALS


def _azure_missing_field_message(field: str) -> str:
    if field == 'pat':
        return "Azure config field 'pat' is missing. Set AZURE_DEVOPS_PAT or provide it via --config_path."
    env_name = f"AZURE_DEVOPS_{field.upper()}"
    return (
        f"Azure config field '{field}' is missing or still a placeholder. "
        f"Set {env_name} or update config."
    )


def validate_file_path(file_path, file_type="file"):
    """
    Validate that a file path exists and is accessible.
    
    Args:
        file_path: Path to validate
        file_type: Type description for error messages (e.g., "config", "Excel")
    
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If path is invalid
    """
    if not file_path:
        raise ValueError(f"{file_type} path cannot be empty")
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"{file_type} file not found at: {file_path}")
    
    if not os.path.isfile(file_path):
        raise ValueError(f"{file_type} path must be a file, not a directory: {file_path}")


def validate_python_file(file_path):
    """
    Validate that a file is a Python file.
    
    Args:
        file_path: Path to the Python file
    
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is not a Python file
    """
    validate_file_path(file_path, "Python config")
    
    if not file_path.endswith('.py'):
        raise ValueError(f"Config file must be a Python file (.py), got: {file_path}")


def validate_excel_file(file_path):
    """
    Validate that a file is an Excel file.
    
    Args:
        file_path: Path to the Excel file
    
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is not an Excel file
    """
    validate_file_path(file_path, "Excel")
    
    valid_extensions = ('.xlsx', '.xls', '.xlsm', '.xlsb')
    if not file_path.lower().endswith(valid_extensions):
        raise ValueError(f"Excel file must have a valid extension {valid_extensions}, got: {file_path}")


def validate_log_level(log_level):
    """
    Validate logging level.
    
    Args:
        log_level: Logging level to validate
    
    Returns:
        str: Uppercase log level
    
    Raises:
        ValueError: If log level is invalid
    """
    valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    log_level_upper = str(log_level).upper()
    
    if log_level_upper not in valid_log_levels:
        raise ValueError(f"Invalid log_level '{log_level}'. Must be one of: {', '.join(valid_log_levels)}")
    
    return log_level_upper


def validate_azure_config(config_dict):
    """
    Validate Azure DevOps configuration dictionary.
    
    Args:
        config_dict: Dictionary containing Azure configuration
    
    Returns:
        list: List of validation error messages (empty if valid)
    """
    errors = []
    
    required_fields = ['organization', 'project', 'pat']
    for field in required_fields:
        if field not in config_dict:
            errors.append(f"Missing required Azure config field: '{field}'")
            continue

        value = config_dict.get(field)
        if _is_placeholder_value(value):
            errors.append(_azure_missing_field_message(field))
    
    # Validate PAT token format (basic check)
    pat = config_dict.get('pat')
    if pat and (not _is_placeholder_value(pat)) and len(str(pat)) < 20:
        errors.append("Azure PAT token seems too short (minimum 20 characters)")
    
    return errors


def validate_logging_config(config_dict):
    """
    Validate logging configuration dictionary.
    
    Args:
        config_dict: Dictionary containing logging configuration
    
    Returns:
        list: List of validation error messages (empty if valid)
    """
    errors = []
    
    # Validate log level
    try:
        validate_log_level(config_dict.get('log_level', ''))
    except ValueError as e:
        errors.append(str(e))
    
    if 'log_to_file' not in config_dict:
        errors.append("Missing required logging config field: 'log_to_file'")
    
    if 'log_to_console' not in config_dict:
        errors.append("Missing required logging config field: 'log_to_console'")
    
    if 'log_dir' not in config_dict or not config_dict['log_dir']:
        errors.append("Missing or empty logging config field: 'log_dir'")
    
    return errors


def validate_excel_config(config_dict):
    """
    Validate Excel file configuration dictionary.
    
    Args:
        config_dict: Dictionary containing Excel configuration
    
    Returns:
        list: List of validation error messages (empty if valid)
    """
    errors = []
    
    excel_file = config_dict.get('file_path', '')
    
    try:
        if excel_file:
            validate_excel_file(excel_file)
    except (FileNotFoundError, ValueError) as e:
        errors.append(str(e))
    
    if not config_dict.get('sheet_name'):
        errors.append("Excel sheet_name cannot be empty")
    
    if not config_dict.get('column_name'):
        errors.append("Excel column_name cannot be empty")
    
    return errors


def validate_string_not_empty(value, field_name):
    """
    Validate that a string value is not empty.
    
    Args:
        value: Value to validate
        field_name: Name of the field for error messages
    
    Raises:
        ValueError: If value is empty or None
    """
    if not value or not str(value).strip():
        raise ValueError(f"{field_name} cannot be empty")
