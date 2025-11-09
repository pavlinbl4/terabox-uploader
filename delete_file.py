# example_usage.py
import os
# Import the TeraboxUploader class from the installed package
from terabox_uploader import TeraboxUploader
from core.config_loader import ConfigLoader
from loguru import logger

if __name__ == '__main__':

    try:
        site = 'terabox'
        config = ConfigLoader.load(site)

        credentials = config['USERF981BEFB']
        uploader = TeraboxUploader(credentials)

        # --- Example: Delete Files ---
        # IMPORTANT: Replace with actual paths of files you want to delete on YOUR Terabox.
        # Be careful with this operation!
        # files_to_delete = ["/grub-2.06.tar.xz", "/grub-2.06.tar_20250803_030040.xz"]  # <-- REPLACE THIS
        files_to_delete = ["/20240629_встреча с Гречухиной в офисе А101/", ]  # <-- REPLACE THIS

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