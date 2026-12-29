# Public edition: local identifiers, paths or packaging details adapted for distribution.
import re
from utils import codecleanser


def proc(file_path, cleansed_lines, config_data):
    return {'file_metrics': {file_path: analyze_file_metrics(file_path, cleansed_lines)}}


def analyze_file_metrics(filename, cleansed_lines):
    file_methods = analyze_method_metrics(filename, cleansed_lines)
    nbnc_lines = calc_nbnc_lines(cleansed_lines)
    return nbnc_lines, len(cleansed_lines), file_methods

def analyze_method_metrics(filename, cleansed_lines):
    file_methods = []
    processing_line = 0
    physical_lines = len(cleansed_lines)
    while processing_line < physical_lines:
        method_analyzer = MethodAnalyzer(filename, processing_line, cleansed_lines)
        method_analyzer.calc_method_metrics()
        processing_line, method_metrics = method_analyzer.get_method_metrics()
        method_name = method_metrics['method_name']
        if method_name:
            file_methods.append(method_metrics)
        processing_line += 1
    return file_methods

def calc_nbnc_lines(cleansed_lines):
    nbnc_lines = 0
    for line in cleansed_lines:
        # Filter comment and blank lines
        if line:
            nbnc_lines += 1
    return nbnc_lines

# For good performance, compile regular expression beforehand
_CONDITION_CC_REGEXP = re.compile(
    r'^\s*(}\s*else(\s+if)?|if|for)\b')
_DEFAULT_CC_REGEXP = re.compile(r'(^|\s)default\s*:')
_CASE_CC_REGEXP = re.compile(r'(^|\s)case\b.*?\s*:')
_CODE_DEPTH_REGEXP = re.compile(r'^\s*(if|}\s*else(\s+if)?|for|switch|select|.*?\bfunc)\b')
_METHOD_DEFINE_REGEXP = re.compile(r'^\s*(?:.+\s)?func\s+(\(.*?\))?\s*(\w+)\s*\(')
_SWITCH_CCA_CC_REGEXP = re.compile(r'^(\s*switch\s+|\s*switch\s*\S*\s*{)$')

