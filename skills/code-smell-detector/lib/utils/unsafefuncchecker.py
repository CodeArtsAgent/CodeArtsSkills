import re
from utils import codecleanser


def check(cleansed_lines, config_data, language):
    if language not in config_data['unsafe_funcs']:
        return 0, {}
    function_pattern = '|'.join(config_data['unsafe_funcs'][language].keys())
    function_pattern = r'\b(' + function_pattern + r')\b'
    regexp_unsafe_functions = re.compile(function_pattern, re.I)
    linenum = 0
    unsafe_function_lines = {}
    unsafe_function_count = 0
    string_start = ''
    for line in cleansed_lines:
        linenum += 1
        if line == '':
            continue
        line, string_start = codecleanser.cleanse_string_line(line, string_start)
        unsafe_match = regexp_unsafe_functions.findall(line)
        # Calculate multiple times if more than one unsafe functions in one line.
        if unsafe_match:
            unsafe_function_lines[linenum] = unsafe_match
            unsafe_function_count += len(unsafe_match)

    return unsafe_function_count, unsafe_function_lines
