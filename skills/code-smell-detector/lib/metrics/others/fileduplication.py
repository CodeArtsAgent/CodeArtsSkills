from utils import reader


def proc(file_path_other, cleansed_lines_other, config_data_other):
    file_digest = reader.get_file_digest(file_path_other)
    return {'file_duplication': {file_path_other: file_digest}}
