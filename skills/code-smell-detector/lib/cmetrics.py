#!/usr/bin/env python3
# Public edition: local identifiers, paths or packaging details adapted for distribution.
#
# Copyright (c) 2018 R&D System Engineering Dept,NW of Huawei Tech.Co.,Ltd
# All rights reserved.
# Author: xiaohuashan
# CMetrics comes from Mtool1.0.1, which Chris Powell developed.
# Mtool1.0.1 provides a good framework and foundation for cmetrics.
# CMetrics provides more functionality and better performance,
# CMetrics can also indicate the line number of the issues.
# I should like to extend my grateful thanks to Chris for his contribution.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met:
#
#    * Redistributions of source code must retain the above copyright
# notice, this list of conditions and the following disclaimer.
#    * Redistributions in binary form must reproduce the above
# copyright notice, this list of conditions and the following disclaimer
# in the documentation and/or other materials provided with the
# distribution.
#    * Neither the name of Huawei Inc. nor the names of its
# contributors may be used to endorse or promote products derived from
# this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
# OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
# LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
# THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
#

import re
import os
import sys
import json
import signal
import argparse
import datetime
import socket
import getpass
import codecs
import multiprocessing

from configs import config
from utils import metricprocess, signalhandler, formatter, reader
import stat

_CMETRICS_VERSION = 'plus2025.06'
_CMETRICS_BUILD_ID = "Build 003"

def main():
    begin_time = datetime.datetime.now()
    # added by cmetricsPlus
    if getattr(sys, 'frozen', False):
        multiprocessing.freeze_support()

    configfile_args = None
    if "--configfile" in sys.argv[1:] or "--config-file" in sys.argv[1:]:
        configfile_args = parse_configfile_command_args()

    if configfile_args:
        config_data = load_config_data(configfile_args.configfile)
    else:
        config_data = load_config_data("")
    if config_data is None:
        return False

    args = parse_command_args(config_data)
    if not verify_command_parameter(args):
        return False

    config_data = update_config_data(args, config_data)
    if config_data is None:
        return False

    cmetrics_dir = os.path.dirname(__file__)
    m_procs = metricprocess.load_metrics_process(args, cmetrics_dir)
    if not m_procs:
        print('[-] Cannot load metrics processors')
        return False

    proc_q = multiprocessing.JoinableQueue()
    metrics_q = multiprocessing.JoinableQueue()
    workers = []
    signal.signal(signal.SIGINT, signalhandler.SignalHandler(workers))
    create_process_worker(args, config_data, workers, proc_q, metrics_q, m_procs)
    construct_process_queue(args, config_data, workers, proc_q)

    metrics_data = {}
    process_metrics_data(args, workers, metrics_q, metrics_data)
    output_metrics_data(args, config_data, metrics_data)
    print_running_time(begin_time)
    return True

def load_config_data(config_path=""):
    config_data = config.load_config_data_plus(config_path)
    if not config_data:
        return None

    if not config.verify_config_data(config_data):
        print('[-] Incorrect configuration file: ~/.config/cmetrics/huawei.json')
        return None
    return config_data

def update_config_data(args, config_data):
    if args.config_file:
        config_data = json.loads(reader.read_file_data(args.config_file))
        if not config.verify_config_data(config_data):
            print('[-] Incorrect configuration file: {}'.format(args.config_file))
            return None
    config_data['command_line'] = ' '.join(sys.argv)
    config_data['metrics_threshold'].update({'duplication_code': args.threshold})
    config_data['language'] = args.language
    config_data.update({'cmetrics_version': _CMETRICS_VERSION})
    config_data['no_import'] = args.no_import
    return config_data

def create_process_worker(args, config_data, workers, proc_q, metrics_q, m_procs):
    for _ in range(args.process_num):
        worker = metricprocess.MetricProcess(
            args, config_data, proc_q, metrics_q, m_procs)
        workers.append(worker)
        worker.daemon = True
        worker.start()

def print_running_time(begin_time):
    end_time = datetime.datetime.now()
    running_time = end_time - begin_time
    print('[*] {} {}, running Time: {}s'.format(_CMETRICS_VERSION, _CMETRICS_BUILD_ID, running_time.total_seconds()))

def parse_configfile_command_args():
    # for cmetricsPlus, Compatible with both --configfile and --config-file
    parser = argparse.ArgumentParser(description='Cmetrics is a code metrics verifier')
    parser.add_argument('--configfile', default='', help='load user customizing config file')
    parser.add_argument('--config-file', default='', help='load user customizing config file')
    args, _ = parser.parse_known_args(sys.argv[1:])
    if args.configfile and not args.config_file:
        args.config_file = args.configfile
    if not args.configfile and args.config_file:
        args.configfile = args.config_file
    return args

