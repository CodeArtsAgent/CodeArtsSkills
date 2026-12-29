from utils import codecleanser

# for go
def cleanse_lines(language, lines):
    code_lines_cleanser = codecleanser.CodeLinesCleanser(language, lines, '//', '/*', '*/')
    return code_lines_cleanser.cleanse_lines()
