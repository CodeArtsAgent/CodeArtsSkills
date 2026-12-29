import re
from utils import codecleanser


def proc(file_path, cleansed_lines, config_data):
    return {'file_metrics': {file_path: analyze_file_metrics(file_path, cleansed_lines)}}


def analyze_file_metrics(filename, cleansed_lines):
    file_methods = analyze_methods_metrics(filename, cleansed_lines)
    nbnc_lines = calc_nbnc_lines(cleansed_lines)
    return nbnc_lines, len(cleansed_lines), file_methods

def analyze_methods_metrics(filename, cleansed_lines):
    file_methods = []
    processing_line = 0
    physical_lines = len(cleansed_lines)
    while processing_line < physical_lines:
        processing_line, closure_methods = \
            analyze_closure_metrics(filename, processing_line, cleansed_lines)
        file_methods += closure_methods
        processing_line += 1
    return file_methods

def analyze_closure_metrics(filename, processing_line, cleansed_lines):
    method_analyzer = MethodAnalyzer(filename, processing_line, cleansed_lines)
    method_analyzer.calc_method_metrics()
    methods_metrics = method_analyzer.get_method_metrics()
    closure_methods = []
    for method_metrics in methods_metrics:
        method_name = method_metrics['method_name']
        if method_name:
            closure_methods.append(method_metrics)
    processing_line = methods_metrics[0]['end_line'] - 1
    return processing_line, closure_methods

def calc_nbnc_lines(cleansed_lines):
    nbnc_lines = 0
    for line in cleansed_lines:
        # Filter comment and blank lines
        if line:
            nbnc_lines += 1
    return nbnc_lines

# For good performance, compile regular expression beforehand
_CONDITION_CC_REGEXP = re.compile(r'(^|\s)(if|elif|else|for|while|except|with)\b')
_CONDITION_OPER_REGEXP = re.compile(r'\b(or|and)\b')
_METHOD_DEFINE_REGEXP = re.compile(r'^\s*(?:.+\s)?def\s+(\w+[^\(=]*)\s*\(')
_3ElEMENT_REGEXP = re.compile(r' if\b.+?\belse\b')