class MethodAnalyzer(object):
    def __init__(self, filename, processing_line, cleansed_lines):
        self._filename = filename
        self._cleansed_lines = cleansed_lines
        self._processing_line = processing_line
        self._start_linenum = processing_line
        self._end_linenum = 0
        self._code_cc = 1 # cc of method self is 1
        self._nbnc_loc = -1 # don't calc function name line
        self._unclosed_block = []
        self._max_depth = 1
        self._method_name = ''
        self._mutil_line_condition = ''
        self._cleansed_info = (-1, '', '')
        self._code_cca_cc = 1  # cca_cc of method self is 1

    @staticmethod
    def get_indent_level(line):
        indent = 0
        for char in line:
            if char != ' ' and char != '\t':
                break
            indent += 1
        return indent

    def get_next_nbnc_line(self, linenum):
        for next_linenum in range(linenum + 1, len(self._cleansed_lines)):
            next_line = (self._cleansed_lines[next_linenum]).strip()
            if next_line:
                return next_line
        return ''

    def cleanse_string_line(self, linenum):
        if linenum == self._cleansed_info[0]:
            return self._cleansed_info[1]
        line, string_start = codecleanser.cleanse_string_line(
            self._cleansed_lines[linenum], self._cleansed_info[2])
        self._cleansed_info = (linenum, line, string_start)
        return line

    def find_method_name(self):
        method_line = self.cleanse_string_line(self._processing_line)
        if not method_line:
            return ''
        method_name = ''
        match_result = _METHOD_DEFINE_REGEXP.match(method_line)
        if match_result:
            method_name = match_result.group(2)
        return method_name

    def set_method_starting(self, linenum, method_name):
        self._method_name = method_name + '()'
        self._unclosed_block.append(self._cleansed_lines[self._processing_line])
        self._start_linenum = self._processing_line
        self._processing_line = linenum

    def find_method_left_bracket(self, linenum, method_name, method_line):
        left_bracket_pos = method_line.find('{')
        while left_bracket_pos != -1:
            line_without_body = method_line[:left_bracket_pos]
            if line_without_body.count('(') == line_without_body.count(')'):
                self.set_method_starting(linenum, method_name)
                return True
            left_bracket_pos = method_line.find('{', left_bracket_pos + 1)
        return False

    @staticmethod
    def is_invalid_method_definition(method_line):
        if len(method_line) > 4096: # Filter abnormal file context.
            return True
        # can not find '{', but find '}', not a method.
        if '}' in method_line:
            return True
        return False

    def find_method_starting(self, method_name):
        method_line = ''
        saved_cleansed_info = self._cleansed_info
        for linenum in range(self._processing_line, len(self._cleansed_lines)):
            start_line = self.cleanse_string_line(linenum)
            if not start_line:
                continue
            method_line += ' ' + start_line
            if self.find_method_left_bracket(linenum, method_name, method_line):
                break
            if self.is_invalid_method_definition(method_line):
                break
        if not self._method_name:
            self._cleansed_info = saved_cleansed_info
        return self._method_name != ''

    def find_method_definition(self):
        while self._processing_line < len(self._cleansed_lines):
            method_name = self.find_method_name()
            if method_name and self.find_method_starting(method_name):
                return self.get_indent_level(self._cleansed_lines[self._start_linenum])
            self._processing_line += 1
        return 0

    def find_condition_expression(self):
        condition_line = self._mutil_line_condition
        condition_match = _CONDITION_CC_REGEXP.search(condition_line)
        if not condition_match:
            self._mutil_line_condition = ''
            return ''

        condition_line = condition_line[condition_match.start():]
        left_bracket_pos = condition_line.find('{')
        if left_bracket_pos != -1:
            self._mutil_line_condition = condition_line[left_bracket_pos + 1:]
            return condition_line[:left_bracket_pos]
        self._mutil_line_condition = condition_line
        return ''

    def calc_switch_cc(self, linenum, line):
        case_match = _CASE_CC_REGEXP.findall(line)
        if case_match and self.get_next_nbnc_line(linenum) != 'fallthrough':
            self._code_cc += len(case_match)

        default_match = _DEFAULT_CC_REGEXP.findall(line)
        if default_match:
            self._code_cc += len(default_match)

        # cmetricsPlus add CCA
        switch_match = _SWITCH_CCA_CC_REGEXP.findall(line)
        if switch_match:
            self._code_cca_cc += len(switch_match)

    def cal_condition_cc(self, line):
        self._mutil_line_condition += ' ' + line
        condition_line = self.find_condition_expression()
        while condition_line:
            condition_cc = condition_line.count("||") + condition_line.count("&&")
            self._code_cc += 1 + condition_cc
            self._code_cca_cc += 1 + condition_cc
            condition_line = self.find_condition_expression()
        return

    def calc_method_cc(self, linenum, line):
        self.cal_condition_cc(line)
        self.calc_switch_cc(linenum, line)

    def calc_nbnc_loc(self):
        self._nbnc_loc += 1

    def update_unclosed_block(self, linenum, line):
        right_bracket = line.find('}')
        if right_bracket != -1 and '{' not in line[:right_bracket] and self._unclosed_block:
            self._unclosed_block.pop()
        if linenum == self._processing_line:
            return
        if _CODE_DEPTH_REGEXP.match(line):
            self._unclosed_block.append(line)
        elif '{' in line:
            if not self._unclosed_block or self._unclosed_block[-1][-1:] == '{':
                self._unclosed_block.append('{')
            else:
                old_block = self._unclosed_block[-1]
                self._unclosed_block.pop()
                self._unclosed_block.append(old_block + line)

    def update_max_depth(self):
        if self._max_depth >= len(self._unclosed_block):
            return
        new_depth = 0
        for block in self._unclosed_block:
            if block != '{' and '{' in block:
                new_depth += 1
        if new_depth > self._max_depth:
            self._max_depth = new_depth

    def immediately_pop_closed_block(self, line):
        # Current line has matched close bracket
        left_bracket = line.find('{')
        if left_bracket == -1:
            return
        bracket_exp = line[left_bracket:]
        has_closed = bracket_exp.count('}') >= bracket_exp.count('{')
        if has_closed and self._unclosed_block:
            self._unclosed_block.pop()

    def calc_max_depth(self, linenum, line):
        self.update_unclosed_block(linenum, line)
        self.update_max_depth()
        self.immediately_pop_closed_block(line)

    def find_end_of_method(self, linenum, line, start_indent):
        if line[0] != '}' and line[-1] != '}':
            return False
        if len(self._unclosed_block) == 0:
            return True
        end_indent = self.get_indent_level(self._cleansed_lines[linenum])
        return end_indent <= start_indent

    def calc_method_metrics(self):
        start_indent = self.find_method_definition()
        self._end_linenum = len(self._cleansed_lines) - 1
        for linenum in range(self._processing_line, len(self._cleansed_lines)):
            line = self.cleanse_string_line(linenum)
            if not line:
                continue
            self.calc_nbnc_loc()
            self.calc_max_depth(linenum, line)
            self.calc_method_cc(linenum, line)
            if self.find_end_of_method(linenum, line, start_indent):
                self._end_linenum = linenum
                return

    def get_method_metrics(self):
        return (self._end_linenum,
                {'method_name': self._method_name,
                 'start_line': self._start_linenum + 1, 'end_line': self._end_linenum + 1,
                 'cyclomatic_complexity': self._code_cc, 'max_depth': self._max_depth,
                 'nbnc_loc': self._nbnc_loc, 'cca_cyclomatic_complexity': self._code_cca_cc})
