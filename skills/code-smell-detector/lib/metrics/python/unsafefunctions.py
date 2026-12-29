from utils import unsafefuncchecker


def proc(file_path, cleansed_lines, config_data):
    unsafe_function_count, unsafe_function_lines = \
        unsafefuncchecker.check(cleansed_lines, config_data, "python")
    return {'unsafe_func': {file_path: (unsafe_function_count, unsafe_function_lines)}}
