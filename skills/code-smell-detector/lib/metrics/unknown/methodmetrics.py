import re
from utils import codecleanser


def proc(file_path, cleansed_lines, config_data):
    return {'file_metrics': {file_path: analyze_file_metrics(file_path, cleansed_lines)}}


def analyze_file_metrics(filename, cleansed_lines):
    nbnc_lines = calc_nbnc_lines(cleansed_lines)
    return nbnc_lines, len(cleansed_lines), []

def calc_nbnc_lines(cleansed_lines):
    nbnc_lines = 0
    for line in cleansed_lines:
        # Filter comment and blank lines
        if line:
            nbnc_lines += 1
    return nbnc_lines
