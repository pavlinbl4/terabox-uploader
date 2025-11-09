# example_usage.py
# Import the TeraboxUploader class from the installed package
from all_folders import is_folder
from core.config_loader import ConfigLoader
from terabox_uploader import TeraboxUploader
from loguru import logger

def list_items_recursively(terabox_id, uploader, directory='/', indent=0, max_depth=None, id=None, short_url_response=None):
    """
    Рекурсивно выводит структуру папок и файлов, исключая пустые папки.

    :param uploader: API-клиент для работы с облаком
    :param directory: Текущая директория (начинается с '/')
    :param indent: Отступ для визуализации
    :param max_depth: Максимальная глубина рекурсии (None — без ограничений)
    """
    if max_depth is not None and max_depth < 0:
        return False  # Возвращаем False, что папка пуста

    try:
        response = uploader.fetch_file_list(directory=directory)

        if not response['success']:
            print(' ' * indent + f"⚠️ Ошибка: {response['message']}")
            return False

        items = response['data'].get('list', [])

        if not items:
            return False  # Папка пустая, ничего не выводим

        # Выводим текущую папку
        print(' ' * indent + f"📁 {directory}  ID: {id}  {short_url_response}")
        # if "_2024" in directory:
        #     with open("bad_folders.txt", "a", encoding='UTF-8') as text:
        #         text.write(directory + '\n')
        with open('terabox_id.md', 'a', encoding='utf-8') as t:
            t.write(' ' * indent + f"📁 {directory}  ID: {id}  {short_url_response}")

        folder_not_empty = False

        # Перебираем элементы для вывода файлов и папок
        for item in items:
            name = item.get('server_filename', '')
            id = item.get('fs_id')
            path = item.get('path')

            if is_folder(name):  # Папка
                short_url_response = uploader.generate_short_url(path, id)['shortUrl']
                # Рекурсивный вызов для папки
                has_contents = list_items_recursively(
                    uploader,
                    f"{directory}/{name}".replace('//', '/'),
                    indent + 4,
                    max_depth - 1 if max_depth is not None else None,
                    id,
                    short_url_response
                )
                if has_contents:
                    folder_not_empty = True
                # Если папка пустая, не выводим ее отдельно (т.к. не было вывода внутри)
            else:
                # Это файл - просто выводим
                print(' ' * (indent + 4) + f"📄 {name}  ID: {id}")
                folder_not_empty = True

        # Если в подпапках или файлах были данные, папка считается не пустой
        return folder_not_empty

    except Exception as e:
        print(' ' * indent + f"❌ Ошибка: {str(e)}")
        return False


if __name__ == "__main__":
    site = 'terabox'
    config = ConfigLoader.load(site)
    terabox_id = 'USERF981BEFB'
    credentials = config[terabox_id]
    uploader = TeraboxUploader(credentials)

    print("Структура папок и файлов:")
    list_items_recursively(terabox_id, uploader, '/', max_depth=4)
