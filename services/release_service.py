from __future__ import annotations

from typing import List, Optional, Tuple

from classes.devops import Pipeline


def _find_rc_and_pl_env_ids(environments: list[dict]) -> Tuple[bool, Optional[int], Optional[int]]:
    """Return (rc_succeeded, rc_env_id, pl_env_id) from a release environments list."""
    rc_release_succeeded = False
    pl_release_env_id: Optional[int] = None
    # rc_release_env_id: Optional[int] = None

    # Convert to lookup table to avoid an inner loop of conditionals.
    # Get All Environment Details of The Release
    env_by_name = {env.get('name'): env for env in environments}


    rc = env_by_name.get('RC Release')
    if rc and rc.get('status') == 'succeeded':
        rc_release_succeeded = True

    pl = env_by_name.get('PL Release')
    if pl:
        pl_release_env_id = pl.get('id')

    return rc_release_succeeded, pl_release_env_id


def _extract_build_id_from_release(release_details: dict, pipeline_name: str) -> Optional[str]:
    """Extract build id/number from expanded release artifacts."""
    for artifact in release_details.get('artifacts', []) or []:
        try:
            definition_name = artifact['definitionReference']['definition']['name']
            if pipeline_name in definition_name:
                # version.name is typically the build number; if you want buildId, use version.id when available.
                version = artifact['definitionReference']['version']
                
                #Return the Build ID
                return version.get('name')
        except Exception:
            # Skip malformed artifact entries
            continue

    return None


def collect_latest_rc_succeeded_pipelines(
    client,
    pipeline_names: List[str],
    branch_name: str,
    logger=None,
) -> List[Pipeline]:
    """
    For each release definition matching `pipeline_names`, find the latest release (newest-first)
    where RC Release succeeded, collect the PL env id, and fetch the build id from artifacts.

    Returns a list of Pipeline objects.
    """
    pipeline_data: List[Pipeline] = []

    all_release_pipelines = client.get_all_release_pipelines()

    # speed/readability: set membership is O(1)
    pipeline_names_set = set(pipeline_names)

    for release_pipeline in all_release_pipelines.get('value', []):
        name = release_pipeline.get('name')
        if name not in pipeline_names_set:
            continue

        all_releases = client.get_all_release_info(
            definition_id=release_pipeline['id'],
            data_type='environments',
            branch_name=branch_name,
        )

        if logger:
            logger.info(
                f"Release Pipeline: {name} - Total Releases: {all_releases.get('count')} for branch '{branch_name}' where RC succeeded"
            )

        # assume API returns newest-first; stop at first matching release
        for r in all_releases.get('value', []):
            rc_ok, pl_env_id = _find_rc_and_pl_env_ids(r.get('environments', []))
            
            # Check if both RC succeeded and PL env ID is found
            if not (rc_ok and pl_env_id):
                continue 

            # Fetch artifacts only for the chosen release (minimize API calls)
            release_details = client.get_specific_release(
                release_id=r['id'],
                expand_data='artifacts',
            )
            build_id = _extract_build_id_from_release(release_details, pipeline_name=name)

            pipeline_data.append(
                Pipeline(
                    build_id=build_id,
                    module_name=name,
                    release_id=r['id'],
                    release_name=r['name'],
                    branch_name=branch_name,
                    pl_env_id=pl_env_id,
                )
            )
            break

    return pipeline_data
