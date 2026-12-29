from utils import digestcalc


def proc(file_path, cleansed_lines, config_data):
    # added by cmetricsPlus
    if config_data.get("no_import", False):
        exclude_line = r'^(import)\b'
    else:
        exclude_line = r''

    slice_record = digestcalc.get_file_slice_digest(
        cleansed_lines, config_data['metrics_threshold']['duplication_code'], exclude_line)
    return {'code_duplication': {file_path: slice_record}}
