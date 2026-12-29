# Public edition: local identifiers, paths or packaging details adapted for distribution.
from utils import codecleanser


def cleanse_lines(language, cleansing_lines):
    # .xml: <!-- xx -->
    # .sh .properties: # xxx
    all_lines = ''.join(cleansing_lines)
    if is_xml_file(all_lines):
        # xml
        code_lines_cleanser = codecleanser.CodeLinesCleanser(language, cleansing_lines, '', "<!--", "-->")
    elif is_html_file(all_lines):
        # html
        code_lines_cleanser = codecleanser.CodeLinesCleanser(language, cleansing_lines, '//', "<!--", "-->")
    elif is_shell_sql_file(all_lines):
        # sql, shell
        code_lines_cleanser = codecleanser.CodeLinesCleanser(language, cleansing_lines, '#', "'", "'")
    else:
        # scala,css,vue
        code_lines_cleanser = codecleanser.CodeLinesCleanser(language, cleansing_lines, '//', '/*', '*/')
    return code_lines_cleanser.cleanse_lines()


def is_xml_file(all_lines):
    if "<?xml" in all_lines:
        return True
    return False


def is_html_file(all_lines):
    if "<!DOCTYPE html>" in all_lines:
        return True
    return False


def is_shell_sql_file(all_lines):
    if "#!/bin/sh" in all_lines or "#!/bin/bash" in all_lines:
        return True

    if "ALTER TABLE " in all_lines or "alter table " in all_lines:
        return True
    if "CREATE TABLE " in all_lines or "create table " in all_lines:
        return True
    if "DROP TABLE " in all_lines or "drop table " in all_lines:
        return True
    if "CREATE PROCEDURE " in all_lines or "create procedure " in all_lines:
        return True
    if "DROP PROCEDURE " in all_lines or "drop procedure " in all_lines:
        return True

    if "INSERT INTO " in all_lines or "DELETE FROM " in all_lines or "UPDATE " in all_lines:
        return True
    if "insert into " in all_lines or "delete from " in all_lines or "update " in all_lines:
        return True

    return False
