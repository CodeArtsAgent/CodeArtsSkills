import re
from utils import reader
from utils import rdtcodechecker
from utils import codecleanser


def proc(file_path, cleansed_lines, config_data):
    return {'redundant_code': {file_path: get_redundant_code_lines(file_path, cleansed_lines)}}

_NORMAL_CODE_PATTERN = (
    r'(' +
    r'\blet\b.+?='
    r'|(?<![!<>=])=\s*\w+(\s*[^\w=;\s{}]{1,2}\s*\w+)+\s*;\s*$' +
    r'|^\s*return\b.*?;\s*$' +
    r'|\bfn\b.*?\{' +
    r'|\b(struct|enum)\s+(\w+\s*)?\{' +
    r'|\w+\s*(\((\([^\(\)]*?\)|[^\(\)])*?\)|\[.+?\])\s*;\s*$' +
    r'|\{[^{}]+\}' +
    r'|^\s*(use|mod)\s+.+?\s*;\s*$' +
    r'|(\bif\b.+?{|}\s*else\s+(if\b.+?)?{|\b(for|while|loop)\b.*?{)' +
    r'|\bmatch\s+.+?\{.+?=>' +
    r')')
_NORMAL_CODE_REGEXP = re.compile(_NORMAL_CODE_PATTERN, re.MULTILINE | re.DOTALL)
_NON_CODE_PATTERN = r'(^\s*(Examples?\s*:|\d+\.\s|\*|#\s*\w)|\w+((\s|/|\\|-)+\w+\b){3}|\ufffd)'
_NON_CODE_REGEXP = re.compile(_NON_CODE_PATTERN, re.MULTILINE | re.DOTALL)

def get_redundant_code_lines(file_path, cleansed_lines):
    file_lines = reader.read_file_lines(file_path)
    redundant_code_checker = rdtcodechecker.RedundantCodeChecker(
        file_lines, _NON_CODE_REGEXP, _NORMAL_CODE_REGEXP, '//')

    redundant_code_lines = []
    in_doc_comment = False
    for linenum, line in enumerate(file_lines):
        line = line.strip()
        if not line:
            in_doc_comment = False
            continue
        cleansed_line = cleansed_lines[linenum].strip()
        if not cleansed_line or line.rfind(cleansed_line) > 0: # in a comment line
            redundant_linenum = -1
            is_doc_comment = False
            if line.find('///') == 0:
                is_doc_comment = True
                if _NON_CODE_REGEXP.search(line.lstrip('/ ')):
                    in_doc_comment = True
                elif not in_doc_comment:
                    redundant_linenum = redundant_code_checker.get_single_redundant_code(
                        linenum, '/*')
            elif line.find('//!') == 0:
                # Ignore the file header comment.
                pass
            elif line.find('//') == 0:
                redundant_linenum = redundant_code_checker.get_single_redundant_code(
                    linenum, '/*')
            elif line.find('/*') == 0:
                redundant_linenum = redundant_code_checker.get_multiple_redundant_code(
                    linenum, '/*', '*/')
            if redundant_linenum > 0:
                redundant_code_lines.append(redundant_linenum)
            in_doc_comment = in_doc_comment if is_doc_comment else False

    return redundant_code_lines
