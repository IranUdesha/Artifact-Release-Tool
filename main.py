import pandas as pd
import argparse
from services.logger_config import setup_logging
from services.excel_config import get_release_pipeline_names
from services.args_config import parse_arguments
from config import get_config_manager
from classes.devops import release_api, Pipeline
import json
from services.release_service import collect_latest_rc_succeeded_pipelines

logger = None

def deploy_stage(client, release_id, env_id):
    """Deploy a specific stage (environment) in a release"""
    try:
        #Check the status of the stage before triggering deployment
        status = client.stage_status(release_id, env_id)
        if status['status'].lower() == 'inProgress' or status['status'].lower() == 'queued' or status['status'].lower() == 'succeeded':
            logger.info(f"Environment ID '{env_id}' for release ID '{release_id}' is already triggered. Current status: {status['status']}")
            return True
        else:
        
            logger.info(f"Deploying Environment ID '{env_id}' for release ID '{release_id}'")
            client.trigger_stage(release_id, env_id)
            logger.info(f"Successfully triggered deployment for environment ID '{env_id}' in release ID '{release_id}'")
            return True
    except Exception as e:
        logger.error(f"Error deploying environment ID '{env_id}' for release ID '{release_id}': {e}")
        return False

def export_to_excel(data, file_path):
    """Export data to an Excel file"""
    try:
        # Support exporting a list of objects (e.g., Pipeline instances)
        # by converting them into a list of dictionaries first.
        if isinstance(data, list) and data:
            first_item = data[0]
            if not isinstance(first_item, dict):
                normalized = []
                for item in data:
                    if hasattr(item, 'to_dict'):
                        normalized.append(item.to_dict())
                    elif hasattr(item, '__dict__'):
                        normalized.append(dict(item.__dict__))
                    else:
                        raise TypeError(f"Unsupported item type for Excel export: {type(item)}")
                data = normalized

        df = pd.DataFrame(data)
        rename_map = {
            'build_id': 'Build ID',
            'module_name': 'Module Name',
            'release_id': 'Release ID',
            'release_name': 'Release Name',
            'branch_name': 'Branch Name',
            'pl_env_id': 'PL Environment ID'
        }
        df.rename(columns=rename_map, inplace=True)
        
        columns_order = ['Module Name','Branch Name', 'Build ID', 'Release Name', 'Release ID', 'PL Environment ID']
        df = df[columns_order]
        
        df.to_excel(file_path, index=False)
        logger.info(f"Data successfully exported to Excel file at: {file_path}")
    except Exception as e:
        logger.error(f"Error exporting data to Excel file: {e}" )
        exit(1)
        


#main
def main():
    
    # Get Input Arguments
    args = parse_arguments()

    # Initialize configuration manager (validates config on creation)
    config_manager = get_config_manager(config_path=args.config_path)

    # Setup logging using validated configuration
    global logger
    logging_config = config_manager.logging_config
    logger = setup_logging(
        log_level=logging_config['log_level'],
        log_to_file=logging_config['log_to_file'],
        log_to_console=logging_config['log_to_console'],
        log_dir=logging_config['log_dir'],
        log_filename=logging_config['log_filename']
    )
        
    try:
        logger.info("Initiating Artifacts Release Tool")
        
        # Display configuration summary (optional - for debugging)
        config_summary = config_manager.display_config_summary()
        logger.debug("Configuration Summary:")
        for key, value in config_summary.items():
            logger.debug(f"  {key}: {value}")
        logger.info("")
        
        
        # Get Excel configuration from config manager
        excel_config = config_manager.excel_config
        
        # Get release pipelines information from Excel
        module_pipelines = get_release_pipeline_names(
            excel_file_path=excel_config['file_path'],
            sheet_name=excel_config['sheet_name'],
            column_name=excel_config['column_name'],
            logger=logger,
        )
        
        # logger.info(f"Found {len(release_pipelines)} repositories")
        logger.info(f"Release Pipeline List: \n {module_pipelines}") 
        
        # Get the Created Release Instance 
        release_pipelines = release_api(
            organization=config_manager.azure_config['organization'],
            project=config_manager.azure_config['project'],
            pat=config_manager.azure_config['pat']
        )   
              
        # Get all release pipelines info from Azure DevOps and get definition ID of the specified pipeline. 
        # Core release-scanning logic extracted out of main() for reuse (CLI + APIs)
        pipeline_data = collect_latest_rc_succeeded_pipelines(
            client=release_pipelines,
            pipeline_names=module_pipelines,
            branch_name=args.branch_name,
            logger=logger
            
        )
      
        print("")
        print("Pipeline Details:")
        for record in pipeline_data:
            
            logger.debug(f"Processing pipeline record: {record.to_dict()}")
            # Trigger the PL Release stage deployment
            deploy_success = deploy_stage(release_pipelines, record.release_id, record.pl_env_id)
            # print("Status of PL Release Deployment: ", deploy_success)
            logger.info("")
        
        # Export pipeline data to Excel
        excel_output_path = excel_config.get('output_file_path', 'pipeline_release_data.xlsx')
        export_to_excel(
            data=pipeline_data,
            file_path=excel_output_path
        )
        
        
        logger.info("")    
        logger.info("Application completed successfully")
        
    except Exception as e:
        logger.error(f"Application failed: {e}", exc_info=True)
        raise
    
if __name__ == "__main__":
    main()