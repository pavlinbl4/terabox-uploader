# terabox_uploader/terabox_share.py
import json
import requests
from urllib.parse import urlencode
from terabox_uploader.terabox_api_client import TeraboxAPIClient

class TeraboxShare:
    """
    Handles file sharing operations like generating short URLs and
    retrieving details from them.
    """
    def __init__(self, api_client: TeraboxAPIClient):
        self.api_client = api_client

    def generate_short_url(self, file_path: str, file_id: str) -> dict:
        """
        Generates a short URL for a file on Terabox.
        """
        url = f'{self.api_client.BASE_URL_WWW}/share/pset'
        cookies = self.api_client.cookies # Assuming cookies include ndus

        form_data = {
            'app_id': self.api_client.app_id,
            'web': '1',
            'channel': 'dubox',
            'clienttype': '0',
            'app': 'universe',
            'schannel': '0',
            'channel_list': '[0]',
            'period': '0',
            'path_list': json.dumps([file_path]),
            'fid_list': f'[{file_id}]',
            'pwd': '',
            'public': '1',
            'scene': ''
        }

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Cookie': cookies,
            'Referer': self.api_client.BASE_URL_WWW + '/',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        try:
            response_data = self.api_client._post(url, data=form_data, custom_headers=headers)

            if response_data and response_data.get('errno') == 0:
                return {
                    "success": True,
                    "message": 'Short URL generated successfully.',
                    "shortUrl": response_data.get('shorturl'),
                }
            else:
                return {
                    "success": False,
                    "message": response_data.get('errmsg') or 'Failed to generate short URL.',
                }
        except requests.exceptions.RequestException as e:
            print(f"Error generating short link: {e}")
            return {"success": False, "message": str(e) or 'An error occurred while generating the short URL.'}

    def get_file_details(self, short_url: str) -> dict | None:
        """
        Fetches file details from Terabox using a short URL.
        """
        api_url = f"{self.api_client.BASE_URL_WWW.replace('1024terabox.com', 'terabox.com')}/api/shorturlinfo?app_id={self.api_client.app_id}&shorturl={short_url}&root=1"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
            "Referer": "https://www.terabox.com/",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest"
        }

        try:
            data = self.api_client._get(api_url, custom_headers=headers)

            if not data or not data.get('sign'):
                print("Failed to retrieve file details. Response:", data)
                return None

            file_details = {
                "status": "success",
                "sign": data.get('sign'),
                "timestamp": data.get('timestamp'),
                "shareid": data.get('shareid'),
                "uk": data.get('uk'),
                "list": data.get('list') or []
            }
            return file_details
        except requests.exceptions.RequestException as e:
            print(f"Error fetching file details: {e}")
            return None

