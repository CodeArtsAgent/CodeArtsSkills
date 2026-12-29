from utils import digestcalc


def proc(file_path_other, cleansed_lines_other, config_data_other):
    # added by cmetricsPlus
    if config_data_other.get("no_import", False):
        exclude_line = r'^(import)\b'
    else:
        exclude_line = r''

    slice_record = digestcalc.get_file_slice_digest(
        cleansed_lines_other, config_data_other['metrics_threshold']['duplication_code'], exclude_line)
    return {'code_duplication': {file_path_other: slice_record}}