def parse_command_args(config_data):
    sys_cpu_count = multiprocessing.cpu_count() - 1
    if sys_cpu_count <= 0:
        sys_cpu_count = 1
    language = list(config_data['file_extensions'].keys())
    metrics_threshold = config_data['metrics_threshold']
    duplication_code = 10
    if 'duplication_code' in metrics_threshold:
        duplication_code = metrics_threshold['duplication_code']

    parser = argparse.ArgumentParser(description='Cmetrics is a code metrics verifier')
    parser.add_argument('--process-num', '-p', type=int, default=sys_cpu_count,
                        help='number of processes to spawn')
    parser.add_argument('--format', '-ft', default='txt', choices=['txt', 'json', 'xml'],
                        help='output format of metrics data')
    # Exclude-path argument for the internal version, supports regex
    parser.add_argument('--exclude', '-e', default='.',
                        help='a regular expression for excluding some dirs or files')
    # Exclude-path argument for the external version, does not support regex, supports wildcard pattern
    parser.add_argument('--exclusions', '-exclusions', default='.',
                        help='a path-matching wildcard pattern for excluding some dirs or files')
    parser.add_argument('--output-file', '-o', default='stdout', help='output file path')
    parser.add_argument('--version', action='version', version=_CMETRICS_VERSION)
    parser.add_argument('--followlinks', '-fl', action='store_true', default=False,
                        help='follow link files or paths')
    parser.add_argument('--verbose', '-v', action='store_true', help='enable verbosity')
    parser.add_argument('--detail', '-d', nargs='+',
                        choices=['all', 'code-duplication', 'file-duplication',
                                 'unsafe-function', 'redundant-code', 'method-metric',
                                 'file-size', 'huge-folder', 'warning-suppression'],
                        help='output detail metrics information')
    parser.add_argument('--threshold', '-t', type=int, default=duplication_code,
                        choices=range(6, 31),
                        help=f'the threshold of duplication code lines, default is {duplication_code}')
    parser.add_argument('--config-file', '-c', type=str,
                        help='configuration file for code metrics')
    parser.add_argument('--language', '-l', default=language, nargs='+',
                        choices=language,
                        help='the language of the file checked')
    parser.add_argument('--file-paths', '-fp', required=True, nargs='+',
                        help='files or directorys need to be checked')
    # added by cmetricsPlus
    parser.add_argument('--file-list', '-fs', type=str, help='The file for save all scan file list path.')

    parser.add_argument('--configfile', default='', help='load user customizing config file')

    parser.add_argument('--disable_simplify_codedup_detail', '-dscd', dest='simplify_codedup_detail',
                        action='store_false', help='disable simplify code duplicate detail')

    # added by cmetricsPlus
    parser.add_argument('--no_import', action='store_true', help='enable exclude import on duplication code.')

    # add for cmetricsPlus
    # Convert all languages to lowercase letters.
    curr_args = sys.argv[1:]
    convert_lang_to_lower(curr_args)

    args = parser.parse_args(curr_args)

    # add for cmetricsPlus, Compatible with both --configfile and --config-file
    if not args.config_file and args.configfile:
        args.config_file = args.configfile
    if not args.configfile and args.config_file:
        args.configfile = args.config_file
    return args


# add for cmetricsPlus
# Convert all languages to lowercase letters.
def convert_lang_to_lower(args):
    option_list = ["-l", "--language"]
    for each in option_list:
        if each not in args:
            continue
        pos = args.index(each)
        for index in range(pos + 1, len(args)):
            if args[index][:1] == '-':
                break
            args[index] = args[index].lower()


def verify_process_num(process_num):
    if process_num < 1:
        print('[-] Process number must be higher than 0')
    elif process_num > multiprocessing.cpu_count():
        print('[-] Process number should not be higher than system cpu count({})'.format(
            multiprocessing.cpu_count()))
    print('[*] Using {} processes'.format(process_num))

