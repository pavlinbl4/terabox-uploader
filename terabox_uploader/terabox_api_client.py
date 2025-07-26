# terabox_uploader/terabox_api_client.py
import requests
import json
from urllib.parse import quote, urlencode

class TeraboxAPIClient:
    """
    Base class for interacting with the Terabox API, handling common
    HTTP requests and URL building.
    """
    BASE_URL_WWW = "https://www.1024terabox.com"
    BASE_URL_CJP = "https://c-jp.1024terabox.com"

    def __init__(self, cookies: str, app_id: str):
        self.cookies = cookies
        self.app_id = app_id
        self.headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
            "Cookie": self.cookies,
        }
        self.js_token = None # Will be set by TeraboxUploader during initialization if needed by other modules

    def _get(self, url: str, params: dict = None, custom_headers: dict = None):
        """Helper for GET requests."""
        headers = self.headers.copy()
        if custom_headers:
            headers.update(custom_headers)
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        return response.json()

    def _post(self, url: str, data: dict = None, json_data: dict = None, custom_headers: dict = None, params: dict = None):
        """Helper for POST requests."""
        headers = self.headers.copy()
        if custom_headers:
            headers.update(custom_headers)

        if data:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            response = requests.post(url, data=urlencode(data), headers=headers, params=params)
        elif json_data:
            headers["Content-Type"] = "application/json"
            response = requests.post(url, json=json_data, headers=headers, params=params)
        else:
            response = requests.post(url, headers=headers, params=params)

        response.raise_for_status()
        return response.json()

    def _build_upload_url(self, file_name: str, upload_id: str):
        """
        Builds the URL for uploading a file chunk.
        """
        return (
            f"{self.BASE_URL_CJP}/rest/2.0/pcs/superfile2?method=upload&app_id={self.app_id}&channel=dubox&"
            f"clienttype=0&web=1&path=%2F{quote(file_name)}&uploadid={upload_id}&uploadsign=0&partseq=0"
        )

    def _build_create_url(self):
        """
        Builds the URL for the final create call after file chunks are uploaded.
        """
        return f"{self.BASE_URL_WWW}/api/create"

    def _build_list_url(self, directory: str):
        """
        Builds the URL for fetching the file list.
        """
        return (
            f"{self.BASE_URL_WWW}/api/list?app_id={self.app_id}&web=1&channel=dubox&clienttype=0&order=time&"
            f"desc=1&dir={quote(directory)}&num=100&page=1&showempty=0"
        )

    def _build_video_download_url(self, video_path: str):
        """
        Builds the downloadable link for videos.
        """
        return (
            f"{self.BASE_URL_WWW}/api/streaming?path={quote(video_path)}&app_id={self.app_id}&clienttype=0&"
            f"type=M3U8_FLV_264_480&vip=1"
        )

