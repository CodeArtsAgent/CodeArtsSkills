import re
from utils import reader
from utils import rdtcodechecker
from utils import codecleanser


def proc(file_path, cleansed_lines, config_data):
    return {'redundant_code': {file_path: get_redundant_code_lines(file_path, cleansed_lines)}}

_NORMAL_CODE_PATTERN = (
    r'(((?<![!<>=])=\s*\w+(\s*[^\w=;\s{}]{1,2}\s*\w+)+|^\s*return\b[^;]*' +
    r'|\w+\s*(\((\([^\(\)]*?\)|[^\(\)])*?\)|\[.+?\]))\s*;\s*(\\)?\s*$' +
    r'|\{[^{}]+\}\s*(,|[^\n;]*;\s*$)' +
    r'|^\s*(#\s*(if|else|elif|include|define)\s+.|(import|package)\s+[^\s;]+;)' +
    r'|^\s*(((\}?\s*else\s+)?if|for|while|}?\s*\bcatch)\s*\([^{}]+\)' +
    r'|\}?\s*else\s*(\{.*?\}?|.+?;)' +
    r'|switch\s*(\(.+\))?\s*\{\s*case\b|case\s+.+?:.+?;' +
    r'|try\s*\{.*?\}?|}?\s*finally\s*\{.*?\}?))')
_CJ_CODE_PATTERN = (
    r'(((?<![!<>=])=\s*\w+(\s*[^\w=;\s{}]{1,2}\s*\w+)+|^\s*return\b.*?' +
    r'|\w+\s*(\((\([^\(\)]*?\)|[^\(\)])*?\)|\[.+?\]))$' +
    r'|^\s*(import|package)\s+[^\s]+' +
    r'|^\s*(((\}?\s*else\s+)?if|for|while|}?\s*\bcatch)\s*\([^{}]+\)' +
    r'|\}?\s*else\s*(\{.*?\}?|.+?)' +
    r'|match\s*(\(.+\))?\s*\{\s*case\b|case\s+.+?=>.+?' +
    r'|try\s*\{.*?\}?|}?\s*finally\s*\{.*?\}?))')
_NORMAL_CODE_REGEXP = re.compile(_NORMAL_CODE_PATTERN, re.MULTILINE | re.DOTALL)
_CJ_CODE_REGEXP = re.compile(_CJ_CODE_PATTERN, re.MULTILINE | re.DOTALL)
_NON_CODE_PATTERN = r'(^\s*(Examples?\s*:|@|&\w+;.|\*)|^\s{1,4}\w[\s\w]*:|\w+((\s|/|\\|-)+\w+){3}|\ufffd)'
_NON_CODE_REGEXP = re.compile(_NON_CODE_PATTERN, re.MULTILINE | re.DOTALL)

def get_redundant_code_lines(file_path, cleansed_lines):
    ifzero_regexp = re.compile(r'^#\s*if\s*0')
    file_lines = reader.read_file_lines(file_path)
    if file_path[-3:] == '.cj':
        redundant_code_checker = rdtcodechecker.RedundantCodeChecker(
            file_lines, _NON_CODE_REGEXP, _CJ_CODE_REGEXP, '//')
    else:
        redundant_code_checker = rdtcodechecker.RedundantCodeChecker(
            file_lines, _NON_CODE_REGEXP, _NORMAL_CODE_REGEXP, '//')

    redundant_code_lines = []
    for linenum, line in enumerate(file_lines):
        line = line.strip()
        if not line:
            continue
        redundant_linenum = -1
        cleansed_line = cleansed_lines[linenum].strip()
        if not cleansed_line or line.rfind(cleansed_line) > 0: # in a comment line
            if line.find('//') == 0:
                redundant_linenum = redundant_code_checker.get_single_redundant_code(
                    linenum, '/*')
            elif line.find('/*') == 0:
                redundant_linenum = redundant_code_checker.get_multiple_redundant_code(
                    linenum, '/*', '*/')
        if line[0] == '#' and ifzero_regexp.search(line):
            redundant_linenum = linenum + 1
        if redundant_linenum > 0:
            redundant_code_lines.append(redundant_linenum)

    return redundant_code_lines
