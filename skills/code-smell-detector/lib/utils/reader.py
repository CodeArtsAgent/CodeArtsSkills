# -*- coding : utf-8-*-
import os
import re
import codecs
import hashlib
import pathlib

"""
The program has verified the validity of the file in advance.
I/O exceptions are not processed here.
If an exception occurs, the system directly reports the exception to the user for troubleshooting.
"""

def check_file_path(file_paths):
    for file_path in file_paths:
        if not os.path.exists(file_path):
            print('[-] File-path "{}" is not a valid directory or file'.format(file_path))
            return False
    return True

def read_file_lines(file_path):
    if not os.path.isfile(file_path):
        return []
    # Determine in advance whether a file is binary based on performance considerations
    if is_binary_file(file_path):
        return ['This file is a binary file.\x00']

    file_data = codecs.open(file_path, 'r', 'utf-8-sig', 'replace').read()
    lines = file_data.splitlines()
    # Add a blank line for last '\r' or '\n'
    if file_data and file_data[-1] in '\r\n':
        lines.append('')
    return lines

def is_binary_file(file_path):
    with open(file_path, 'rb') as file:
        byte_num = 0
        while byte_num < 8000:
            byte_num += 1
            byte_value = file.read(1)
            if not byte_value:
                break
            if ord(byte_value) == 0:
                return True
    return False

def read_file_byte(file_path):
    with open(file_path, 'rb') as file:
        while True:
            byte = file.read(1)
            if not byte:
                break
            elif ord(byte) <= 127:
                yield byte.decode('utf-8')

def read_file_data(file_path):
    if not os.path.isfile(file_path):
        print('[-] File "{}" is not a valid filename'.format(file_path))
    data = list(read_file_byte(file_path))
    return ''.join(data)

def get_file_digest(file_path):
    md5_digest = hashlib.md5()
    with open(file_path, 'rb') as file:
        while True:
            data = file.read(65536)
            if not data:
                break
            md5_digest.update(data)
    return md5_digest.digest()

def need_to_be_checked(file_path, exclude_pattern, exclusions_pattern, followlinks):
    if exclude_pattern and exclude_pattern.search(file_path):
        return False
    if exclusions_pattern and exclusions_pattern.search(file_path):
        return False
    if not followlinks and pathlib.Path(file_path).is_symlink():
        return False
    return True


def get_file_paths_files(args, config_data):
    exclude_pattern = None
    exclusions_pattern = None
    # Exclusion-path form for internal use
    if args.exclude != '.':
        exclude_pattern = re.compile(r'' + args.exclude)
    # Exclusion-path form for external use
    if args.exclusions != '.':
        exclusions_pattern = re.compile(r'' + trans(args.exclusions))

    followlinks = args.followlinks
    wait_process_list = []
    for file_path in args.file_paths:
        if not followlinks and pathlib.Path(file_path).is_symlink():
            continue
        wait_process_list.append(file_path)
    unique_file_list = []
    while len(wait_process_list) > 0:
        file_path = wait_process_list.pop(0)
        if pathlib.Path(file_path).is_symlink():
            real_path = os.path.abspath(os.readlink(file_path))
            if real_path in unique_file_list:
                continue
            unique_file_list.append(real_path)

        if os.path.isfile(file_path):
            if not need_to_be_checked(file_path, exclude_pattern, exclusions_pattern, followlinks):
                continue
            yield file_path
            continue
        if os.path.isdir(file_path):
            new_list = os.listdir(file_path)
            for item in new_list:
                new_file_path = os.path.join(file_path, item)
                if not need_to_be_checked(new_file_path, exclude_pattern, exclusions_pattern, followlinks):
                    continue
                wait_process_list.append(new_file_path)


# added by cmetricsPlus
def get_user_files(args, config_data):
    if args.file_list:
        yield from get_file_list_files(args, config_data)
    elif args.file_paths:
        yield from get_file_paths_files(args, config_data)
    else:
        yield ""

# added by cmetricsPlus
def get_file_list_files(args, config_data):
    exclude_pattern = None
    exclusions_pattern = None
    # Exclusion-path form for internal use
    if args.exclude != '.':
        exclude_pattern = re.compile(r'' + args.exclude)
    # Exclusion-path form for external use
    if args.exclusions != '.':
        exclusions_pattern = re.compile(r'' + trans(args.exclusions))

    followlinks = args.followlinks
    file_lines = read_file_lines(args.file_list)
    for file in file_lines:
        tmp_file = file.strip()
        if not tmp_file:
            continue
        if not os.path.exists(tmp_file):
            print('[*] file {} not exist, skipping it.'.format(tmp_file))
            continue

        if need_to_be_checked(tmp_file, exclude_pattern, exclusions_pattern, followlinks):
            yield tmp_file

def trans(pattern_str):
    """Translate a path-matching PATTERN to a regular expression.
    The patterns are defined using the following wildcards:
      1) * Match zero or more characters(not including the directory delimiter /).
      2) ** Match zero or more directory segments within the path.
      3) ? Match a single character(not including the directory delimiter /).
    """
    result = []
    i, n = 0, len(pattern_str)
    multi_pattern = []
    while i < n:
        c = pattern_str[i]
        i = i + 1
        if c == '*':
            # If there are 2 or more consecutive *, they are all treated as two *
            multiple_stars = False
            while i < n and pattern_str[i] == '*':
                i = i + 1
                multiple_stars = True

            if multiple_stars:
                # Two consecutive *, not affected by the directory delimiter, so they match any character
                result.append(r".*")
            else:
                result.append(r'[^/\\]*')
        elif c == '?':
            result.append(r'[^/\\]')
        elif c == ',':
            # Support excluding multiple paths at the same time
            multi_pattern.append("".join(result))
            result = []
        else:
            # Other characters: special characters are escaped, e.g. "." is escaped to "\."
            result.append(re.escape(c))
    # Analysis finished, convert the array into a string
    if result:
        multi_pattern.append("".join(result))

    if len(multi_pattern) > 1:
        return_str = "(" + "|".join(multi_pattern) + ")"
    else:
        return_str = multi_pattern[0]
    return fr'(?s:{return_str})\Z'
