from __future__ import annotations

from functools import lru_cache

from fastapi import APIRouter

from api.schemas import ScanPipelinesRequest, ScanPipelinesResponse, PipelineRecord
from classes.devops import release_api
from config import get_config_manager
from services.logger_config import setup_logging
from services.release_service import collect_latest_rc_succeeded_pipelines


router = APIRouter()


@lru_cache(maxsize=1)
def _get_logger_and_config():
	# Create config manager (validates config) and configure logger
	# Avoid hard-coded/relative config paths. ConfigManager already knows how to locate
	# the repo-root `config.py` by default.
	config_manager = get_config_manager()
	logging_config = config_manager.logging_config
	logger = setup_logging(
		log_level=logging_config['log_level'],
		log_to_file=logging_config['log_to_file'],
		log_to_console=logging_config['log_to_console'],
		log_dir=logging_config['log_dir'],
		log_filename=logging_config['log_filename_api'],
	)
	logger.info('API logger initialized')

	return logger, config_manager


@router.get('/health')
def health():
	return {'status': 'ok'}


@router.post('/pipelines/scan', response_model=ScanPipelinesResponse)
def scan_pipelines(payload: ScanPipelinesRequest):
	"""Scan release pipelines and return the latest RC-succeeded release details.

	Client sends a list of pipeline/module names. Server returns the same data that the CLI
	builds in main(): release id/name, build id, and PL environment id.
	"""

	logger, config_manager = _get_logger_and_config()

	client = release_api(
		organization=config_manager.azure_config['organization'],
		project=config_manager.azure_config['project'],
		pat=config_manager.azure_config['pat'],
	)
	logger.info('Scan request: %d module(s), branch=%s', len(payload.module_names), payload.branch_name)
	pipeline_objects = collect_latest_rc_succeeded_pipelines(
		client=client,
		pipeline_names=payload.module_names,
		branch_name=payload.branch_name,
		logger=logger,
	)

	logger.info('Scan completed: %d pipeline(s) found', len(pipeline_objects))
	items = [PipelineRecord(**p.to_dict()) for p in pipeline_objects]
	return ScanPipelinesResponse(items=items)

