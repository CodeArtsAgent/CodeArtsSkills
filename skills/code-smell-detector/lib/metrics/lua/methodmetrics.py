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
_CONDITION_CC_REGEXP = re.compile(r'(^|\s)(if|elseif|else|for|while|until)\b')
_CONDITION_END_REGEXP = re.compile(r'(^|\s)(do|then|else)\b')
_CONDITION_OPER_REGEXP = re.compile(r'(^|\s)(or|and)\b')
_DEPTH_START_KEY_REGEXP = re.compile(r'^\s*(if|for|while|repeat)\b|.*?\bfunction\b')
_DEPTH_END_KEY_REGEXP = re.compile(r'(^|\s)(end|until)\b')
_METHOD_DEFINE_REGEXP = re.compile(r'^\s*(?:.*?)\bfunction\b\s*([^\(=\s]*)\s*\(')

class MethodAnalyzer(object):
    def __init__(self, filename, processing_line, cleansed_lines):
        self._filename = filename
        self._cleansed_lines = cleansed_lines
        self._processing_line = processing_line
        self._start_linenum = processing_line
        self._end_linenum = 0
        self._code_cc = 1 # cc of method self is 1
        self._nbnc_loc = -1 # don't calc function name line
        self._unmatch_end = 1
        self._max_depth = 1
        self._method_name = ''
        self._mutil_line_condition = ''
        self._cleansed_info = (-1, '', '')

    def get_next_nbnc_line(self, linenum):
        for next_linenum in range(linenum + 1, len(self._cleansed_lines)):
            next_line = (self._cleansed_lines[next_linenum]).lstrip()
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
        # merge next line '(' to current method_line for find method name.
        if method_line.count('(') == 0:
            next_line = self.get_next_nbnc_line(self._processing_line)
            if next_line and next_line[0] == '(':
                method_line += '('

        method_name = ''
        match_result = _METHOD_DEFINE_REGEXP.match(method_line)
        if match_result:
            name_string = match_result.group(1)
            if name_string:
                method_name = name_string
            else:
                match_string = match_result.group(0)
                function_prefix = match_string[:match_string.find('=') + 1].strip(' =')
                if function_prefix:
                    method_name = function_prefix.split()[-1]
        return method_name

    def set_method_starting(self, linenum, method_name):
        self._method_name = method_name + '()'
        self._start_linenum = self._processing_line
        self._processing_line = linenum

    @staticmethod
    def is_invalid_method_define(method_line):
        if len(method_line) > 4096: # Filter abnormal file context.
            return True
        left_round_bracket = method_line.count('(')
        right_round_bracket = method_line.count(')')
        unmatch_bracket = left_round_bracket - right_round_bracket
        return unmatch_bracket < 0

    def find_method_starting(self, method_name):
        method_line = ''
        saved_cleansed_info = self._cleansed_info
        for linenum in range(self._processing_line, len(self._cleansed_lines)):
            start_line = self.cleanse_string_line(linenum)
            if not start_line:
                continue
            method_line += ' ' + start_line
            if method_line.count('(') == method_line.count(')'):
                self.set_method_starting(linenum, method_name)
                break
            if self.is_invalid_method_define(method_line):
                break
        if not self._method_name:
            self._cleansed_info = saved_cleansed_info
        return self._method_name != ''

    def find_method_definition(self):
        while self._processing_line < len(self._cleansed_lines):
            method_name = self.find_method_name()
            if method_name and self.find_method_starting(method_name):
                return
            self._processing_line += 1
        return

    def find_condition_expression(self, linenum):
        condition_line = self._mutil_line_condition
        condition_match = _CONDITION_CC_REGEXP.search(condition_line)
        if not condition_match:
            self._mutil_line_condition = ''
            return ''
        condition_end = _CONDITION_END_REGEXP.search(condition_line)
        if condition_end:
            end_pos = condition_end.start() + len(condition_end.group(0))
            self._mutil_line_condition = condition_line[end_pos:]
            return condition_line[:end_pos]

        # for 'until', find the end of the condition
        if condition_line[-3:] == ' or' or condition_line[-4:] == ' and':
            return ''
        next_line = self.get_next_nbnc_line(linenum)
        if (next_line == '' or
                (re.match(r'[a-zA-Z_0-9(){}\[\]]', condition_line[-1])
                 and re.match(r'[a-zA-Z_0-9(){}\[\]]', next_line[-1])
                 and (next_line[:3] != 'or ' and next_line[:4] != 'and '))):
            self._mutil_line_condition = ''
            return condition_line
        return ''

    def calc_method_cc(self, linenum, line):
        self._mutil_line_condition += ' ' + line
        condition_line = self.find_condition_expression(linenum)
        while condition_line:
            condition_oper = _CONDITION_OPER_REGEXP.findall(condition_line)
            self._code_cc += 1 + len(condition_oper)
            condition_line = self.find_condition_expression(linenum)
        return

    def calc_nbnc_loc(self):
        self._nbnc_loc += 1

    def calc_max_depth(self, linenum, line):
        if linenum > self._start_linenum and _DEPTH_START_KEY_REGEXP.match(line):
            self._unmatch_end += 1
        if self._unmatch_end > self._max_depth:
            self._max_depth = self._unmatch_end
        if _DEPTH_END_KEY_REGEXP.search(line):
            self._unmatch_end -= 1

    def is_end_of_method(self):
        return self._unmatch_end == 0

    def calc_method_metrics(self):
        self.find_method_definition()
        self._end_linenum = len(self._cleansed_lines) - 1
        for linenum in range(self._processing_line, len(self._cleansed_lines)):
            line = self.cleanse_string_line(linenum)
            if not line:
                continue
            self.calc_nbnc_loc()
            self.calc_max_depth(linenum, line)
            self.calc_method_cc(linenum, line)
            if self.is_end_of_method():
                self._end_linenum = linenum
                return

    def get_method_metrics(self):
        return (self._end_linenum,
                {'method_name': self._method_name,
                 'start_line': self._start_linenum + 1, 'end_line': self._end_linenum + 1,
                 'cyclomatic_complexity': self._code_cc, 'max_depth': self._max_depth,
                 'nbnc_loc': self._nbnc_loc,'cca_cyclomatic_complexity': self._code_cc})