class MethodAnalyzer(object):
    def __init__(self, filename, processing_line, cleansed_lines):
        self._filename = filename
        self.methods_metrics = []
        self._cleansed_lines = cleansed_lines
        self._processing_line = processing_line
        self._start_linenum = processing_line
        self._end_linenum = 0
        self._code_cc = 1 # cc of method self is 1
        self._nbnc_loc = 0
        self._unclosed_block = []
        self._unclosed_bracket = 0
        self._max_depth = 1
        self._method_name = ''
        self._mutil_line_condition = ''
        self._cleansed_info = (-1, '', '')

    @staticmethod
    def get_indent_level(line):
        indent = 0
        for char in line:
            if char != ' ' and char != '\t':
                break
            indent += 1
        return indent

    @staticmethod
    def is_not_complete_expression(line):
        return (line.count('[') != line.count(']')
                or line.count('(') != line.count(')')
                or line.count('{') != line.count('}')
                or line.count('"') % 2 == 1
                or line[-1] == '\\')

    def get_next_nbnc_line(self, linenum):
        for next_linenum in range(linenum + 1, len(self._cleansed_lines)):
            next_line = self._cleansed_lines[next_linenum]
            if next_line.lstrip():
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
            next_line = self.get_next_nbnc_line(self._processing_line).lstrip()
            if next_line and next_line[0] == '(':
                method_line += '('

        method_name = ''
        match_result = _METHOD_DEFINE_REGEXP.match(method_line)
        if match_result:
            name_string = match_result.group(1)
            method_name = (name_string.split()[-1]).rstrip(' ')
        return method_name

    def set_method_starting(self, linenum, method_name):
        self._method_name = method_name + '()'
        self._unclosed_block.append(self._cleansed_lines[self._processing_line])
        self._start_linenum = self._processing_line
        self._processing_line = linenum + 1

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
            if method_line.count('(') == method_line.count(')') and ':' in method_line:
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

    def find_condition_expression(self):
        condition_line = self._mutil_line_condition
        condition_match = _CONDITION_CC_REGEXP.search(condition_line)
        if not condition_match:
            self._mutil_line_condition = ''
            return ''

        condition_end = condition_line.find(':', condition_match.start())
        while condition_end != -1:
            condition_exp = condition_line[:condition_end]
            if self.is_not_complete_expression(condition_exp):
                condition_end = condition_line.find(':', condition_end + 1)
                continue
            self._mutil_line_condition = condition_line[condition_end + 1:]
            return condition_exp
        return ''

    def calc_normal_condition_cc(self):
        condition_line = self.find_condition_expression()
        while condition_line:
            condition_oper = _CONDITION_OPER_REGEXP.findall(condition_line)
            self._code_cc += 1 + len(condition_oper)
            condition_line = self.find_condition_expression()

    def calc_3element_exp_cc(self):
        condition_exp = self._mutil_line_condition
        if ' if' not in condition_exp:
            return
        matched_exp = _3ElEMENT_REGEXP.search(condition_exp)
        if matched_exp:
            self._code_cc += 2
            self._code_cc += len(_CONDITION_OPER_REGEXP.findall(matched_exp.group()))
            self._mutil_line_condition = condition_exp[matched_exp.end():]

    def calc_method_cc(self, line):
        self._mutil_line_condition += ' ' + line
        self.calc_normal_condition_cc()
        self.calc_3element_exp_cc()

    def calc_nbnc_loc(self):
        self._nbnc_loc += 1

    def calc_max_depth(self, linenum, line):
        depth_line = ''
        if len(self._unclosed_block) > 1 and self._unclosed_block[-1][-1] != ':':
            depth_line = self._unclosed_block.pop()

        indent_level = self.get_indent_level(self._cleansed_lines[linenum])
        while len(self._unclosed_block) > 1: # function name line is 1
            if indent_level <= self.get_indent_level(self._unclosed_block[-1]):
                self._unclosed_block.pop()
            else:
                break

        depth_line += ' ' * indent_level + line
        not_complete_exp = self.is_not_complete_expression(depth_line)
        ## ':' is not depth expression, eg:
        ## if 'aaa' in {'aaa': 1, 'bbb':
        ##    2 }:
        if not_complete_exp and depth_line[-1] == ':':
            depth_line = depth_line[:-1]
        if not_complete_exp or depth_line[-1] == ':':
            self._unclosed_block.append(depth_line)
            new_depth = len(self._unclosed_block)
            if self._unclosed_block[-1][-1] != ':':
                new_depth = new_depth - 1
            if new_depth > self._max_depth:
                self._max_depth = new_depth

    def in_incomplete_statement(self, line):
        # DocString may have a less indent level.
        if self._cleansed_info[2]:
            return True
        self._unclosed_bracket += line.count('(') - line.count(')')
        self._unclosed_bracket += line.count('{') - line.count('}')
        if self._unclosed_bracket > 0:
            return True
        return False

    def is_end_of_method(self, linenum):
        next_line = self.get_next_nbnc_line(linenum)
        if not next_line:
            return True
        # In a string, it's indentation is free.
        if next_line.lstrip()[:1] in '"\'':
            return False
        return self.get_indent_level(next_line) <= self.get_indent_level(self._unclosed_block[0])

    def analyzer_closure(self, linenum, line):
        if line[:4] != 'def ':
            return linenum
        processing_line, closure_methods = \
            analyze_closure_metrics(self._filename, linenum, self._cleansed_lines)
        self.methods_metrics += closure_methods
        return processing_line

    def calc_method_metrics(self):
        self.find_method_definition()
        self._end_linenum = len(self._cleansed_lines) - 1
        linenum = self._processing_line
        complete_statement = True
        while linenum < len(self._cleansed_lines):
            line = self.cleanse_string_line(linenum)
            # The function may have only 1 line, like: def xxx(yyy): pass
            if complete_statement and self.is_end_of_method(linenum - 1):
                self._end_linenum = linenum - 1
                return
            if not line:
                linenum += 1
                continue
            self.calc_nbnc_loc()
            self.calc_max_depth(linenum, line)
            self.calc_method_cc(line)
            closure_linenum = self.analyzer_closure(linenum, line)
            if closure_linenum == linenum:
                complete_statement = not self.in_incomplete_statement(line)
            linenum = closure_linenum + 1

    def get_method_metrics(self):
        self.methods_metrics.insert(
            0,
            {'method_name': self._method_name,
             'start_line': self._start_linenum + 1,
             'end_line': self._end_linenum + 1,
             'cyclomatic_complexity': self._code_cc,
             'cca_cyclomatic_complexity': self._code_cc,
             'max_depth': self._max_depth,
             'nbnc_loc': self._nbnc_loc})
        return self.methods_metrics
