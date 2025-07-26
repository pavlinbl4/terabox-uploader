# terabox_uploader/terabox_auth.py
import requests
import base64
from terabox_uploader.terabox_api_client import TeraboxAPIClient

class TeraboxAuth:
    """
    Handles authentication-related operations for Terabox.
    """
    def __init__(self, api_client: TeraboxAPIClient, ndus: str):
        self.api_client = api_client
        self.ndus = ndus

    def _generate_sign(self, s1: str, s2: str) -> str | None:
        """
        Generates a cryptographic sign using an RC4-like encryption.
        """
        try:
            if not s1 or not s2:
                print("Error: Provide both the signs for generate_sign.")
                return None

            p = list(range(256))
            a = [ord(s1[i % len(s1)]) for i in range(256)]
            result = []

            j = 0
            for i in range(256):
                j = (j + p[i] + a[i]) % 256
                p[i], p[j] = p[j], p[i]

            i = 0
            j = 0
            for q in range(len(s2)):
                i = (i + 1) % 256
                j = (j + p[i]) % 256
                p[i], p[j] = p[j], p[i]
                k = p[(p[i] + p[j]) % 256]
                result.append(ord(s2[q]) ^ k)

            return base64.b64encode(bytes(result)).decode('utf-8')
        except Exception as e:
            print(f"Error generating sign: {e}")
            return None

    def fetch_home_info(self) -> dict:
        """
        Fetches home information from Terabox API.
        """
        url = f"{self.api_client.BASE_URL_WWW}/api/home/info"
        try:
            params = {
                "app_id": self.api_client.app_id,
                "web": "1",
                "channel": "dubox",
                "clienttype": "0",
            }
            custom_headers = {"Cookie": f"ndus={self.ndus}"}
            data = self.api_client._get(url, params=params, custom_headers=custom_headers)
            return {"success": True, "message": "Home info retrieved successfully.", "data": data.get('data')}
        except requests.exceptions.RequestException as e:
            print(f"Error fetching home info: {e}")
            return {"success": False, "message": str(e) or "Failed to fetch home info."}

    def generate_download_link_details(self, fid: str) -> dict:
        """
        Generates the necessary details (sign, timestamp) for a download link.
        This does not return the direct download link but the components needed.
        """
        home_info = self.fetch_home_info()

        if not home_info.get('success') or not home_info['data'] or \
           not home_info['data'].get('sign3') or not home_info['data'].get('sign1') or \
           not home_info['data'].get('timestamp'):
            return {"success": False, "message": "Invalid home information received for download link generation."}

        sign1 = home_info['data']['sign3']
        sign2 = home_info['data']['sign1']
        timestamp = home_info['data']['timestamp']

        sign = self._generate_sign(sign1, sign2)
        if not sign:
            return {"success": False, "message": "Failed to generate sign for download link."}

        return {
            "success": True,
            "sign": sign,
            "timestamp": timestamp,
            "ndus": self.ndus
        }

