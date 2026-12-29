# -*- coding : utf-8-*-
import re


_STRING_PATTERN = r'(?<!\\)(\'(\\\'|.)*?\'|"(\\"|.)*?(?<!\\)"|`(\\`|.)*?(?<!\\)`)'
_STRING_REGEXP = re.compile(_STRING_PATTERN)

class CodeLinesCleanser(object):
    def __init__(self, language, cleansing_lines,
                 single_comment_symbol, start_comment_symbol, end_comment_symbol):
        self._language = language
        self._cleansed_lines = cleansing_lines
        self._single_comment_symbol = single_comment_symbol
        self._start_comment_symbol = start_comment_symbol
        self._end_comment_symbol = end_comment_symbol
        self._multi_comment_lines = ''
        self._quotation_mark = ''
        self._raw_string_delimiter = ''
        self._clike_raw_string_regexp = re.compile(
            r'^(.*?)\b(R|u8R|uR|UR|LR)"(?P<del>[^\s\\()]*)\((?P<end>.*)$')
        self._cj_raw_string_regexp = re.compile(r'^(.*?)(?P<del>#+)"(?P<end>.*?)$')
        self._rust_raw_string_regexp = re.compile(r'^(.*?)\b(b?r)(?P<del>#+)"(?P<end>.*?)$')

    def replace_fake_quotation_marks(self, linenum):
        cleansed_line = self._cleansed_lines[linenum]
        # Replace the '"' in string for finding out the boundary of string.
        cleansed_line = cleansed_line.replace("'\"'", "'$'").replace('"\'"', '"$"')
        cleansed_line = cleansed_line.replace(r'\\', '')
        cleansed_line = cleansed_line.replace(r'\'', r'\$')
        self._cleansed_lines[linenum] = cleansed_line

    def replace_escaped_quotation_marks(self, linenum):
        cleansed_line = self._cleansed_lines[linenum]
        # Replace the '\"' or '\`' in string for finding out the boundary of string.
        cleansed_line = cleansed_line.replace(r'\"', r'\$').replace(r'\`', r'\$')
        self._cleansed_lines[linenum] = cleansed_line

    @staticmethod
    def get_indent_level(line):
        indent = 0
        for char in line:
            if char != ' ' and char != '\t':
                break
            indent += 1
        return indent

    def containing_string_or_comment(self, line):
        start_comment_pattern = '\\' + '\\'.join(self._start_comment_symbol)
        end_comment_pattern = '\\' + '\\'.join(self._end_comment_symbol)
        multi_comment_pattern = '\\' +'\\'.join(self._start_comment_symbol) + '.*?' \
            + '\\' + '\\'.join(self._end_comment_symbol)
        in_comment_pattern = '\\' + '\\'.join(self._single_comment_symbol) + '|' \
            + start_comment_pattern + '((?!{}).)*$'.format(end_comment_pattern)
        string_and_comment = _STRING_PATTERN + '|' + multi_comment_pattern
        line = line[:512].replace('//*', '//').replace('*//', '*/')
        line = re.sub(string_and_comment, '', line)
        return (find_incomplete_string(line)[0] or re.search(in_comment_pattern, line))

    def process_raw_string_start(self, linenum):
        # R"delimiter(raw_characters)delimiter", eg: R"user(R'Mask)user"
        if self._multi_comment_lines or self._quotation_mark:
            return

        cleansed_line = self._cleansed_lines[linenum]
        while not self._raw_string_delimiter:
            raw_string_matched = None
            if self._language == 'clike':
                raw_string_matched = self._clike_raw_string_regexp.match(cleansed_line)
            elif self._language == 'Cangjie':
                raw_string_matched = self._cj_raw_string_regexp.match(cleansed_line)
            elif self._language == 'rust':
                raw_string_matched = self._rust_raw_string_regexp.match(cleansed_line)
            if not raw_string_matched:
                break
            prefix = raw_string_matched.group(1)
            prefix = prefix.replace("'\"'", "'$'").replace(r'\\', '').replace(r'\"', r'\$')
            # Raw string should not be in a comment or string.
            if self.containing_string_or_comment(prefix):
                cleansed_line = cleansed_line.replace(raw_string_matched.group(2), ' ', 1)
                continue
            self._raw_string_delimiter = ')' + raw_string_matched.group('del') + '"'
            if self._language == 'Cangjie' or self._language == 'rust':
                self._raw_string_delimiter = '"' + raw_string_matched.group('del')
            end_raw_string = raw_string_matched.group('end')
            end_delimiter = end_raw_string.find(self._raw_string_delimiter)
            if end_delimiter >= 0:
                # Raw string ended on same line
                raw_string_context = end_raw_string[:end_delimiter].replace('"', '$')
                end_pos = end_delimiter + len(self._raw_string_delimiter)
                cleansed_line = raw_string_matched.group(1) + '"' + raw_string_context
                cleansed_line += ' "' + end_raw_string[end_pos:]
                self._raw_string_delimiter = ''
            else:
                # Start of a multi-line raw string
                cleansed_line = raw_string_matched.group(1) + '"' + end_raw_string.replace('"', '$')
        self._cleansed_lines[linenum] = cleansed_line

    def process_raw_string_end(self, linenum):
        if not self._raw_string_delimiter:
            return
        cleansed_line = self._cleansed_lines[linenum]
        leading_space = re.match(r'^(\s*)\S', cleansed_line)
        end_delimiter = cleansed_line.find(self._raw_string_delimiter)
        if end_delimiter >= 0:
            raw_string_context = cleansed_line[:end_delimiter].replace('"', '$')
            cleansed_line = cleansed_line[end_delimiter + len(self._raw_string_delimiter):]
            cleansed_line = leading_space.group(1) + raw_string_context + ' "' + cleansed_line
            self._raw_string_delimiter = ''
        else:
            # cleansed_line is not null, so leading_space is not None
            cleansed_line = leading_space.group(1) + cleansed_line.replace('"', '$')
        self._cleansed_lines[linenum] = cleansed_line

    def process_csharp_raw_string(self, linenum):
        # @"first string""second string""root\user\"""
        if self._multi_comment_lines or self._quotation_mark:
            return

        cleansed_line = self._cleansed_lines[linenum]
        quotation_mark_mtch = re.search(r'@\$?"', cleansed_line)
        if not quotation_mark_mtch:
            return
        quotation_mark_start = quotation_mark_mtch.start()
        if self.containing_string_or_comment(cleansed_line[:quotation_mark_start]):
            self._cleansed_lines[linenum] = cleansed_line.replace(
                quotation_mark_mtch.group(), ' "', 1)
            self.process_csharp_raw_string(linenum)
            return
        self._cleansed_lines[linenum] = cleansed_line[:quotation_mark_start] + \
            ' "' + cleansed_line[quotation_mark_mtch.end():]
        quotation_mark_start += 2
        for index in range(linenum, len(self._cleansed_lines)):
            cleansed_line = self._cleansed_lines[index]
            quotation_mark_end = cleansed_line.find('"', quotation_mark_start)
            while quotation_mark_end != -1:
                if cleansed_line[quotation_mark_end : quotation_mark_end + 2] != '""':
                    break
                quotation_mark_end = cleansed_line.find('"', quotation_mark_end + 2)

            if quotation_mark_end != -1:
                raw_string_context = cleansed_line[quotation_mark_start : quotation_mark_end]
                raw_string_context = raw_string_context.replace('"', '$')
                self._cleansed_lines[index] = cleansed_line[:quotation_mark_start] + \
                    raw_string_context + ' "' + cleansed_line[quotation_mark_end + 1:]
                break
            else:
                raw_string_context = cleansed_line[quotation_mark_start:].replace('"', '$')
                self._cleansed_lines[index] = cleansed_line[:quotation_mark_start] + \
                    raw_string_context
            quotation_mark_start = 0

        if re.search(r'@\$?"', self._cleansed_lines[linenum]):
            self.process_csharp_raw_string(linenum)
        return

    def process_go_raw_string(self, linenum):
        # `some raw string`
        if self._multi_comment_lines or self._quotation_mark:
            return

        cleansed_line = self._cleansed_lines[linenum]
        quotation_mark_start = cleansed_line.find('`')
        while quotation_mark_start != -1:
            if cleansed_line[quotation_mark_start - 1 : quotation_mark_start] == '\\':
                quotation_mark_start = cleansed_line.find('`', quotation_mark_start + 1)
                continue
            else:
                quotation_mark_end = cleansed_line.find('`', quotation_mark_start + 1)
                if quotation_mark_end == -1:
                    break
                raw_string_context = cleansed_line[quotation_mark_start + 1 : quotation_mark_end]
                raw_string_context = '" ' + raw_string_context.replace('"', '$') + ' "'
                cleansed_line = cleansed_line[:quotation_mark_start] + \
                     raw_string_context + cleansed_line[quotation_mark_end + 1:]
                quotation_mark_start = cleansed_line.find('`', quotation_mark_end + 1)
        self._cleansed_lines[linenum] = cleansed_line

        if quotation_mark_start == -1:
            return
        if self.containing_string_or_comment(cleansed_line[:quotation_mark_start]):
            return
        self._cleansed_lines[linenum] = cleansed_line[:quotation_mark_start] + '" ' + \
            cleansed_line[quotation_mark_start + 1:].replace('"', '$') + ' "'
        for index in range(linenum + 1, len(self._cleansed_lines)):
            cleansed_line = self._cleansed_lines[index]
            quotation_mark_end = cleansed_line.find('`')
            if quotation_mark_end != -1:
                raw_string_context = cleansed_line[:quotation_mark_end]
                raw_string_context = '" ' + raw_string_context.replace('"', '$') + ' "'
                self._cleansed_lines[index] = \
                    raw_string_context + cleansed_line[quotation_mark_end + 1:]
                return
            else:
                self._cleansed_lines[index] = '" ' + cleansed_line.replace('"', '$') + ' "'
        return

    def preprocess_python_text_string(self, linenum):
        # """ or ''' string or comment
        if not self._cleansed_lines[linenum]:
            return
        cleansed_line = self._cleansed_lines[linenum]
        string_mtch = re.search(r'("""|\'\'\')', cleansed_line)
        if not string_mtch:
            return

        text_start_symbol = string_mtch.group()
        quotation_mark_start = string_mtch.start()
        quotation_mark_saved = self._quotation_mark
        quotation_mark_prefix = quotation_mark_saved + cleansed_line[:quotation_mark_start]
        if self.containing_string_or_comment(quotation_mark_prefix):
            processed_text = ''
            if find_incomplete_string(quotation_mark_prefix)[0] == text_start_symbol[0]:
                processed_text = cleansed_line[:quotation_mark_start + 1]
                self._cleansed_lines[linenum] = cleansed_line[quotation_mark_start + 1:]
                self._quotation_mark = ''
            else:
                self._cleansed_lines[linenum] = cleansed_line.replace(text_start_symbol, '$$$', 1)
            self.preprocess_python_text_string(linenum)
            self._quotation_mark = quotation_mark_saved
            self._cleansed_lines[linenum] = processed_text + self._cleansed_lines[linenum]
            return

        self._cleansed_lines[linenum] = cleansed_line.replace(
            text_start_symbol, text_start_symbol[0], 1)
        not_comment = cleansed_line[:quotation_mark_start].strip() != ''
        quotation_mark_start += 1
        for index in range(linenum, len(self._cleansed_lines)):
            cleansed_line = self._cleansed_lines[index]
            quotation_mark_end = cleansed_line.find(text_start_symbol, quotation_mark_start)
            if quotation_mark_end != -1:
                if not_comment: # multiple lines text, not comment.
                    raw_string_context = cleansed_line[quotation_mark_start : quotation_mark_end]
                    raw_string_context = raw_string_context.replace(
                        '"', '$').replace("'", '$').replace('`', '$')
                    processed_text = cleansed_line[:quotation_mark_start] + \
                        raw_string_context + '$$' + text_start_symbol[0]
                else:
                    processed_text = ''
                    if self._cleansed_lines[index]:
                        processed_text = ' ' * self.get_indent_level(self._cleansed_lines[index])

                # ugly for multiple texts in one line
                self._cleansed_lines[index] = cleansed_line[quotation_mark_end + 3:]
                if not_comment:
                    # Do not clean
                    self._cleansed_lines[index] = '@' + self._cleansed_lines[index]
                self._quotation_mark = ''
                self.preprocess_python_text_string(index)
                self._quotation_mark = quotation_mark_saved
                if not_comment:
                    self._cleansed_lines[index] = self._cleansed_lines[index][1:]
                self._cleansed_lines[index] = processed_text + self._cleansed_lines[index]
                break
            else:
                self._cleansed_lines[index] = ''
                if not_comment: # multiple lines text, not comment.
                    raw_string_context = cleansed_line[quotation_mark_start:]
                    raw_string_context = raw_string_context.replace(
                        '"', '$').replace("'", '$').replace('`', '$')
                    self._cleansed_lines[index] = \
                        cleansed_line[:quotation_mark_start] + raw_string_context
            quotation_mark_start = 0

    def process_multiple_line_string(self, linenum):
        # Multiple line string can not start at the beginning of the line,
        # otherwise, it mayby is a multiple line comment.
        # """raw string
        #   ......
        # """
        if self._multi_comment_lines or not self._cleansed_lines[linenum]:
            return

        cleansed_line = self._cleansed_lines[linenum]
        quotation_mark_start = cleansed_line.find('"""')
        if quotation_mark_start == -1:
            return
        quotation_mark_saved = self._quotation_mark
        quotation_mark_prefix = quotation_mark_saved + cleansed_line[:quotation_mark_start]
        if self.containing_string_or_comment(quotation_mark_prefix):
            processed_text = ''
            if find_incomplete_string(quotation_mark_prefix)[0] == '"':
                processed_text = cleansed_line[:quotation_mark_start + 1]
                self._cleansed_lines[linenum] = cleansed_line[quotation_mark_start + 1:]
                self._quotation_mark = ''
            else:
                self._cleansed_lines[linenum] = cleansed_line.replace('"""', '$$$', 1)
            self.process_multiple_line_string(linenum)
            self._quotation_mark = quotation_mark_saved
            self._cleansed_lines[linenum] = processed_text + self._cleansed_lines[linenum]
            return

        string_end_symbol= ''
        for ch in cleansed_line[quotation_mark_start:]:
            if ch != '"':
                break
            quotation_mark_start += 1
            string_end_symbol += '"'

        for index in range(linenum, len(self._cleansed_lines)):
            cleansed_line = self._cleansed_lines[index]
            quotation_mark_end = cleansed_line.find(string_end_symbol, quotation_mark_start)
            if quotation_mark_end != -1:
                raw_string_context = cleansed_line[quotation_mark_start : quotation_mark_end]
                raw_string_context = raw_string_context.replace(
                    '"', '$').replace("'", '$').replace('`', '$')
                processed_text = \
                    cleansed_line[:quotation_mark_start].replace(string_end_symbol, '"', 1) + \
                    raw_string_context + '$$' + string_end_symbol[0]
                self._cleansed_lines[index] = \
                    cleansed_line[quotation_mark_end + len(string_end_symbol):]
                # ugly for multiple texts in one line
                self._quotation_mark = ''
                self.process_multiple_line_string(index)
                self._quotation_mark = quotation_mark_saved
                self._cleansed_lines[index] = processed_text + self._cleansed_lines[index]
                break
            else:
                raw_string_context = cleansed_line[quotation_mark_start:].replace(
                    '"', '$').replace("'", '$').replace('`', '$')
                self._cleansed_lines[index] = \
                    cleansed_line[:quotation_mark_start].replace(string_end_symbol, '"', 1) + \
                    raw_string_context
            quotation_mark_start = 0

    def cleanse_raw_string(self, linenum):
        self.process_raw_string_end(linenum)
        self.process_raw_string_start(linenum)
        if self._language == 'c#':
            self.process_csharp_raw_string(linenum)
        elif self._language == 'go':
            self.process_go_raw_string(linenum)
        if self._language == 'python':
            self.preprocess_python_text_string(linenum)
        else:
            self.process_multiple_line_string(linenum)
        return

    def cleanse_multiple_line_comment(self, linenum):
        ## For code line: foo("/*"); /* comment */,
        ## only cleanse /* comment */, not /*"); /* comment */
        cleansed_line = self._multi_comment_lines + self._cleansed_lines[linenum]
        start_symbol_len = len(self._start_comment_symbol)
        end_symbol_len = len(self._end_comment_symbol)
        single_symbol_len = len(self._single_comment_symbol)
        multi_comment_start = cleansed_line.find(self._start_comment_symbol)
        while multi_comment_start != -1:
            # //* xxx */ or "/* xxx */is not whole block comment
            # // some character /*  or  # some character """ is single line comment
            # also, ---[[ is single comment not whole block comment.
            comment_prefix_line = cleansed_line[:multi_comment_start]
            if self.containing_string_or_comment(comment_prefix_line):
                multi_comment_start = cleansed_line.find(
                    self._start_comment_symbol, multi_comment_start + 1)
                continue
            # The multiple line comment should not be cleansed after single line comment
            # "single_symbol_len > 0 and" added by cmetricsPlus 2021-09-13, fixed bug when single_comment_symbol=''
            if single_symbol_len > 0 and (cleansed_line[multi_comment_start + 1 - single_symbol_len : multi_comment_start + 1]
                    == self._single_comment_symbol):
                break
            multi_comment_end = cleansed_line.find(
                self._end_comment_symbol, multi_comment_start + start_symbol_len)
            if multi_comment_end != -1:
                cleansed_line = comment_prefix_line \
                              + cleansed_line[multi_comment_end + end_symbol_len:]
                if cleansed_line[:single_symbol_len].lstrip() == self._single_comment_symbol:
                    cleansed_line = ''
                self._multi_comment_lines = ''
                multi_comment_start = cleansed_line.find(self._start_comment_symbol)
            else:
                self._multi_comment_lines = self._start_comment_symbol
                cleansed_line = comment_prefix_line
                break

        self._cleansed_lines[linenum] = cleansed_line

    def cleanse_single_line_comment(self, linenum):
        # cmetricsPlus Added by 2021-06-07; for xml not single comment
        if not self._single_comment_symbol:
            return
        cleansed_line = self._cleansed_lines[linenum]
        # Finally, cleanse '//' for preventing a mistake.
        # like:
        # /* something
        #    http://xxx.xxxx */
        single_comment_pos = cleansed_line.find(self._single_comment_symbol)
        # Ignore Comment in string.
        # like "<url>http://www.abc.com</url>"
        while single_comment_pos != -1:
            if (not find_incomplete_string(cleansed_line[:single_comment_pos])[0] and
                    # --[[ is multiple comment
                    cleansed_line[single_comment_pos : single_comment_pos \
                    + len(self._start_comment_symbol)] != self._start_comment_symbol):
                cleansed_line = cleansed_line[:single_comment_pos]
                self._multi_comment_lines = ''
                break
            single_comment_pos = cleansed_line.find(
                self._single_comment_symbol, single_comment_pos + 1)

        self._cleansed_lines[linenum] = cleansed_line

    def update_multi_comment_lines(self):
        if self._start_comment_symbol not in self._multi_comment_lines:
            self._multi_comment_lines = ''

    def cleanse_comments(self, linenum):
        self.cleanse_multiple_line_comment(linenum)
        self.cleanse_single_line_comment(linenum)
        self.update_multi_comment_lines()

    def update_quotation_mark(self, linenum):
        quotation_marks_lines = self._quotation_mark + self._cleansed_lines[linenum]
        self._quotation_mark = find_incomplete_string(quotation_marks_lines)[0]

    def cleanse_line_with_quotation(self, linenum):
        if not self._quotation_mark:
            self.cleanse_comments(linenum)
        else:
            self._cleansed_lines[linenum] = self._quotation_mark + self._cleansed_lines[linenum]
            self.cleanse_comments(linenum)
            self._cleansed_lines[linenum] = self._cleansed_lines[linenum][1:]

        self._cleansed_lines[linenum] = self._cleansed_lines[linenum].rstrip()

    def cleanse_raw_regular_exp(self, linenum):
        cleansing_line = self._cleansed_lines[linenum]
        if self._quotation_mark:
            cleansing_line = self._quotation_mark + cleansing_line

        if cleansing_line.find('/') == -1:
            return

        cleansed_line = ''
        reg_exp_pattern = r'(?<!\\|<|\w|\*)/[^/*].*?(?<!\\)/(?!\*)'
        cleansing_line = cleansing_line.replace(r'\\', '$$')
        reg_exp_match = re.search(reg_exp_pattern, cleansing_line)
        while reg_exp_match:
            reg_exp_string = cleansing_line[reg_exp_match.start() : reg_exp_match.end()]
            # last '/' in [] is not the end of regular expression.
            if re.search(r'(?<!\\)\[([^\]]|\\\])*/$', reg_exp_string):
                cleansing_line = cleansing_line[:reg_exp_match.end() - 1] + r'\/' + \
                    cleansing_line[reg_exp_match.end():]
                reg_exp_match = re.search(reg_exp_pattern, cleansing_line)
                continue
            cleansed_line += cleansing_line[:reg_exp_match.start()]
            reg_exp_prefix = re.sub(r'/\*.*?\*/', '', cleansed_line)
            if (find_incomplete_string(reg_exp_prefix)[0] or
                reg_exp_prefix.find('/*') != -1 or reg_exp_prefix[-1:] == '/' or # in comment
                cleansing_line[reg_exp_match.end() - 2 : reg_exp_match.end() + 1] == ' //' or
                cleansing_line[reg_exp_match.start() - 1 : reg_exp_match.start() + 2] == ' / ' or
                re.search(r'<.*?/\s*>$', cleansing_line[:reg_exp_match.start() + 2]) or
                re.search(r'^</\s*\w*?>', cleansing_line[reg_exp_match.end() - 2:]) or
                re.search(r'<.*?/\s*>$', cleansing_line[:reg_exp_match.end() + 1])):
                cleansed_line += cleansing_line[reg_exp_match.start() : reg_exp_match.end() - 2]
                cleansing_line = cleansing_line[reg_exp_match.end() - 2:]
            else:
                reg_exp_str = cleansing_line[reg_exp_match.start() : reg_exp_match.end()]
                reg_exp_str = '"' + reg_exp_str.replace('"', '$') + '"'
                cleansed_line += reg_exp_str
                cleansing_line = cleansing_line[reg_exp_match.end():]
            reg_exp_match = re.search(reg_exp_pattern, cleansing_line)
        cleansed_line += cleansing_line

        if self._quotation_mark:
            cleansed_line = cleansed_line[1:]
        self._cleansed_lines[linenum] = cleansed_line.rstrip()

    def cleanse_rust_lifetime_label(self, linenum):
        self._cleansed_lines[linenum] = self._cleansed_lines[linenum].replace("'", '')
        return

    def cleanse_cpp14_digit_separators(self, linenum):
        if self._multi_comment_lines or self._quotation_mark:
            return
        cleansing_line = self._cleansed_lines[linenum]
        if "'" not in cleansing_line:
            return
        reg_exp_pattern = r"0[bB][01]+('[01]+)*" \
                        + r"|0[oO]?[0-7]+('[0-7]+)*" \
                        + r"|0[xX][0-9a-fA-F]+('[0-9a-fA-F]+)*" \
                        + r"|\d+('\d+)*"
        cleansed_line = ''
        reg_exp_match = re.search(reg_exp_pattern, cleansing_line)
        while reg_exp_match:
            replaced_string = reg_exp_match.group(0).replace("'", "")
            cleansed_line += cleansing_line[:reg_exp_match.start()] + replaced_string
            cleansing_line = cleansing_line[reg_exp_match.end():]
            if "'" not in cleansing_line:
                break
            reg_exp_match = re.search(reg_exp_pattern, cleansing_line)
        self._cleansed_lines[linenum] = cleansed_line + cleansing_line

    def cleanse_line(self, linenum):
        # Cleanse comment, Regardless of whether it is in the quotation marks with multiple lines,
        # because of the complex logical to process them.
        # like:
        # " something ......
        #   /* something ......
        #   */ "
        self.replace_fake_quotation_marks(linenum)
        self.cleanse_raw_string(linenum)
        # cmetricsPlus modified by 2021-11-27; for cmetricsPlus Case-insensitive
        if self._language.lower() in ['javascript', 'typescript', 'arkts']:
            self.cleanse_raw_regular_exp(linenum)
        elif self._language == 'rust':
            self.cleanse_rust_lifetime_label(linenum)
        elif self._language == 'clike':
            self.cleanse_cpp14_digit_separators(linenum)
        self.replace_escaped_quotation_marks(linenum)
        self.cleanse_line_with_quotation(linenum)
        self.update_quotation_mark(linenum)

    def cleanse_lines(self):
        if not self._cleansed_lines:
            return 'empty file'
        for linenum, line in enumerate(self._cleansed_lines):
            self._cleansed_lines[linenum] = line.rstrip()
            if '\x00' in self._cleansed_lines[linenum]:
                return 'binary file'
            if self._cleansed_lines[linenum] and len(self._cleansed_lines[linenum]) <= 512:
                self.cleanse_line(linenum)
        return 'ok'

def find_incomplete_string(line):
    """in complete string, contain ', `, \""""
    string_start = ''
    start_pos = 0
    for index, char in enumerate(line):
        if char not in '"\'`':
            continue
        if index > 0 and line[index - 1] == '\\':
            continue
        if string_start == char:
            string_start = ''
        elif not string_start:
            string_start = char
            start_pos = index
    return string_start, start_pos

def cleanse_string_line(line, string_start):
    if not line or len(line) > 512:
        return '', string_start
    # Process complex '"' with acceptable deviations, like:
    # func_call("fisrt line,
    # second line", "third line")
    replace_string = '00' # placeholder symbol for string
    line = _STRING_REGEXP.sub(replace_string, string_start + line.strip())
    string_start, start_pos = find_incomplete_string(line)
    if not string_start:
        return line, ''
    link_next = ''
    if line and line[-1] == '\\':
        link_next = '\\'
    return line[:start_pos + 1] + replace_string + link_next, string_start
