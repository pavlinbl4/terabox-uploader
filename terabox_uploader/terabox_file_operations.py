# terabox_uploader/terabox_file_operations.py
import os
import json
import requests
from terabox_uploader.terabox_api_client import TeraboxAPIClient
from terabox_uploader.terabox_auth import TeraboxAuth

class TeraboxFileOperations:
    """
    Handles file operations like upload, download, list, delete, and move.
    """
    def __init__(self, api_client: TeraboxAPIClient, auth_handler: TeraboxAuth, upload_id: str):
        self.api_client = api_client
        self.auth_handler = auth_handler
        self.upload_id = upload_id

    def upload_file(self, file_path: str, directory: str = '/') -> dict:
        """
        Uploads a file to Terabox.
        """
        try:
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            upload_url = self.api_client._build_upload_url(file_name, self.upload_id)

            with open(file_path, 'rb') as f:
                files = {'file': (file_name, f)}
                headers = {
                    'Origin': self.api_client.BASE_URL_WWW,
                    'Cookie': self.api_client.cookies,
                }
                post_response = requests.post(upload_url, files=files, headers=headers)
                post_response.raise_for_status()

            content_md5 = None
            for header_name, header_value in post_response.headers.items():
                if header_name.lower() == 'content-md5':
                    content_md5 = header_value
                    break

            if not content_md5:
                return {"success": False, "message": "Content-MD5 header not found in upload response."}

            create_url = self.api_client._build_create_url()
            create_data = {
                'path': f"{directory}/{file_name}",
                'size': file_size,
                'uploadid': self.upload_id,
                'target_path': directory,
                'block_list': json.dumps([content_md5]),
                'local_mtime': int(os.path.getmtime(file_path)),
            }

            create_response = self.api_client._post(create_url, data=create_data, custom_headers={
                'Content-Type': 'application/x-www-form-urlencoded',
                'Cookie': self.api_client.cookies,
            })

            return {
                "success": True,
                "message": 'File uploaded successfully.',
                "fileDetails": create_response,
            }
        except FileNotFoundError:
            return {"success": False, "message": f"File not found: {file_path}"}
        except requests.exceptions.RequestException as e:
            print(f"Error uploading file: {e}")
            return {"success": False, "message": str(e) or "Failed to upload file."}
        except Exception as e:
            print(f"An unexpected error occurred during upload: {e}")
            return {"success": False, "message": str(e) or "An unexpected error occurred."}

    def get_download_link(self, fid: str) -> dict:
        """
        Generates a direct download link for a file from Terabox.
        """
        download_details = self.auth_handler.generate_download_link_details(fid)

        if not download_details.get('success'):
            return {"success": False, "message": download_details.get('message', "Failed to get download details.")}

        sign = download_details['sign']
        timestamp = download_details['timestamp']
        ndus = download_details['ndus']

        url = f"{self.api_client.BASE_URL_WWW}/api/download"
        try:
            params = {
                "app_id": self.api_client.app_id,
                "web": "1",
                "channel": "dubox",
                "clienttype": "0",
                "fidlist": f"[{fid}]",
                "type": "dlink",
                "vip": "2",
                "sign": sign,
                "timestamp": timestamp,
                "need_speed": "0",
            }
            custom_headers = {"Cookie": f"ndus={ndus}"}
            data = self.api_client._get(url, params=params, custom_headers=custom_headers)
            dlink = data.get('dlink')
            if not dlink:
                return {"success": False, "message": "No download link received."}

            return {"success": True, "message": "Download link generated successfully.", "downloadLink": dlink[0]['dlink']}
        except requests.exceptions.RequestException as e:
            print(f"Error generating download link: {e}")
            return {"success": False, "message": str(e) or "Failed to generate download link."}

    def fetch_file_list(self, directory: str = '/') -> dict:
        """
        Fetches the file list from Terabox.
        """
        try:
            list_url = self.api_client._build_list_url(directory)
            response_data = self.api_client._get(list_url)
            return {"success": True, "message": 'File list retrieved successfully.', "data": response_data}
        except requests.exceptions.RequestException as e:
            print(f"Error fetching file list: {e}")
            return {"success": False, "message": str(e) or 'Failed to fetch file list.'}

    def delete_files(self, file_list: list) -> dict:
        """
        Deletes files from Terabox using the deletion API.
        """
        url = f"{self.api_client.BASE_URL_WWW}/api/filemanager"
        try:
            params = {
                "opera": "delete",
                "app_id": self.api_client.app_id,
                "jsToken": self.api_client.js_token,
            }
            data = {"filelist": json.dumps(file_list)}
            response_data = self.api_client._post(url, data=data, params=params)
            return {"success": True, "message": "Files deleted successfully.", "result": response_data}
        except requests.exceptions.RequestException as e:
            print(f"Error deleting files: {e}")
            return {"success": False, "message": str(e) or "Failed to delete files."}

    def move_files(self, source_path: str, destination_path: str, new_name: str) -> dict:
        """
        Moves files on Terabox using the move API.
        """
        url = f"{self.api_client.BASE_URL_WWW}/api/filemanager"
        try:
            params = {
                "opera": "move",
                "app_id": self.api_client.app_id,
                "jsToken": self.api_client.js_token,
            }
            file_list = [{"path": source_path, "dest": destination_path, "newname": new_name}]
            data = {"filelist": json.dumps(file_list)}
            response_data = self.api_client._post(url, data=data, params=params)
            return {"success": True, "message": "Files moved successfully.", "result": response_data}
        except requests.exceptions.RequestException as e:
            print(f"Error moving files: {e}")
            return {"success": False, "message": str(e) or "Failed to move files."}

