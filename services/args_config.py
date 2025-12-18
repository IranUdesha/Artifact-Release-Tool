import argparse

def parse_arguments():
    """Parse command-line arguments"""
    parser = argparse.ArgumentParser(description="Artifacts Release Tool",
                                     epilog="Thank you for using Artifacts Release Tool..!")
    
    parser.add_argument(
        '--config_path', 
        type=str, 
        default=None,
        help='Path to the config.py file (optional)'
        )
    parser.add_argument(
        '--branch_name', 
        type=str,
        required=True,
        help='Branch name to create the release from (e.g., main, Releases/Version_10.1000.0)'
    )
    return parser.parse_args()

