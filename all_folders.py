# example_usage.py
# Import the TeraboxUploader class from the installed package
from core.config_loader import ConfigLoader
from terabox_uploader import TeraboxUploader
from loguru import logger


def is_folder(name):
    """Проверяет, является ли элемент папкой (по отсутствию точки в имени)."""
    return '.' not in name  # Простейший критерий (может потребоваться доработка)


def list_folders_recursively(uploader, directory='/', indent=0, max_depth=None, id=None, short_url_response=None):
    """
    Рекурсивно выводит структуру папок, игнорируя файлы.

    :param uploader: API-клиент для работы с облаком
    :param directory: Текущая директория (начинается с '/')
    :param indent: Отступ для визуализации
    :param max_depth: Максимальная глубина рекурсии (None — без ограничений)
    """
    if max_depth is not None and max_depth < 0:
        return

    try:
        # Запрашиваем содержимое директории
        response = uploader.fetch_file_list(directory=directory)
        # logger.info(response)

        if not response['success']:
            print(' ' * indent + f"⚠️ Ошибка: {response['message']}")
            return

        print(' ' * indent + f"📁 {directory}  ID: {id}  {short_url_response}")
        if "_2024" in directory:
            with open("bad_folders.txt","a", encoding='UTF-8') as text:
                text.write(directory + '\n')

        # Фильтрация папок
        for item in response['data'].get('list', []):
            name = item.get('server_filename', '')
            id = item.get('fs_id')


            if is_folder(name):  # Это папка?
                subdir = f"{directory}/{name}".replace('//', '/')

                generated_file_path_for_share = item.get('path')
                short_url_response = uploader.generate_short_url(generated_file_path_for_share,
                                                                 id)['shortUrl']
                list_folders_recursively(
                    uploader,
                    subdir,
                    indent + 4,
                    max_depth - 1 if max_depth is not None else None,
                    id,
                    short_url_response

                )

    except Exception as e:
        print(' ' * indent + f"❌ Ошибка: {str(e)}")

# Пример использования
if __name__ == "__main__":
    site = 'terabox'
    config = ConfigLoader.load(site)
    # logger.info(config)
    credentials = config['USERF981BEFB']
    # logger.info(credentials)

    uploader = TeraboxUploader(credentials)

    print("Структура папок:")
    list_folders_recursively(uploader, '/', max_depth=4)  # Ограничение глубины