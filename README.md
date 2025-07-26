Terabox Python Uploader and API Client Package
This repository contains a refactored Python client for interacting with the Terabox cloud storage service, now structured as a distributable Python package. It allows you to programmatically upload, download, list, move, delete files, and generate short sharing URLs.

🌟 Features
File Upload: Upload local files to your Terabox account.

File Download: Generate direct download links for files stored on Terabox.

File Listing: Fetch and display the contents of a specified directory on Terabox.

File Management: Move and delete files on your Terabox account.

Short URL Generation: Create public short URLs for sharing your files.

Short URL Details: Retrieve details about files shared via Terabox short URLs.

Modular Design: Functions are separated into logical modules (api_client, auth, file_operations, share) for improved organization.

Python Package: Easily installable and importable in your Python projects.

🚀 Installation
Clone the repository:

git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git
cd YOUR_REPOSITORY_NAME

(Replace YOUR_USERNAME and YOUR_REPOSITORY_NAME with your actual GitHub details.)

Install the package:
Navigate to the root of the cloned repository (where setup.py is located) and run:

pip install .

This will install terabox-uploader and its dependencies (like requests).

⚙️ Configuration (Obtaining Credentials)
To use this client, you need to obtain specific authentication tokens and IDs from your Terabox session. These are typically found in your browser's developer tools (Network tab) when you interact with the Terabox website.

You will need the following credentials:

ndus: Your user authentication token.

appId: The application ID (often a static value like '250528').

uploadId: A unique ID for upload sessions. This typically changes per upload. For new uploads, you might need to find a fresh one or understand how Terabox generates it.

jsToken: A JavaScript token used for certain API calls.

browserId: Your browser ID, often a static value like '3BeB9xGWg2yuzOuPRnKtO0ZQx990OtItXpdwkRVAIKYiLxBkT8yVYM3TnVr='.

How to find these credentials:

Open your browser (e.g., Chrome, Firefox) and go to the Terabox website.

Open Developer Tools (usually by pressing F12).

Go to the "Network" tab.

Perform an action on the Terabox website (e.g., upload a small file, list files, download something).

Look for requests that go to 1024terabox.com or terabox.com.

Inspect the headers (especially "Request Headers" and "Cookies") and the request payload/parameters to find the values for ndus, appId, uploadId, jsToken, and browserId.

Example credentials dictionary:

credentials = {
    'ndus': 'YOUR_NDUS_TOKEN_HERE',
    'appId': '250528',
    'uploadId': 'YOUR_UPLOAD_ID_HERE',
    'jsToken': 'YOUR_JS_TOKEN_HERE',
    'browserId': '3BeB9xGWg2yuzOuPRnKtO0ZQx990OtItXpdwkRVAIKYiLxBkT8yVYM3TnVr=',
}

Important: These credentials are sensitive. Do not hardcode them directly into publicly accessible code or commit them to your repository. Consider using environment variables or a secure configuration file.

🚀 Usage
Once the package is installed, you can import and use the TeraboxUploader class in your Python scripts:

# example_usage.py

import os
from terabox_uploader import TeraboxUploader

