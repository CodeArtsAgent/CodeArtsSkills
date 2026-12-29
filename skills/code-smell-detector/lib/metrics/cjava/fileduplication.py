from utils import reader

# for clike/java
def proc(file_path, cleansed_lines, config_data):
    file_digest = reader.get_file_digest(file_path)
    return {'file_duplication': {file_path: file_digest}}
