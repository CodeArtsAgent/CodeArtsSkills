import re
import os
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
    r'(?<!#)(^|\s)((}\s*)?(else(\s+if)?|while|catch)|if|for|foreach|for_each)\b')
_DEFAULT_CC_REGEXP = re.compile(r'(^|\s)default\s*(:|->|$)')
_CASE_CC_REGEXP = re.compile(r'(^|\s)case\b.*?(:|=>|->|$)')
_SWITCH_CCA_CC_REGEXP = re.compile(r'\bswitch\b')
_CODE_DEPTH_REGEXP = re.compile(
    r'^\s*(?<!#)\s*(if|}?\s*else(\s+if)?|try|}?\s*catch|}?\s*finally' +
    r'|for|foreach|for_each|switch|do|while)\b' +
    r'|\bmatch\b.*{')
_MULTIPLE_LINE_DEFINE_REGEXP = re.compile(r'^\s*#\s*define\s+.*\\\s*$')
_SYS_KEYWORD_REGEXP = re.compile(
    r'\b(if|else|for|foreach|for_each|while|switch|catch' +
    r'|__aligned(__)?|__attribute__|alignas|alignof)\b')
# ? and : should be in the same line.
# map<?, ?> m; or int? i; is not a ternary expression.
_QUESTION_MARK_REGEXP = re.compile(r'((^|\w)\?\.(\w|$)|(\s+|^)\?\??(\s+|$))')
_MACRO_DEFINE_REGEXP = re.compile(r'^[A-Z_0-9]+$')
## give up the method like:
## A_MACRO {
##    //do something
## }
_NORMAL_METHOD_DEFINE_REGEXP = re.compile(
    r'^\s*(?P<name>[^{(]+)\s*(?P<postfix>\(|=>|=\s*\[)')