if __name__ == '__main__':
    # IMPORTANT: Replace with your actual credentials obtained from Terabox.
    credentials = {
        'ndus': 'YOUR_NDUS_TOKEN',
        'appId': '250528',
        'uploadId': 'YOUR_UPLOAD_ID',
        'jsToken': 'YOUR_JS_TOKEN',
        'browserId': '3BeB9xGWg2yuzOuPRnKtO0ZQx990OtItXpdwkRVAIKYiLxBkT8yVYM3TnVr=',
    }

    try:
        uploader = TeraboxUploader(credentials)

        # --- Example: Fetch File List ---
        print("\n--- Fetching File List ---")
        file_list_response = uploader.fetch_file_list(directory='/')
        if file_list_response['success']:
            print("File List:")
            for item in file_list_response['data'].get('list', []):
                print(f"  Name: {item.get('server_filename')}, Path: {item.get('path')}, ID: {item.get('fs_id')}")
        else:
            print(f"Failed to fetch file list: {file_list_response['message']}")

        # --- Example: Upload a File ---
        dummy_file_path = "dummy_upload_test.txt"
        with open(dummy_file_path, "w") as f:
            f.write("This is a test file for Terabox upload.")
        print(f"\nCreated dummy file: {dummy_file_path}")

        print("\n--- Uploading a File ---")
        upload_response = uploader.upload_file(dummy_file_path, directory='/')
        if upload_response['success']:
            print(f"Upload successful: {upload_response['message']}")
            print(f"File Details: {upload_response['fileDetails']}")
        else:
            print(f"Upload failed: {upload_response['message']}")
        os.remove(dummy_file_path)
        print(f"Removed dummy file: {dummy_file_path}")

        # --- Example: Generate Short URL ---
        # This example attempts to use details from the just uploaded file.
        # If upload fails, replace with actual file_path and file_id from an existing file on YOUR Terabox.
        generated_file_path_for_share = None
        generated_file_id_for_share = None
        if upload_response['success'] and upload_response['fileDetails']:
            generated_file_path_for_share = upload_response['fileDetails'].get('path')
            generated_file_id_for_share = str(upload_response['fileDetails'].get('fs_id'))

        print("\n--- Generating Short URL ---")
        short_url_response = {"success": False, "message": "Skipped: No file details available for short URL generation."}
        if generated_file_path_for_share and generated_file_id_for_share:
            print(f"Attempting to generate short URL for uploaded file: Path={generated_file_path_for_share}, ID={generated_file_id_for_share}")
            short_url_response = uploader.generate_short_url(generated_file_path_for_share, generated_file_id_for_share)
        else:
            print("Skipping short URL generation as no file was successfully uploaded or details are missing.")

        if short_url_response['success']:
            print(f"Short URL generated: {short_url_response['shortUrl']}")
        else:
            print(f"Failed to generate short URL: {short_url_response['message']}")

        # --- Example: Get File Details from Short URL ---
        # Use the generated short URL if successful. If not, replace this with a REAL Terabox short URL.
        sample_short_url = short_url_response.get('shortUrl')
        if sample_short_url:
            print(f"\n--- Getting File Details for Short URL: {sample_short_url} ---")
            file_details = uploader.get_file_details(sample_short_url)
            if file_details:
                print(f"File Details: {file_details}")
            else:
                print("Failed to get file details from short URL.")
        else:
            print("\nSkipping 'Get File Details' as no valid short URL was generated.")

        # --- Example: Download a File ---
        # This example attempts to use the fs_id from the just uploaded file.
        # If upload fails, replace with an actual fid (fs_id) of a file on YOUR Terabox.
        generated_file_fid_for_download = None
        if upload_response['success'] and upload_response['fileDetails']:
            generated_file_fid_for_download = str(upload_response['fileDetails'].get('fs_id'))

        print("\n--- Downloading File ---")
        download_response = {"success": False, "message": "Skipped: No file details available for download."}
        if generated_file_fid_for_download:
            print(f"Attempting to get download link for FID: {generated_file_fid_for_download}")
            download_response = uploader.get_download_link(generated_file_fid_for_download)
        else:
            print("Skipping download as no file was successfully uploaded or details are missing.")

        if download_response['success']:
            print(f"Download link: {download_response['downloadLink']}")
        else:
            print(f"Failed to get download link: {download_response['message']}")

        # --- Example: Move Files ---
        # IMPORTANT: Replace with actual source, destination, and new name for a file on YOUR Terabox.
        # These paths MUST exist on your Terabox account.
        source_file_to_move = "/path/to/your/old_file.txt"
        destination_dir_for_move = "/new_folder"
        new_file_name_after_move = "renamed_file.txt"

        print("\n--- Moving a File ---")
        if source_file_to_move == "/path/to/your/old_file.txt":
            print("Skipping 'Move Files' example: Please update 'source_file_to_move', 'destination_dir_for_move', and 'new_file_name_after_move' with real paths/names on your Terabox.")
        else:
            move_response = uploader.move_files(source_file_to_move, destination_dir_for_move, new_file_name_after_move)
            if move_response['success']:
                print(f"Move successful: {move_response['message']}, Result: {move_response['result']}")
            else:
                print(f"Move failed: {move_response['message']}")

        # --- Example: Delete Files ---
        # IMPORTANT: Replace with actual paths of files you want to delete on YOUR Terabox.
        # Be careful with this operation!
        files_to_delete = ["/path/to/file_to_delete.txt", "/path/to/another_file.txt"]

        print("\n--- Deleting Files ---")
        if files_to_delete == ["/path/to/file_to_delete.txt", "/path/to/another_file.txt"]:
            print("Skipping 'Delete Files' example: Please update 'files_to_delete' with real paths on your Terabox.")
        else:
            delete_response = uploader.delete_files(files_to_delete)
            if delete_response['success']:
                print(f"Deletion successful: {delete_response['message']}, Result: {delete_response['result']}")
            else:
                print(f"Deletion failed: {delete_response['message']}")

    except ValueError as e:
        print(f"Initialization Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

