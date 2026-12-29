import re
from utils import reader
from utils import rdtcodechecker


def proc(file_path, cleansed_lines, config_data):
    return {'redundant_code': {file_path: get_redundant_code_lines(file_path, cleansed_lines)}}

_NORMAL_CODE_PATTERN = (
    r'((?<![!<>=])=\s*[^=]+?$' +
    r'|^\s*[^\s]*\w+\s*\((\([^\(\)]*?\)|[^\(\)])*?\)\s*$' +
    r'|^\s*return\b($|\s+([^\.]|\.\w)*?$)' +
    r'|\{.+?:.+?\}\s*,?$' +
    r'|^\s*[^\n\s]+?:[^\n]+\s*,$' +
    r'|^\s*(el)?if\s+.+?:' +
    r'|^\s*else\s*:' +
    r'|^\s*(for|while|with)\s+.+?:' +
    r'|^\s*(from\s+.+?)?import\s+.+?$' +
    r')')
_NORMAL_CODE_REGEXP = re.compile(_NORMAL_CODE_PATTERN, re.MULTILINE | re.DOTALL)
_NON_CODE_PATTERN = (r'(^\s*(Examples?\s*:|@|#|pylint\b)|\w+((\s|/|\\|-)+\w+\b){3}[^:]|coding\s*[=:]|\ufffd' +
    r'|^\s*(-|:)\s*[^:]+?:|^\s*\w+:$)')
_NON_CODE_REGEXP = re.compile(_NON_CODE_PATTERN, re.MULTILINE | re.DOTALL)

def get_redundant_code_lines(file_path, cleansed_lines):
    file_lines = reader.read_file_lines(file_path)
    redundant_code_checker = rdtcodechecker.RedundantCodeChecker(
        file_lines, _NON_CODE_REGEXP, _NORMAL_CODE_REGEXP, '#')
    start_multiple_comment = ''
    redundant_code_lines = []
    single_quote = "'''"
    double_quote = '"""'
    prev_line = ' '
    for linenum, line in enumerate(file_lines):
        line = line.strip()
        if not line or start_multiple_comment:
            prev_line = ' '
            if start_multiple_comment in line:
                start_multiple_comment = ''
            continue
        cleansed_line = cleansed_lines[linenum].strip()
        if not cleansed_line or line.rfind(cleansed_line) > 0: # in a comment line
            redundant_linenum = -1
            if line.find(double_quote) == 0:
                start_multiple_comment = double_quote
                if prev_line[-1:] not in '\\(,':
                    redundant_linenum = redundant_code_checker.get_multiple_redundant_code(
                        linenum, double_quote, double_quote)
            elif line.find(single_quote) == 0:
                start_multiple_comment = single_quote
                if prev_line[-1:] not in '\\(,':
                    redundant_linenum = redundant_code_checker.get_multiple_redundant_code(
                        linenum, single_quote, single_quote)
            elif line[0] == '#':
                redundant_linenum = redundant_code_checker.get_single_redundant_code(
                    linenum, double_quote)
                line = ' '
            if redundant_linenum > 0:
                redundant_code_lines.append(redundant_linenum)
            # closed multiple commnet in the same line.
            if start_multiple_comment and line.find(start_multiple_comment, 3) != -1:
                start_multiple_comment = ''

        prev_line = line
    return redundant_code_lines
