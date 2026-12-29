import re
from utils import reader
from utils import rdtcodechecker
from utils import codecleanser


def proc(file_path, cleansed_lines, config_data):
    return {'redundant_code': {file_path: get_redundant_code_lines(file_path, cleansed_lines)}}

_NORMAL_CODE_PATTERN = (
    r'(' +
    r'(?<![!<>=])=\s*\w+(\s*[^\w=;\s{}]{1,2}\s*\w+)+' +
    r'|^\s*return\b($|\s+([^\.]|\.\w)*?$)' +
    r'|^\s*(var|type)\s+\w+\s+\w+' +
    r'|^\s*func\b.*?\{' +
    r'|^\s*\}\s*\(.*?\)' +
    r'|^\s*defer\b' +
    r'|\bstruct\s+(\w+\s*)?\{' +
    r'|\{[^{}]+\}(\s*\w+)?' +
    r'|([^>\w\s\)]|(?<!-)>|^)\s*\w+\s*(\((\([^\(\)]*?\)|[^\(\)])*?\)|\[((?!\d\s*,\s*\d).)+?\])\s*$' +
    r'|^\s*(import|package)\s+.+?$' +
    r'|^\s*(if\b.+?{|}\s*else\s+(if\b.+?)?{|for\b.+?{)' +
    r'|^\s*switch\s+.*?\{\s*case\b' +
    r'|^\s*case\s+.+?:' +
    r')')
_NORMAL_CODE_REGEXP = re.compile(_NORMAL_CODE_PATTERN, re.MULTILINE | re.DOTALL)
_NON_CODE_PATTERN = r'(^\s*(Examples?\s*:|@|&\w+;.|\d+\.\s|\*|#|\+\w)|^go:|\w+((\s|/|\\|-)+\w+\b){3}|\ufffd)'
_NON_CODE_REGEXP = re.compile(_NON_CODE_PATTERN, re.MULTILINE | re.DOTALL)

def get_redundant_code_lines(file_path, cleansed_lines):
    file_lines = reader.read_file_lines(file_path)
    redundant_code_checker = rdtcodechecker.RedundantCodeChecker(
        file_lines, _NON_CODE_REGEXP, _NORMAL_CODE_REGEXP, '//')

    redundant_code_lines = []
    for linenum, line in enumerate(file_lines):
        line = line.strip()
        if not line:
            continue
        cleansed_line = cleansed_lines[linenum].strip()
        if not cleansed_line or line.rfind(cleansed_line) > 0: # in a comment line
            redundant_linenum = -1
            if line.find('//') == 0:
                redundant_linenum = redundant_code_checker.get_single_redundant_code(
                    linenum, '/*')
            elif line.find('/*') == 0:
                redundant_linenum = redundant_code_checker.get_multiple_redundant_code(
                    linenum, '/*', '*/')
            if redundant_linenum > 0:
                redundant_code_lines.append(redundant_linenum)

    return redundant_code_lines
