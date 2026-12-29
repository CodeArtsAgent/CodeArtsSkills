from utils import codecleanser

no_clike_comment_lang = ['shell']
no_xml_comment_lang = ['shell']


def cleanse_lines(language, lines):
    if language not in no_clike_comment_lang:
        clike_cleanser = codecleanser.CodeLinesCleanser(language, lines, '//', '/*', '*/')
        clike_cleanser.cleanse_lines()
    if language not in no_xml_comment_lang:
        xml_cleanser = codecleanser.CodeLinesCleanser(language, lines, '<!--', '<!--', '-->')
        xml_cleanser.cleanse_lines()

    shell_cleanser = codecleanser.CodeLinesCleanser(language, lines, '#', ':<<!', '!')
    return shell_cleanser.cleanse_lines()
