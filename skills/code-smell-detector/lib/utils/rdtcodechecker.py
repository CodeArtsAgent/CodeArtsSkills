import re
from utils import codecleanser


class RedundantCodeChecker(object):
    def __init__(self, file_lines, non_code_regexp, normal_code_regexp, single_comment_symbol):
        self.file_lines = file_lines
        self.file_linenum = len(file_lines)
        self.non_code_regexp = non_code_regexp
        self.normal_code_regexp = normal_code_regexp
        self.single_comment_symbol = single_comment_symbol
        self.str_regexp = re.compile(r'(\'(\\\'|.)*?\'|"(\\"|.)*?"|`(\\`|.)*?`)', re.MULTILINE | re.DOTALL)
        self.line = ''

    def replace_string(self, replacing_str):
        return self.str_regexp.sub('"astring"', replacing_str)

    def cleanse_lines(self, comment_line, multiple_comment_symbol):
        comment_lines = comment_line.split('\n')
        for linenum, line in enumerate(comment_lines):
            single_comment_pos = line.find(self.single_comment_symbol)
            if single_comment_pos != -1:
                line = line[:single_comment_pos].strip()
            multiple_comment_pos = line.find(multiple_comment_symbol)
            if multiple_comment_pos != -1:
                line = line[:multiple_comment_pos]
            comment_lines[linenum] = line
        return self.replace_string('\n'.join(comment_lines))

    @staticmethod
    def containing_chinese(checking_str):
        for value in checking_str:
            if u'\u4e00' <= value <= u'\u9fff':
                return True
        return False

    def get_single_checking_lines(self, linenum, single_comment_symbol, multiple_comment_symbol):
        total_line = len(self.file_lines)
        max_linenum = linenum + 9 if linenum + 9 < total_line else total_line
        single_symbol_len = len(single_comment_symbol)
        multiple_symbol_len = len(multiple_comment_symbol)
        comment_line = self.line
        for comment_linenum in range(linenum + 1, max_linenum):
            next_comment = self.file_lines[comment_linenum].strip()
            if not next_comment:
                continue
            if (next_comment[:single_symbol_len] != single_comment_symbol or
                    next_comment[:multiple_symbol_len] == multiple_comment_symbol):
                break
            comment_line += '\n' + next_comment[single_symbol_len:]
        return comment_line

    def get_single_redundant_code(self, linenum, multiple_comment_symbol):
        if len(self.file_lines[linenum]) > 512:
            return -1

        self.line = self.replace_string(self.file_lines[linenum].strip())
        self.line = self.line[len(self.single_comment_symbol):]
        if not self.line or self.containing_chinese(self.line):
            return -1
        comment_line = self.get_single_checking_lines(
            linenum, self.single_comment_symbol, multiple_comment_symbol)
        comment_line = self.cleanse_lines(comment_line, multiple_comment_symbol)
        current_line = comment_line.split('\n', 1)[0]
        if not current_line or self.non_code_regexp.search(current_line):
            return -1
        comment_code = self.normal_code_regexp.search(comment_line)
        if not comment_code:
            return -1
        code_pos = comment_code.start()
        # If the code is in a string, it is not a redundant code
        if codecleanser.find_incomplete_string(comment_line[:code_pos])[0]:
            return -1
        if comment_line[:code_pos] not in self.line:
            return -1
        return linenum + 1

    def get_multiple_checking_lines(self, linenum, start_comment_symbol, end_comment_symbol):
        comment_line = self.line[len(start_comment_symbol):]
        if linenum + 1 == self.file_linenum:
            return comment_line[:comment_line.find(end_comment_symbol)]
        for next_linenum in range(linenum + 1, self.file_linenum):
            comment_line += '\n' + self.file_lines[next_linenum]
            comment_end_pos = comment_line.find(end_comment_symbol)
            if comment_end_pos != -1:
                comment_line = comment_line[:comment_end_pos]
                break
            elif len(comment_line) > 1200:
                break
        return comment_line

    def get_multiple_redundant_code(self, linenum, start_comment_symbol, end_comment_symbol):
        if len(self.file_lines[linenum]) > 512:
            return -1

        self.line = self.file_lines[linenum].strip()
        comment_line = self.get_multiple_checking_lines(
            linenum, start_comment_symbol, end_comment_symbol)
        comment_line = self.cleanse_lines(comment_line, start_comment_symbol)
        if self.non_code_regexp.search(comment_line) or self.containing_chinese(comment_line):
            return -1
        comment_code = self.normal_code_regexp.search(comment_line)
        if not comment_code:
            return -1
        code_pos = comment_code.start()
        # If the code is in a string, it is not a redundant code
        if codecleanser.find_incomplete_string(comment_line[:code_pos])[0]:
            return -1
        code_linenum = linenum + 1 + comment_line[:code_pos].count('\n')
        for ch in comment_code.group(0):
            if ch != '\n':
                break
            code_linenum += 1
        return code_linenum
