from utils import codecleanser

# for python
def cleanse_lines(language, lines):
    single_quote_cleanser = codecleanser.CodeLinesCleanser(language, lines, '#', "'''", "'''")
    single_quote_cleanser.cleanse_lines()

    double_quote_cleanser = codecleanser.CodeLinesCleanser(language, lines, '#', '"""', '"""')
    return double_quote_cleanser.cleanse_lines()
