from utils import digestcalc

# for unknown
def proc(file_path, cleansed_lines, config_data):
    slice_record = digestcalc.get_file_slice_digest(
        cleansed_lines, config_data['metrics_threshold']['duplication_code'])
    return {'code_duplication': {file_path: slice_record}}
