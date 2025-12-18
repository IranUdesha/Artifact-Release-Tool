from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ScanPipelinesRequest(BaseModel):
	"""Request body for scanning release pipelines.

	Clients send the list of module/pipeline names they care about.
	"""

	module_names: List[str] = Field(..., min_length=1, description="Release pipeline names (modules) to scan ['HRM-ALERTS','HRM-REPORTS', ...]")
	branch_name: str = Field('main', min_length=1, description="Branch name, e.g. 'main' or 'Releases/Version_10.1000.0'")


class PipelineRecord(BaseModel):
	module_name: str
	build_id: Optional[str] = None
	release_name: str
	release_id: int
	branch_name: str
	pl_env_id: int


class ScanPipelinesResponse(BaseModel):
	items: List[PipelineRecord]

