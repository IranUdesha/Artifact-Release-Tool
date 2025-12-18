import requests
import logging


logger = logging.getLogger(__name__)


class Pipeline:
    """
    Represents an Azure DevOps Release Pipeline with its properties.
    """
    
    def __init__(self, id=None, module_name=None, 
                 build_id=None, release_name=None, release_id=None, branch_name=None, pl_env_id=None):
        """
        Initialize Release Pipeline object.
        Args:
            id (int): Pipeline ID
            name (str): Pipeline Name
            module_name (str): Module Name
            build_id (int): Build ID associated with the pipeline
            release_name (str): Release Name
            release_id (int): Release ID
            branch_name (str): Branch Name
            pl_env_id (int): PL Release Environment ID (Stage ID)
        """
        self.module_name = module_name
        self.branch_name = branch_name
        self.build_id = build_id
        self.release_name = release_name
        self.release_id = release_id
        self.pl_env_id = pl_env_id
        
     
    def to_dict(self):
        """Convert pipeline object to dictionary"""
        return {
            'module_name': self.module_name,
            'build_id': self.build_id,
            'release_name': self.release_name,
            'release_id': self.release_id,
            'branch_name': self.branch_name,
            'pl_env_id': self.pl_env_id
        }
    def to_list(self):
        """Convert pipeline object to list"""
        return [
            self.module_name,
            self.build_id,
            self.release_name,
            self.release_id,
            self.branch_name,
            self.pl_env_id            
        ]
    
    

class release_api:
    def __init__(self, organization, project, pat):
        self.organization = organization
        self.project = project
        self.pat = pat
        self.session = requests.Session()
        self.session.auth = ("", pat)
        self.session.headers.update({"Content-Type": "application/json"})
        self.api_version = '7.0'
        self.base_url = f"https://vsrm.dev.azure.com/{organization}/{project}/_apis"

    def get_all_release_pipelines(self):
        """
        Get all release pipelines and return as Release Pipeline objects.
        
        Returns:
            list: List of Release Pipeline objects
        """
        url = f"{self.base_url}/release/definitions?api-version={self.api_version}"
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        
        data = response.json()       

        return data
    
    def get_all_release_info(self, definition_id,data_type,branch_name='main'):
        """
        Get detailed information about a specific release by its ID and the type of data to expand.
        
        Args:
            definition_id (int): The ID of the release pipeline.
            data_type (str): The type of data to expand in the response.
                             (e.g.: 'none', 'environments', 'artifacts', 'approvals','manualInterventions'. 'variables','tags',)
        
        Returns:
            dict: Detailed information about the release.
        """
        url = f"{self.base_url}/release/releases?definitionId={definition_id}&$expand={data_type}&sourceBranchFilter=refs/heads/{branch_name}&api-version={self.api_version}"
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        return data
    
    def get_branch_name(self, release_id):
        """
        Get the branch name and Build ID associated with a specific release ID.
        
        Args:
            release_id (int): The ID of the release pipeline.
        
        Returns:
            dict: Detailed information about the release.
        """
        url = f"{self.base_url}/release/releases/{release_id}?api-version={self.api_version}"
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        return data
    
    def get_specific_release(self, release_id, expand_data=None):
        """
        Get detailed information about a specific release by its ID.
        
        Args:
            release_id (int): The ID of the release.
            expand_data (str): The type of data to expand in the response.
                              (e.g.: 'none', 'environments', 'artifacts', 'approvals', 'manualInterventions', 'variables', 'tags')
        
        Returns:
            dict: Detailed information about the release.
        """
        url = f"{self.base_url}/release/releases/{release_id}"
        if expand_data:
            url += f"?$expand={expand_data}"
        url += f"{'&' if expand_data else '?'}api-version={self.api_version}"
        
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        
        return response.json()
    
    
    def trigger_stage(self,release_id, env_id):
        """
        Trigger a specific stage in a release pipeline.
        
        Args:
            release_id (int): The ID of the release.
            stage_id (int): The ID of the stage to trigger.
            
        Returns:
            dict: Response from the API after triggering the stage.
        """
        url = f"{self.base_url}/release/releases/{release_id}/environments/{env_id}?api-version={self.api_version}"
        body = {
            "status": "inProgress"
        }
        response = self.session.patch(url, json=body, timeout=30)
        response.raise_for_status()
        return response.json()
    
    def stage_status(self, release_id, env_id):
        """
        Get the status of a specific stage in a release pipeline.
        
        Args:
            release_id (int): The ID of the release.
            stage_id (int): The ID of the stage.
            
        Returns:
            dict: Status information of the specified stage.
        """
        url = f"{self.base_url}/release/releases/{release_id}/environments/{env_id}?api-version={self.api_version}"
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        return response.json()
    
    