class MethodAnalyzer(object):
    def __init__(self, filename, processing_line, cleansed_lines):
        self._filename = filename
        self._jsts_file_type = ['.js', 'jsx', '.ts', 'tsx', 'ets']
        self._cleansed_lines = cleansed_lines
        self._processing_line = processing_line
        self._start_linenum = processing_line
        self._end_linenum = 0
        self._code_cc = 1 # cc of method self is 1
        self._nbnc_loc = 0
        self._max_depth = 1
        self._unclosed_block = []
        self._method_name = ''
        self._unmatch_bracket = 0
        self._in_macro = False
        self._mutil_line_condition = ''
        self._cleansed_info = (-1, '', '')
        self._preline_is_case = False
        self._has_pretreatment = False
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

    @staticmethod
    def parentheses_is_matched(line):
        parentheses = 0
        for char_value in line:
            if char_value == '(':
                parentheses += 1
            elif char_value == ')':
                parentheses -= 1
                if parentheses < 0:
                    break
        return parentheses == 0

    def line_in_macro(self, line):
        # line can is a blank line
        # link:
        # #define XXX \
        #    xxxx \ (wrong '\')
        #         (blank line)
        if _MULTIPLE_LINE_DEFINE_REGEXP.match(line): # ignore macro.
            self._in_macro = True
            return False  # Caller need to handle the #define line.
        if self._in_macro:
            # Ignore comment line in macro define.
            if not re.search(r'\\\s*$', line):
                self._in_macro = False
            return True
        return False

    def cleanse_string_line(self, linenum):
        if linenum == self._cleansed_info[0]:
            return self._cleansed_info[1]
        line, string_start = codecleanser.cleanse_string_line(
            self._cleansed_lines[linenum], self._cleansed_info[2])
        self._cleansed_info = (linenum, line, string_start)
        return line

    def extract_js_method_name(self, method_name, method_prefix, is_arrow_func):
        prefix_line = method_prefix.strip(' *')
        # filter '[]' for 'aaa[a + b] = function() {}'
        prefix_line = re.sub(r'\[.+\]', '', prefix_line)
        prefix_words = prefix_line.split()
        if not prefix_words:
            return method_name
        ## aaa = function() {} or aaa: function() {}
        if method_name in ['function', 'async'] and prefix_line[-1:] in [':', '=']:
            temp_words = prefix_line.rstrip(' :=').split()
            if temp_words:
                method_name = temp_words[-1]
        elif method_name[-1:] == '=': # const aaa = ({xxx}) => {}
            method_name = prefix_words[-1]
        elif method_name[-1:] == ':' and prefix_words[0] == 'let': # let sum: (xxx) = function() {}
            if method_name == ':':
                method_name = prefix_words[-1]
            else:
                method_name = method_name.rstrip(':')
        elif (prefix_words[-1] == '=' and len(prefix_words) >= 2 and
                is_arrow_func): # const aaa = x => {}
            method_name = prefix_words[-2]
        elif (self._filename[-3:] in ['.js', 'jsx'] and
                prefix_words[-1] not in ['function', 'async', 'get', 'set', 'static']):
            method_name = ''
        return method_name.lstrip('$')

    @staticmethod
    def ignore_js_frame_and_class_function(method_name):
        if method_name in ['exports.initController', 'exports.onPageletLoad',
            'exports.onPageletDestroy', 'exports.initModel']:
            return True
        return re.match(r'[A-Z]', method_name[method_name.rfind('.') + 1:]) != None

    def find_method_name(self):
        method_line = self.cleanse_string_line(self._processing_line)
        # Blank line will block the abnormal macro define.
        # like:
        # #define AAA \
        #     aaa() \
        #           \
        #           (a blank line)
        if self.line_in_macro(method_line):
            return ''
        if (self._processing_line > 0 and
                (self._cleansed_lines[self._processing_line - 1].rstrip())[-1:] == '\\'):
            return ''
        if not method_line or method_line[0] == '#':
            return ''

        # merge next line '(' to current method_line for find method name.
        if '(' not in method_line:
            next_line = self.get_next_nbnc_line(self._processing_line)
            if next_line and next_line[0] == '(':
                method_line += '('
        method_name = ''
        match_result = _NORMAL_METHOD_DEFINE_REGEXP.match(method_line)
        if match_result:
            name_string = match_result.group('name')
            file_extension = self._filename[-3:]
            is_ts_or_js = file_extension in self._jsts_file_type
            ## remove generic expression
            if file_extension == '.cj' or is_ts_or_js:
                name_string = re.sub(r'<.+>', '', name_string)
            # cmetricsPlus modify for "list index out of range" typescript code: <T>(a: T): T => a;
            name_split = name_string.split()
            if name_split:
                method_name = name_split[-1]
            else:
                method_name = name_string
            method_pos = method_line.rfind(method_name, 0, match_result.end())
            method_prefix = method_line[:method_pos]
            ## it is not method:
            ## private Abc abc = new Abc() {...};
            if 'new' in method_prefix and re.search(r'\bnew\b', method_prefix):
                return ''
            if not is_ts_or_js:
                # support global lambda function for c++: auto func = [xxx](xxx) -> {}
                if '[' in match_result.group('postfix'):
                    return method_name
                if '=' in name_string and '[' in name_string and method_name[-1:] == ']':
                    method_name = name_string[:name_string.find('=')]
                    return ''.join(method_name.strip().split()[-1:])
                ## it is not method: template<typename T, uint32 (*func)(xxx)>
                ## it is not method: xxx = xxx func(xxx)
                ## support C++11 function definition style: auto func() -> return_type {}
                method_postfix = method_line[match_result.end():] + '{)'
                end_pos = method_postfix.find(')')
                if end_pos == -1:
                    method_postfix = ''
                method_postfix = method_postfix[end_pos + 1 : method_postfix.find('{')].lstrip()
                if method_postfix[:2] == '->':
                    method_postfix = method_postfix[2:]
                if (method_prefix.rstrip()[-1:] == ',' or
                        '=' in method_prefix or
                        method_prefix.count('<') > method_prefix.count('>') or
                        method_postfix.count('<') < method_postfix.count('>')):
                    return ''
            else:
                # filter c++ lambda function
                if '[' in match_result.group('postfix'):
                    return ''
                method_name = self.extract_js_method_name(
                    method_name, method_prefix, match_result.group('postfix') == '=>')
                if self.ignore_js_frame_and_class_function(method_name):
                    return ''
        return method_name

    def adjust_method_name(self, method_name, method_line):
        ## For the following function style:
        ## DECL(int) my_func((int a)) { xxx; }
        ## or FUNC(StatusType, OS_CODE) PostSem(VAR(SemRefType, AUTOMATIC) Sem) { xxx; }
        ## or public static boolean my_func(@NonNull Context context, @Size(min = 1) @NonNull String s) { xxx; }
        ## or void __attribute__((destructor)) destroy_func() { xxx; }
        ## or OneClass::Constructor(int a, int b) : _a(a), _b(b) { xxx; }
        ## or int (*ReturnFuncPointer(int x))(int, int)
        ## or inline func() conditional[xxx && (xxx, xxx)] { }
        operator_list = ['()', '*', '**', '&', '&&']
        if method_name not in operator_list:
            method_name = method_name.lstrip('(*&')
        ## for Cangjie: operator func()() {}
        if method_name == 'func' and self._filename[-3:] == '.cj' and \
            re.search(r'\boperator\s+func\s*\(\)\s*\(', method_line):
            return '()'
        ## for c/c++: 'operator()() {}'
        if method_name == 'operator' and self._filename[-5:] != '.java' and \
            self._filename[-3:] not in self._jsts_file_type and \
            re.search(r'\boperator\s*\(\)\s*\(', method_line):
            return '()'
        if method_line.count('(') <= 1:
            return method_name

        adjusted_name = method_line[:method_line.find('{') + 1]
        param_setting = adjusted_name.find(':')
        while param_setting != -1:
            if adjusted_name[param_setting : param_setting + 2] != '::':
                break
            param_setting = adjusted_name.find(':', param_setting + 2)
        if param_setting != -1:
            adjusted_name = adjusted_name[:param_setting].rstrip()

        compile_condition = adjusted_name.rfind('conditional[')
        if compile_condition != -1:
            adjusted_name = adjusted_name[:compile_condition].rstrip()

        left_parenthese = adjusted_name.rfind('(')
        while left_parenthese != -1:
            func_param = adjusted_name[left_parenthese:]
            if self.parentheses_is_matched(func_param):
                adjusted_name = adjusted_name[:left_parenthese].strip()
                # Remove the parameter furthering for ReturnFuncPointer function model
                if adjusted_name[-1:] != ')' and adjusted_name[-13:] != '__attribute__':
                    break
                adjusted_name = adjusted_name[:-1]
            left_parenthese = adjusted_name.rfind('(', 0, left_parenthese)

        if (left_parenthese == -1 or not adjusted_name or
            adjusted_name.count('(') != adjusted_name.count(')')):
            return method_name
        adjusted_name = adjusted_name.split()[-1]
        if adjusted_name not in operator_list:
            adjusted_name = adjusted_name.lstrip('(*&')
        return adjusted_name

    def set_method_starting(self, linenum, method_name, method_line, start_line):
        adjusted_name = self.adjust_method_name(method_name, method_line)
        if not adjusted_name:
            return
        # Filter unknown scenario to find wrong method name.
        if _SYS_KEYWORD_REGEXP.match(adjusted_name) or re.search(r'[\\,]', adjusted_name):
            return
        if re.match(r'[^~\w]', adjusted_name[0]):
            operator_exp = r'\boperator\b\s*'
            if self._filename[-3:] == '.cj':
                operator_exp += r'(\s*\bfunc\b\s*)?'
            operator_match = re.search(operator_exp, method_line, re.MULTILINE | re.DOTALL)
            if (not operator_match or
                method_line[operator_match.end():].rstrip()[:len(adjusted_name)] != adjusted_name):
                return
        self._method_name = adjusted_name + '()'
        self._start_linenum = linenum - method_line[method_line.find(adjusted_name):].count('\n')
        self._processing_line = linenum
        function_indent_level = self.get_indent_level(self._cleansed_lines[self._start_linenum])
        self._unclosed_block.append(' ' * function_indent_level + self._method_name)
        self._unmatch_bracket += method_line.count('{') - method_line.count('}')
        self._unmatch_bracket -= start_line.count('{') - start_line.count('}')
        # nbnc loc doesn't calculate function name line.
        # but the line of starting with '{' should be calculated.
        if self._cleansed_lines[linenum].lstrip()[:1] != '{':
            self._nbnc_loc = -1

    def find_method_left_bracket(self, linenum, method_name, method_line):
        left_bracket_pos = method_line.find('{')
        while left_bracket_pos != -1:
            line_without_body = method_line[:left_bracket_pos]
            if self.parentheses_is_matched(line_without_body):
                break
            ## support the function style: var foo = (name) => ({name: 'john'})
            if self._filename[-3:] in self._jsts_file_type and line_without_body[-1:] == '(':
                temp_func_line = line_without_body[:-1].rstrip()
                if temp_func_line[-2:] == '=>' and self.parentheses_is_matched(temp_func_line):
                    left_bracket_pos -= 1
                    break
            left_bracket_pos = method_line.find('{', left_bracket_pos + 1)

        if left_bracket_pos == -1 and method_name in self._cleansed_lines[linenum]:
            if self._filename[-3:] == '.cj':
                function_body_mtch = re.search(r'\)\s*=', method_line)
                if function_body_mtch:
                    left_bracket_pos = function_body_mtch.start() + 1
            elif self._filename[-3:] in self._jsts_file_type:
                # arrow function with only one line
                arrow_pos = method_line.find('=>')
                if arrow_pos != -1:
                    left_bracket_pos = arrow_pos + 2
        return left_bracket_pos

    @staticmethod
    def find_closed_parentheses(line):
        closed_parentheses = -1
        parentheses_num = 0
        for char_num, char_value in enumerate(line):
            if char_value == '(':
                parentheses_num += 1
            elif char_value == ')':
                parentheses_num -= 1
                if parentheses_num <= 0:
                    closed_parentheses = char_num
                    break
        return closed_parentheses

    def check_method_parentheses_postfix(self, linenum, postfix_line):
        ## '{' , ':', '=>' should be after 'func(xxx)' for js/ts.
        if self._filename[-3:] in self._jsts_file_type:
            postfix_line = postfix_line.strip()
            if not postfix_line:
                postfix_line = self.get_next_nbnc_line(linenum).strip()
            return postfix_line[:1] not in ['{', ':'] and postfix_line[:2] != '=>'

        # The function name define should not contain empty line.
        empty_line = postfix_line.find('\n\n')
        if empty_line != -1 and postfix_line[empty_line:].strip()[:1] != '{':
            return True
        postfix_end = postfix_line.find('\n')
        if postfix_end != -1:
            postfix_line = postfix_line[:postfix_end]
        postfix_line = postfix_line.strip()
        if not postfix_line:
            return False
        # 'foo(xxx),' is not a function.
        if postfix_line[0] == ',':
            return True
        # Declares or calls a function.
        ## allow: auto func = []() -> {};
        if (postfix_line[0] == ';' or postfix_line[-1] == ';') and postfix_line[-2:] != '};':
            return True
        return False

    def check_method_without_left_bracket(self, linenum, method_name, method_line):
        if len(method_line) > 4096: # Filter fake method definition.
            return True
        # can not find '{', but find '}', not a method.
        if method_line.count('}') > method_line.count('{'):
            return True
        # ignore annotations
        if method_name[0] == '@':
            return True
        # cj function declaration, not a function definition
        if self._filename[-3:] == '.cj':
            if (re.search(r'\bforeign\s', method_line) or
                len(re.findall(r'\bfunc\s', method_line)) > 1):
                return True
        # ts function declaration, not a function definition
        elif self._filename[-3:] in self._jsts_file_type:
            if re.search(r'\bdeclare\s', method_line):
                return True
        name_pos = method_line.find(method_name)
        name_prefix = method_line[:name_pos]
        # java class not method, eg. java17 record
        if self._filename[-5:] == '.java' and \
            re.search(r'\brecord\b\s*$', name_prefix) and \
            method_name[0] >= 'A' and method_name[0] <= 'Z':
            return True

        name_line = method_line[name_pos:]
        closed_parenthese = self.find_closed_parentheses(name_line)
        if closed_parenthese != -1:
            postfix_line = name_line[closed_parenthese + 1:]
            return self.check_method_parentheses_postfix(linenum, postfix_line)
        return False

    def check_method_with_left_bracket(self, method_name, method_line, left_bracket_pos):
        function_end = method_line[:left_bracket_pos].rstrip()
        if function_end.count('(') != function_end.count(')'):
            return False
        last_char = function_end[-1:]
        # For old c style, '{' should be at the top of next line.
        if last_char == ';' and method_line[left_bracket_pos - 1 : left_bracket_pos] != '\n':
            return False
        ## non-function: uint32(*one_func_array[5])(void *) = {}
        ## non-function: macro_aaa()
        ##               class ccc {
        ##               }
        ## function: void foo() override { }
        if last_char in '=,':
            return False
        if last_char != ')' and re.match(_MACRO_DEFINE_REGEXP, method_name):
            return False
        param_postfix = function_end[function_end.rfind(')') + 1:]
        if last_char != ';' and re.search(
            r'\b(struct|class|enum|interface|static|public|private|final|namespace)\b', param_postfix):
            return False
        ## it is a class for c#:
        ## class EmployeeList<T> where T : Employee, IEmployee, System.IComparable<T>, new() {}
        if self._filename[-3:] == '.cs' and method_name == 'new' and re.search(
            r'\bwhere\b.+?:.+?\bnew()', function_end):
            return False
        return True

    def find_method_starting(self, method_name):
        method_line = ''
        saved_cleansed_info = self._cleansed_info
        for linenum in range(self._processing_line, len(self._cleansed_lines)):
            start_line = self.cleanse_string_line(linenum)
            if not start_line or start_line[0] == '#': # ignore pretreatment.
                if _MULTIPLE_LINE_DEFINE_REGEXP.match(start_line):
                    break
                method_line += '\n'
                continue
            method_line += '\n' + start_line
            if self.check_method_without_left_bracket(linenum, method_name, method_line):
                break
            left_bracket_pos = self.find_method_left_bracket(linenum, method_name, method_line)
            if left_bracket_pos != -1:
                if self.check_method_with_left_bracket(method_name, method_line, left_bracket_pos):
                    self.set_method_starting(linenum, method_name, method_line, start_line)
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
        closed_parenthese = self.find_closed_parentheses(condition_line)
        if '(' not in condition_line and ')' not in condition_line:
            closed_parenthese = len(condition_line) - 1
        self._mutil_line_condition = condition_line[closed_parenthese + 1:].strip(' {}')
        return condition_line[:closed_parenthese + 1]

    def calc_switch_cc(self, line):
        case_match = _CASE_CC_REGEXP.findall(line)
        if case_match:
            # cc of continuous 'case xx :' is only 1.
            if not self._preline_is_case:
                self._code_cc += len(case_match)
            self._preline_is_case = ':' in line
        else:
            self._preline_is_case = False

        default_match = _DEFAULT_CC_REGEXP.findall(line)
        if default_match:
            self._code_cc += len(default_match)

        switch_match = _SWITCH_CCA_CC_REGEXP.findall(line)
        if switch_match:
            self._code_cca_cc+= len(switch_match)

    def cal_condition_cc(self, line):
        self._mutil_line_condition += ' ' + line
        condition_line = self.find_condition_expression()
        while condition_line:
            condition_cc = condition_line.count("||") + condition_line.count("&&")
            self._code_cc += 1 + condition_cc
            self._code_cca_cc += 1 + condition_cc
            condition_line = self.find_condition_expression()
        return

    def cal_question_mark_cc(self, line):
        self._code_cc += len(_QUESTION_MARK_REGEXP.findall(line))
        self._code_cca_cc += len(_QUESTION_MARK_REGEXP.findall(line))

    def calc_method_cc(self, line):
        self.cal_condition_cc(line)
        self.calc_switch_cc(line)
        self.cal_question_mark_cc(line)

    def calc_nbnc_loc(self, line):
        if line:
            self._nbnc_loc += 1

    def update_max_depth(self):
        if self._max_depth >= len(self._unclosed_block):
            return
        new_depth = 0
        for block in self._unclosed_block:
            split_word = block.split()
            line = ''.join(split_word)
            if (line[:1] != '{' and
                    not list(filter(lambda x: x in line, ['={', ':{', '[{', '({', ',{', '},'])) and
                    'struct' not in split_word and 'class' not in split_word):
                new_depth += 1
        if new_depth > self._max_depth:
            self._max_depth = new_depth

    def process_nonstandard_block(self, linenum, line):
        """
        like the following code block, we should calc it's depth:
        FOR_EACH_XXX(xxx)
        {
            ...
        }
        """
        if '{' not in line:
            if (line[-1:] in ',;}=[]' or line[:1] == '#' or
                    not self.parentheses_is_matched(line) or
                    self.get_next_nbnc_line(linenum)[:1] != '{'):
                return
        # '{' in middle of line don't calculate the depth.
        elif line[-1:] != '{' or line.count('(') > line.count(')'):
            line = '{'
        last_pushed = ''
        if self._unclosed_block:
            last_pushed = self._unclosed_block.pop()
        if '{' in last_pushed:
            self._unclosed_block.append(last_pushed)
            ## other {} block, like: FOR_EACH_XXX {...}
            new_block = ' ' * self.get_indent_level(self._cleansed_lines[linenum]) + line
            self._unclosed_block.append(new_block)
        elif '{' in line:
            self._unclosed_block.append(last_pushed + ' ' + line)
        else:
            self._unclosed_block.append(last_pushed)
            new_block = ' ' * self.get_indent_level(self._cleansed_lines[linenum]) + line
            self._unclosed_block.append(new_block)

    def unclosed_block_append(self, linenum, line):
        if _CODE_DEPTH_REGEXP.match(line):
            new_block = ' ' * self.get_indent_level(self._cleansed_lines[linenum]) + line
            self._unclosed_block.append(new_block)
        else:
            self.process_nonstandard_block(linenum, line)

        if len(self._unclosed_block) > 1:
            new_unclosed_block = self._unclosed_block[-1]
            new_indent_level = self.get_indent_level(self._unclosed_block[-1])
            old_indent_level = self.get_indent_level(self._unclosed_block[-2])
            ## 'if (xxx) return' can not be popped immediately, repair it.
            if (new_indent_level <= old_indent_level and
                '{' not in self._unclosed_block[-1]):
                self._unclosed_block.pop()
                self._unclosed_block.pop()
                self._unclosed_block.append(new_unclosed_block)

    def unclosed_block_pop_without_bracket(self, line):
        """
        support the block without {}
        like:
         if (xxx)
           for (xxx)
             if (xxx) return;
        """
        if line[-1:] in ';}' and line[:1] != '{' and line.count(')') >= line.count('('):
            while self._unclosed_block:
                if '{' in self._unclosed_block[-1]:
                    break
                self._unclosed_block.pop()

    def unclosed_block_pop_with_bracket(self, linenum, line):
        if not self._unclosed_block or '}' not in line:
            return
        closed_indent_level = self.get_indent_level(self._cleansed_lines[linenum])
        unclosed_indent_level = self.get_indent_level(self._unclosed_block[-1])
        self._unclosed_block.pop()
        if closed_indent_level < unclosed_indent_level and self._unclosed_block:
            unclosed_indent_level = self.get_indent_level(self._unclosed_block[-1])
            if (closed_indent_level <= unclosed_indent_level and
                '{' not in self._unclosed_block[-1]):
                self._unclosed_block.pop()

        self.unclosed_block_pop_without_bracket(line)

    def calc_max_depth(self, linenum, line):
        if line[:1] == '}' or line.count('}') > line.count('{'):
            self.unclosed_block_pop_with_bracket(linenum, line)
        self.unclosed_block_append(linenum, line)
        self.update_max_depth()
        ## for 'if (xxx) return;', it should be popped
        if line[-1:] == ';':
            self.unclosed_block_pop_without_bracket(line)
        ## for '} else { xxx; }' or '{ xxx }', it should be popped immediately after append
        left_bracket = line.find('{')
        if left_bracket >= 0 and '}' in line[left_bracket + 1:] and line[-1:] != '{':
            self.unclosed_block_pop_with_bracket(linenum, line)

    def set_pretreatment_flag(self, line):
        has_pretreatment = (line and line[0] in '#@')
        self._has_pretreatment = self._has_pretreatment or has_pretreatment

    def find_end_of_method(self, linenum, line, start_indent):
        self._unmatch_bracket += line.count('{') - line.count('}')
        end_indent = self.get_indent_level(self._cleansed_lines[linenum])
        if (self._filename[-3:] in self._jsts_file_type and
                self._unmatch_bracket <= 0 and '}' not in line): # has not '{}'
            func_lines = ''
            for index in range(self._start_linenum, linenum + 1):
                func_lines += self._cleansed_lines[index]
            func_lines, _ = codecleanser.cleanse_string_line(func_lines, '')
            if func_lines.find('=>') != -1:
                next_line = self.get_next_nbnc_line(linenum)
                if next_line[:1] == '{': # '=>' is in current line, but '{' is in next line
                    return False
                ## xxx = () => (
                ##   ......
                ## )
                ## or arrow function with only one line
                return func_lines.count('(') <= func_lines.count(')')

        if '}' not in line:
            if linenum == self._start_linenum and self._filename[-3:] == '.cj':
                return re.search(r'\b(func|macro)\b.+?\)(:[^=]+)?=',
                    self._cleansed_lines[linenum]) != None
            return False

        return ((self._has_pretreatment and end_indent <= start_indent)
                or (not self._has_pretreatment and self._unmatch_bracket <= 0))

    def calc_method_metrics(self):
        start_indent = self.find_method_definition()
        self._end_linenum = len(self._cleansed_lines) - 1
        for linenum in range(self._processing_line, len(self._cleansed_lines)):
            line = self.cleanse_string_line(linenum)
            self.set_pretreatment_flag(line)
            self.calc_nbnc_loc(line)
            if self.line_in_macro(line):
                continue
            if not line or line[:1] == '#':
                continue
            if line[0] == '@':
                line = line[line.rfind(')') + 1:]
                line = line[line.rfind('}') + 1:]
                if not line:
                    continue
            self.calc_max_depth(linenum, line)
            self.calc_method_cc(line)
            if self.find_end_of_method(linenum, line, start_indent):
                self._end_linenum = linenum
                return

    def get_method_metrics(self):
        return (self._end_linenum,
                {'method_name': self._method_name,
                 'start_line': self._start_linenum + 1, 'end_line': self._end_linenum + 1,
                 'cyclomatic_complexity': self._code_cc, 'max_depth': self._max_depth,
                 'nbnc_loc': self._nbnc_loc, 'cca_cyclomatic_complexity': self._code_cca_cc})
