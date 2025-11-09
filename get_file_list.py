from loguru import logger

from core.config_loader import ConfigLoader
# Import the TeraboxUploader class from the installed package
from terabox_uploader import TeraboxUploader


def get_short_url(generated_file_path_for_share, generated_file_id_for_share, file_name_for_share):
    # logger.warning("\n--- Generating Short URL ---")
    short_url_response = {"success": False,
                          "message": "Skipped: No file details available for short URL generation."}
    if generated_file_path_for_share and generated_file_id_for_share:
        # logger.error(
        #     f"Attempting to generate short URL for uploaded file:\n{file_name_for_share}")
        short_url_response = uploader.generate_short_url(generated_file_path_for_share, generated_file_id_for_share)
    else:
        logger.error("Skipping short URL generation as no file was successfully uploaded or details are missing.")
    if short_url_response['success']:
        logger.info(f"Short URL generated:\n {short_url_response['shortUrl']}")
        logger.debug(f'{item.get('server_filename')}')
    else:
        logger.error(f"Failed to generate short URL: {short_url_response['message']}")


if __name__ == '__main__':

    try:
        site = 'terabox'
        config = ConfigLoader.load(site)
        # logger.info(config)
        credentials = config['USERF981BEFB']

        uploader = TeraboxUploader(credentials)
        # logger.info(uploader)

        # --- Example: Fetch File List ---
        print("\n--- Fetching File List ---")
        file_list_response = uploader.fetch_file_list(directory='/')
        logger.info(file_list_response)
        files_to_delete = []
        if file_list_response['success']:
            print("File List:")
            items_list = file_list_response['data'].get('list', [])
            logger.info(f'Type items list - {type(items_list)}, len list - {len(items_list)}')

            for item in items_list:
                filename = item.get('server_filename')
                filename_path = item.get('path')

                get_short_url(filename_path, item.get('fs_id'), filename)

                if "_202410" in filename:
                    logger.warning(filename)
                    files_to_delete.append(item.get('path'))


        else:
            print(f"Failed to fetch file list: {file_list_response['message']}")

        delete_response = uploader.delete_files(files_to_delete)
        if delete_response['success']:
            print(f"Deletion successful: {delete_response['message']}, Result: {delete_response['result']}")
        else:
            print(f"Deletion failed: {delete_response['message']}")

        # --- Example: Generate Short URL ---
        # Attempt to use details from the just uploaded file if successful
        # generated_file_path_for_share = '/Adobe Lightroom Classic v14.0.1.dmg'
        # generated_file_id_for_share = '455241440953005'



    except ValueError as e:
        print(f"Initialization Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
