# example_usage.py
import os
# Import the TeraboxUploader class from the installed package
from terabox_uploader import TeraboxUploader

if __name__ == '__main__':
    # IMPORTANT: Replace these with your actual credentials obtained from Terabox.
    # You need to obtain these by inspecting network requests when you perform actions
    # like uploading or downloading on their website.
    # browserId can be a static value like '3BeB9xGWg2yuzOuPRnKtO0ZQx990OtItXpdwkRVAIKYiLxBkT8yVYM3TnVr='
    # ndus, appId, uploadId, jsToken will be dynamic and must be fresh.
    credentials = {
        'ndus': 'YOUR_NDUS_TOKEN', # <-- REPLACE THIS
        'appId': '250528', # <-- REPLACE THIS if different, typically '250528'
        'uploadId': 'YOUR_UPLOAD_ID', # <-- REPLACE THIS (This changes per upload session)
        'jsToken': 'YOUR_JS_TOKEN', # <-- REPLACE THIS
        'browserId': 'YOUR_BROWSER_ID', # <-- REPLACE THIS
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

        # --- Example: Upload a File (Requires a dummy file and actual uploadId) ---
        # Create a dummy file for testing
        dummy_file_path = "dummy_upload_test.txt"
        with open(dummy_file_path, "w") as f:
            f.write("This is a test file for Terabox upload.")
        print(f"\nCreated dummy file: {dummy_file_path}")

        # You would need to get a new uploadId for each upload session.
        # For demonstration, ensure 'uploadId' in credentials is valid for a new upload.
        print("\n--- Uploading a File (requires a valid uploadId in credentials) ---")
        upload_response = uploader.upload_file(dummy_file_path, directory='/')
        if upload_response['success']:
            print(f"Upload successful: {upload_response['message']}")
            print(f"File Details: {upload_response['fileDetails']}")
        else:
            print(f"Upload failed: {upload_response['message']}")
        os.remove(dummy_file_path) # Clean up dummy file
        print(f"Removed dummy file: {dummy_file_path}")


        # --- Example: Generate Short URL ---
        # Attempt to use details from the just uploaded file if successful
        generated_file_path_for_share = None
        generated_file_id_for_share = None
        if upload_response['success'] and upload_response['fileDetails']:
            generated_file_path_for_share = upload_response['fileDetails'].get('path')
            generated_file_id_for_share = str(upload_response['fileDetails'].get('fs_id')) # Ensure it's a string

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
        # Use the generated short URL if successful, otherwise, you MUST replace this with a REAL Terabox short URL.
        sample_short_url = short_url_response.get('shortUrl')
        if sample_short_url: # Only try if a real URL was generated
            print(f"\n--- Getting File Details for Short URL: {sample_short_url} ---")
            file_details = uploader.get_file_details(sample_short_url)
            if file_details:
                print(f"File Details: {file_details}")
            else:
                print("Failed to get file details from short URL.")
        else:
            print("\nSkipping 'Get File Details' as no valid short URL was generated.")

        # --- Example: Download a File ---
        # Attempt to use the fs_id from the just uploaded file if successful
        generated_file_fid_for_download = None
        if upload_response['success'] and upload_response['fileDetails']:
            generated_file_fid_for_download = str(upload_response['fileDetails'].get('fs_id')) # Ensure it's a string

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
        source_file_to_move = "/path/to/your/old_file.txt" # <-- REPLACE THIS with a real path, e.g., "/README_20250726_230241.md"
        destination_dir_for_move = "/new_folder" # <-- REPLACE THIS (must be an existing folder or a new one you want to create)
        new_file_name_after_move = "renamed_file.txt" # <-- REPLACE THIS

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
        files_to_delete = ["/path/to/file_to_delete.txt", "/path/to/another_file.txt"] # <-- REPLACE THIS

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

