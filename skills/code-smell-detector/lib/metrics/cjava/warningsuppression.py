import re
from utils import reader


def proc(file_path, cleansed_lines, config_data):
    return {'warning_suppression': {file_path: get_warning_suppression_lines(file_path)}}

def get_warning_suppression_lines(file_path):
    warning_suppression_pattern = (
        r'(/(\*|/)\s*(lint\b\s+\S+|coverity\s*\[.+?\]|eslint-disable)' +
        r'|^\s*#\s*pragma\s+\w+\s+diagnostic\s+(ignored|warning)' +
        r'|^\s*#\s*pragma\s+warning\s*\(\s*disable' +
        r'|^\s*@(\w+\.)?SuppressWarnings)')
    warning_suppression_regexp = re.compile(warning_suppression_pattern, re.I)

    file_lines = reader.read_file_lines(file_path)
    line_num = 0
    warning_suppression_lines = []
    for line in file_lines:
        line_num += 1
        if warning_suppression_regexp.search(line):
            warning_suppression_lines.append(line_num)

    return warning_suppression_lines
