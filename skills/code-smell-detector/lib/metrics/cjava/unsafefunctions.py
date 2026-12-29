from utils import unsafefuncchecker


def proc(file_path, cleansed_lines, config_data):
    file_language = 'clike'
    file_extensions = config_data['file_extensions']
    file_extension = file_path[file_path.rfind('.'):]
    for language in config_data['language']:
        if (language in file_extensions and
                file_extension in file_extensions[language]):
            file_language = language
            break
    unsafe_function_count, unsafe_function_lines = \
        unsafefuncchecker.check(cleansed_lines, config_data, file_language)
    return {'unsafe_func': {file_path: (unsafe_function_count, unsafe_function_lines)}}
