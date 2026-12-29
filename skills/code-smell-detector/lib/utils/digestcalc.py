import hashlib
import re


def get_file_slice_digest(cleansed_lines, duplication_threshold, exclude_line=""):
    slice_record = []
    slice_lines = []
    slice_linenum = []
    join_num = 0

    # added by cmetricsPlus
    if exclude_line:
        exclude_line_regexp = re.compile(exclude_line)

    for file_linenum in range(0, len(cleansed_lines)):
        file_line = remove_redundant_spaces(cleansed_lines[file_linenum])
        if not file_line:
            continue

        # added by cmetricsPlus
        if exclude_line:
            condition_match = exclude_line_regexp.search(file_line)
            if condition_match:
                continue

        join_num += 1
        slice_lines.append(file_line)
        slice_linenum.append(file_linenum + 1)
        if join_num < duplication_threshold:
            continue
        start_linenum = slice_linenum[0]
        end_linenum = slice_linenum[-1]
        digest_value = get_data_digest(slice_lines)
        slice_record.append((start_linenum, end_linenum, digest_value))
        del slice_lines[0]
        del slice_linenum[0]
        join_num -= 1
    return slice_record

def remove_redundant_spaces(line):
    return ' '.join(line.split())

def get_data_digest(lines):
    md5_digest = hashlib.md5()
    md5_digest.update(''.join(lines).encode('utf-8'))
    return md5_digest.digest()
