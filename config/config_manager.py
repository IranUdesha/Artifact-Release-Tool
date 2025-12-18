"""
Configuration Manager for Artifacts Release Tool.
Reads, validates, and manages configuration from config.py and environment variables.
"""
import os
import importlib.util
from pathlib import Path
from .validators import (
    validate_python_file,
    validate_azure_config,
    validate_logging_config,
    validate_excel_config
)

# Load config.py from parent directory using importlib to avoid circular import
def _load_config_file(path=None):
    """Load config.py file from parent directory or specified path"""
    if path is not None:
        config_path = path
        # Validate the provided path using validator
        validate_python_file(config_path)
    else:
        parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_path = os.path.join(parent_dir, 'config.py')
    
    spec = importlib.util.spec_from_file_location("app_config", config_path)
    
    if spec is None:
        raise ImportError(f"Failed to load config file from: {config_path}. Ensure it's a valid Python file.")
    
    config_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config_module)
    
    return config_module

# Load configuration from config.py
try:
    _config_module = _load_config_file()
    AZURE_CONFIG = _config_module.AZURE_CONFIG
    LOGGING_CONFIG = _config_module.LOGGING_CONFIG
    EXCEL_CONFIG = _config_module.EXCEL_CONFIG
    
except Exception as e:
    raise ImportError(f"Error loading config.py: {e}")


class ConfigManager:
    """Manages and validates application configuration"""
    
    def __init__(self, config_path=None):
        """Initialize configuration manager and load settings"""
        # Load config from specified path or default location
        if config_path:
            config_module = _load_config_file(config_path)
            self._azure_config = config_module.AZURE_CONFIG
            self._logging_config = config_module.LOGGING_CONFIG
        else:
            self._azure_config = AZURE_CONFIG
            self._logging_config = LOGGING_CONFIG
        
        self._excel_config = self._get_excel_config()
        self._validate_all()
    
    def _get_excel_config(self):
        """Get Excel file configuration"""

        return {
            'file_path': EXCEL_CONFIG['file_path'],
            'sheet_name': EXCEL_CONFIG['sheet_name'],
            'column_name': EXCEL_CONFIG['column_name'],
            'output_file_path': EXCEL_CONFIG['output_file_path']
        }
    
    def _validate_all(self):
        """Validate all configuration settings"""
        errors = []
        
        # Validate Azure configuration using validator
        errors.extend(validate_azure_config(self._azure_config))
        
        # Validate logging configuration using validator
        errors.extend(validate_logging_config(self._logging_config))
        
        # Validate Excel configuration using validator
        errors.extend(validate_excel_config(self._excel_config))
        
        if errors:
            error_message = "Configuration validation failed:\n" + "\n".join(f"  - {err}" for err in errors)
            raise ValueError(error_message)
    
    # Getters for configuration sections
    
    @property
    def azure_config(self):
        """Get Azure DevOps configuration"""
        return self._azure_config.copy()
    
    @property
    def logging_config(self):
        """Get logging configuration"""
        return self._logging_config.copy()
    
    @property
    def excel_config(self):
        """Get Excel file configuration"""
        return self._excel_config.copy()
    
    # Convenience methods
    
    def get_azure_organization(self):
        """Get Azure organization name"""
        return self._azure_config['organization']
    
    def get_azure_project(self):
        """Get Azure project name"""
        return self._azure_config['project']
    
    def get_azure_pat(self):
        """Get Azure Personal Access Token"""
        return self._azure_config['pat']
    
    def get_log_level(self):
        """Get logging level"""
        return self._logging_config['log_level']
    
    def get_log_dir(self):
        """Get log directory path"""
        return self._logging_config['log_dir']
    
    def should_log_to_file(self):
        """Check if logging to file is enabled"""
        return self._logging_config.get('log_to_file', True)
    
    def should_log_to_console(self):
        """Check if logging to console is enabled"""
        return self._logging_config.get('log_to_console', True)
    
    def get_excel_file_path(self):
        """Get Excel file path"""
        return self._excel_config['file_path']
    
    def get_excel_sheet_name(self):
        """Get Excel sheet name"""
        return self._excel_config['sheet_name']
    
    def get_excel_column_name(self):
        """Get Excel column name"""
        return self._excel_config['column_name']
    
    def display_config_summary(self):
        """Display configuration summary (without sensitive data)"""
        summary = {
            'Azure Organization': self.get_azure_organization(),
            'Azure Project': self.get_azure_project(),
            'Log Level': self.get_log_level(),
            'Log to File': self.should_log_to_file(),
            'Log to Console': self.should_log_to_console(),
            'Log Directory': self.get_log_dir(),
            'Excel File': self.get_excel_file_path(),
            'Excel Sheet': self.get_excel_sheet_name(),
            'Excel Column': self.get_excel_column_name()
        }
        return summary


# Singleton instance
_config_manager_instance = None


def get_config_manager(config_path=None):
    """Get or create the ConfigManager singleton instance"""
    global _config_manager_instance
    if _config_manager_instance is None:
        _config_manager_instance = ConfigManager(config_path=config_path)
    return _config_manager_instance