def verify_command_parameter(args):
    verify_process_num(args.process_num)

    # verify the regular expression.
    if os.sep == '\\':
        args.exclude = args.exclude.replace('/', os.sep*2)
    try:
        re.compile(r'' + args.exclude)
    except Exception as re_err:
        print("[-] '--exclude' parameter error: invalid regular expression")
        print('[-]', "'" + args.exclude + "':", re_err)
        return False

    # verify the wildcard pattern.
    if os.sep == '\\':
        args.exclusions = args.exclusions.replace('/', os.sep)
    try:
        re.compile(r'' + reader.trans(args.exclusions))
    except Exception as re_err:
        print("[-] '--exclusions' parameter error: invalid wildcard pattern")
        print('[-]', "'" + args.exclusions + "':", re_err)
        return False

    verbose = args.verbose
    if verbose:
        print('[+] Verbosity enabled')

    file_paths = args.file_paths
    if not reader.check_file_path(file_paths):
        return False

    # added by cmetricsPlus
    file_list = args.file_list
    if file_list and not os.path.exists(file_list):
        print('[-] --file-list/-fs {} not exists.'.format(file_list))
        return False

    if verbose:
        print('[+] Using file path "{}"'.format(file_paths))

    followlinks = args.followlinks
    if verbose:
        print('[+] Following link files or paths: {}'.format(followlinks))

    if args.config_file and not os.path.isfile(args.config_file):
        print('[-] "{}" is not a valid file'.format(args.config_file))
        return False

    return True

def set_extension_languages(file_path, language, extension_languages):
    file_extension = os.path.splitext(file_path)[1]
    if file_extension not in extension_languages:
        extension_languages[file_extension] = language

def get_file_language(args, config_data, file_path, extension_languages):
    file_extension = os.path.splitext(file_path)[1]
    if file_extension in extension_languages:
        return extension_languages[file_extension]

    file_extensions = config_data['file_extensions']
    for language in args.language:
        if (language in file_extensions and
                file_extension in file_extensions[language]):
            return language
    return ''

def put_file_to_process(args, config_data, proc_q):
    loop_count = 0
    extension_languages = {}
    for file_path in reader.get_user_files(args, config_data):
        language = get_file_language(args, config_data, file_path, extension_languages)
        if not language:
            continue
        if args.verbose:
            print('[+] Reading "{}"'.format(file_path))
        print_processing_schedule(args, loop_count)
        loop_count += 1
        proc_q.put((file_path, language))
        set_extension_languages(file_path, language, extension_languages)

    return extension_languages

def set_actual_language(args, extension_languages, config_data):
    if not extension_languages:
        config_data['language'] = list(set(args.language))
    else:
        config_data['language'] = list(set(extension_languages.values()))

def put_die_to_process(workers, proc_q):
    for _ in workers:
        proc_q.put(('die', ''))

def construct_process_queue(args, config_data, workers, proc_q):
    extension_languages = put_file_to_process(args, config_data, proc_q)
    set_actual_language(args, extension_languages, config_data)
    put_die_to_process(workers, proc_q)

def print_processing_schedule(args, loop_count):
    schedule_symbols = ['|', '/', '-', '\\']
    if not args.verbose:
        schedule_symbol = schedule_symbols[loop_count % len(schedule_symbols)]
        print('[*] Reading files {}'.format(schedule_symbol), end='\r', flush=True)

def join_metrics_process(workers):
    alive = False
    for worker in workers:
        worker.join(timeout=0.01)
        if worker.is_alive():
            alive = True
    return alive

def receive_metrics_data(metrics_q, metrics_data):
    while metrics_q.qsize() > 0:
        one_metric = metrics_q.get()
        metrics_q.task_done()
        # classify metrics for good format performance.
        for metric_name, metric_value in one_metric.items():
            if not metric_name in metrics_data:
                metrics_data[metric_name] = {}
            if isinstance(metric_value, dict):
                metrics_data[metric_name].update(metric_value)
            else:
                print('[*] Incorrect metric data {}'.format(metric_value))

def process_metrics_data(args, workers, metrics_q, metrics_data):
    loop_count = 0
    alive = True
    while alive:
        print_processing_schedule(args, loop_count)
        loop_count += 1
        alive = join_metrics_process(workers)
        receive_metrics_data(metrics_q, metrics_data)

def output_to_stdout(args, config_data, metrics_data):
    output_file = args.output_file
    if output_file != 'stdout':
        return
    print(' ' * 50, end='\r')
    # Change stdout to write with replacement characters so we don't die
    # if we try to print something containing the characters encoded abnormally.
    sys.stdout.flush()
    sys.stdout = codecs.getwriter(sys.stdout.encoding)(sys.stdout.buffer, 'replace')
    for detail_info in formatter.format_metrics_data(args, config_data, metrics_data):
        print(detail_info)

def output_to_file(args, config_data, metrics_data):
    output_file = args.output_file
    if output_file == 'stdout':
        return
    with open(output_file, 'w', errors='replace', encoding='utf-8') as file:
        for detail_info in formatter.format_metrics_data(args, config_data, metrics_data):
            file.write(detail_info + '\n')
    print('[*] Written metrics data to output file "{}"'.format(output_file))

def output_metrics_data(args, config_data, metrics_data):
    output_to_stdout(args, config_data, metrics_data)
    output_to_file(args, config_data, metrics_data)


if __name__ == '__main__':
    sys.exit(not main())
