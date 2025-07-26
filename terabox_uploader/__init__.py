# terabox_uploader/__init__.py
import os
import sys

# Ensure the package directory is in the path for internal absolute imports
# This is mainly for development/testing when running files directly within the package
# For installed packages, Python handles this automatically.
_package_dir = os.path.dirname(os.path.abspath(__file__))
if _package_dir not in sys.path:
    sys.path.insert(0, _package_dir)

# Absolute imports for internal modules, now using 'terabox_uploader' as the base package name
from terabox_uploader.terabox_api_client import TeraboxAPIClient
from terabox_uploader.terabox_auth import TeraboxAuth
from terabox_uploader.terabox_file_operations import TeraboxFileOperations
from terabox_uploader.terabox_share import TeraboxShare

class TeraboxUploader:
    """
    Main class to handle Terabox file operations, orchestrating calls
    to specialized modules. This class serves as the primary interface
    for users of the Terabox Python package.
    """
    def __init__(self, credentials: dict):
        """
        Initializes the TeraboxUploader with necessary credentials.

        Args:
            credentials (dict): A dictionary containing:
                - ndus (str): User authentication token.
                - appId (str): Application ID.
                - uploadId (str): Unique ID for upload sessions.
                - jsToken (str): JavaScript token for certain API calls.
                - browserId (str): Browser ID for cookie headers.

        Raises:
            ValueError: If any required credential is missing.
        """
        if (
            not credentials or
            not credentials.get('ndus') or
            not credentials.get('appId') or
            not credentials.get('uploadId') or
            not credentials.get('jsToken') or
            not credentials.get('browserId')
        ):
            raise ValueError("Credentials are required (ndus, appId, uploadId, jsToken, browserId).\n"
                             "Please ensure all required credentials are provided and valid.")

        self.credentials = credentials
        cookies = f"browserid={credentials['browserId']}; lang=en; ndus={credentials['ndus']};"

        # Initialize API Client
        self.api_client = TeraboxAPIClient(
            cookies=cookies,
            app_id=credentials['appId']
        )
        # Store jsToken directly in api_client for file operations that need it
        self.api_client.js_token = credentials['jsToken']

        # Initialize other handlers
        self.auth_handler = TeraboxAuth(
            api_client=self.api_client,
            ndus=credentials['ndus']
        )
        self.file_operations_handler = TeraboxFileOperations(
            api_client=self.api_client,
            auth_handler=self.auth_handler,
            upload_id=credentials['uploadId']
        )
        self.share_handler = TeraboxShare(
            api_client=self.api_client
        )

    # Expose functionalities from other modules for direct access
    def upload_file(self, file_path: str, directory: str = '/') -> dict:
        """Uploads a file to Terabox."""
        return self.file_operations_handler.upload_file(file_path, directory)

    def get_download_link(self, fid: str) -> dict:
        """Generates a direct download link for a file from Terabox."""
        return self.file_operations_handler.get_download_link(fid)

    def delete_files(self, file_list: list) -> dict:
        """Deletes files from Terabox."""
        return self.file_operations_handler.delete_files(file_list)

    def move_files(self, source_path: str, destination_path: str, new_name: str) -> dict:
        """Moves files on Terabox."""
        return self.file_operations_handler.move_files(source_path, destination_path, new_name)

    def generate_short_url(self, file_path: str, file_id: str) -> dict:
        """Generates a short URL for a file on Terabox."""
        return self.share_handler.generate_short_url(file_path, file_id)

    def get_file_details(self, short_url: str) -> dict | None:
        """Fetches file details from Terabox using a short URL."""
        return self.share_handler.get_file_details(short_url)

    def fetch_file_list(self, directory: str = '/') -> dict:
        """Fetches the file list from Terabox."""
        return self.file_operations_handler.fetch_file_list(directory)

