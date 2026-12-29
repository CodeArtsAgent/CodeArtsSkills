# Public edition: local identifiers, paths or packaging details adapted for distribution.
import os
import re
import sys
import importlib
import multiprocessing
from utils import reader
# added by cmetricsPlus
import time
from metrics.cjava import codeduplication
from metrics.cjava import warningsuppression
from metrics.cjava import unsafefunctions
from metrics.cjava import fileduplication
from metrics.cjava import methodmetrics
from metrics.cjava import redundantcode
from metrics.cjava import codecleanser
from metrics.go import codeduplication as go_codeduplication
from metrics.go import warningsuppression as go_warningsuppression
from metrics.go import unsafefunctions as go_unsafefunctions
from metrics.go import fileduplication as go_fileduplication
from metrics.go import methodmetrics as go_methodmetrics
from metrics.go import redundantcode as go_redundantcode
from metrics.go import codecleanser as go_codecleanser
from metrics.lua import codeduplication as lua_codeduplication
from metrics.lua import warningsuppression as lua_warningsuppression
from metrics.lua import unsafefunctions as lua_unsafefunctions
from metrics.lua import fileduplication as lua_fileduplication
from metrics.lua import methodmetrics as lua_methodmetrics
from metrics.lua import redundantcode as lua_redundantcode
from metrics.lua import codecleanser as lua_codecleanser
from metrics.python import codeduplication as python_codeduplication
from metrics.python import warningsuppression as python_warningsuppression
from metrics.python import unsafefunctions as python_unsafefunctions
from metrics.python import fileduplication as python_fileduplication
from metrics.python import methodmetrics as python_methodmetrics
from metrics.python import redundantcode as python_redundantcode
from metrics.python import codecleanser as python_codecleanser
from metrics.rust import codeduplication as rust_codeduplication
from metrics.rust import warningsuppression as rust_warningsuppression
from metrics.rust import unsafefunctions as rust_unsafefunctions
from metrics.rust import fileduplication as rust_fileduplication
from metrics.rust import methodmetrics as rust_methodmetrics
from metrics.rust import redundantcode as rust_redundantcode
from metrics.rust import codecleanser as rust_codecleanser
from metrics.others import codecleanser as others_codecleanser
from metrics.others import codeduplication as others_codeduplication
from metrics.others import fileduplication as others_fileduplication
from metrics.others import methodmetrics as others_methodmetrics
from metrics.unknown import codecleanser as unknown_codecleanser
from metrics.unknown import codeduplication as unknown_codeduplication
from metrics.unknown import fileduplication as unknown_fileduplication
from metrics.unknown import methodmetrics as unknown_methodmetrics


class MetricProcess(multiprocessing.Process):
    def __init__(self, args, config_data, proc_q, metrics_q, m_procs):
        super(MetricProcess, self).__init__()
        self._args = args
        self._config_data = config_data
        self._proc_q = proc_q
        self._metrics_q = metrics_q
        self._m_procs = m_procs

    def run(self):
        # added by cmetricsPlus
        last_time = time.time()
        recv_file_flag = False

        while True:
            if self._proc_q.qsize() == 0:
                # added by cmetricsPlus
                if recv_file_flag and time.time() - last_time > 60 * 20:
                    # If no queue message is received within 20 minutes, the process exits.
                    print('[-] {}:Process timeout within 20 minutes'.format(self.name))
                    break
                time.sleep(1)
                continue

            # added by cmetricsPlus
            recv_file_flag = True
            last_time = time.time()

            file_path, file_language = self._proc_q.get()
            self._proc_q.task_done()
            if self._args.verbose:
                print('[+] {}: Processing "{}"'.format(self.name, file_path))
            if file_path == 'die':
                return

            language_process = self._m_procs[file_language]
            file_lines = reader.read_file_lines(file_path)
            if file_lines is None:
                print('[-] Skipping input "{}": Can\'t open for reading'.format(file_path))
                continue
            file_info = language_process['cleanser'](file_language, file_lines)
            if file_info != 'ok':
                print('[-] Skipping input "{}": is an abnormal file ({})'.format(
                    file_path, file_info))
                continue
            # Identify whether the file has an .ets suffix and its content contains build() or @Builder; skip if present
            if has_builder_tag_in_ark_ts(file_path, file_lines):
                print('[-] Skipping input "{}": is an arkts file containing build() or @Builder code'.format(file_path))
            else:
                for proc in language_process['proc']:
                    self._metrics_q.put(proc(file_path, file_lines, self._config_data))


def has_builder_tag_in_ark_ts(file_name, file_lines):
    """
        The purpose is not to count page code. The approach is to identify whether the file contains build() or @Builder; skip if present
    :param file_name: file name
    :param file_lines: file content
    :return: returns True if it is an ets file and the content contains them, otherwise returns False
    """
    if file_name[-4:] != '.ets':
        return False

    for line in file_lines:
        if not line:
            continue
        if '@Builder' in line or 'build()' in line:
            return True
    return False


def load_language_process(metrics_language, language_plugins_dir):
    language_process = {'proc': [], 'cleanser': None}
    if not os.path.exists(language_plugins_dir):
        return {}
    metrics_proc_plugins = os.listdir(language_plugins_dir)
    for plugin in metrics_proc_plugins:
        if plugin[0] == '_':
            continue
        plugin_match = re.match(r'(.*)\.py$', plugin)
        if not plugin_match:
            continue
        plugin_name = plugin_match.group(1)
        loaded_plugin = importlib.import_module(
            'metrics.{}.{}'.format(metrics_language, plugin_name))

        if hasattr(loaded_plugin, 'proc'):
            language_process['proc'].append(loaded_plugin.proc)
        elif hasattr(loaded_plugin, 'cleanse_lines'):
            language_process['cleanser'] = loaded_plugin.cleanse_lines

    if not language_process['proc'] or language_process['cleanser'] is None:
        return {}
    return language_process

# cmetricsPlus modified
def load_language_process_plus(metrics_language):
    cjava_procs = {'proc': [codeduplication.proc, warningsuppression.proc, unsafefunctions.proc,
                            fileduplication.proc, methodmetrics.proc, redundantcode.proc],
                   'cleanser': codecleanser.cleanse_lines}
    go_procs = {'proc': [go_codeduplication.proc, go_warningsuppression.proc, go_unsafefunctions.proc,
                       go_fileduplication.proc, go_methodmetrics.proc, go_redundantcode.proc],
                'cleanser': go_codecleanser.cleanse_lines}
    lua_procs = {'proc': [lua_codeduplication.proc, lua_warningsuppression.proc, lua_unsafefunctions.proc,
                         lua_fileduplication.proc, lua_methodmetrics.proc, lua_redundantcode.proc],
                 'cleanser': lua_codecleanser.cleanse_lines}
    python_procs = {'proc': [python_codeduplication.proc, python_warningsuppression.proc, python_unsafefunctions.proc,
                               python_fileduplication.proc, python_methodmetrics.proc, python_redundantcode.proc],
                    'cleanser': python_codecleanser.cleanse_lines}

    rust_procs = {'proc': [rust_codeduplication.proc, rust_warningsuppression.proc, rust_unsafefunctions.proc,
                               rust_fileduplication.proc, rust_methodmetrics.proc, rust_redundantcode.proc],
                    'cleanser': rust_codecleanser.cleanse_lines}

    others_procs = {'proc': [others_codeduplication.proc, others_fileduplication.proc, others_methodmetrics.proc],
                    'cleanser': others_codecleanser.cleanse_lines}

    unknown_procs = {'proc': [unknown_codeduplication.proc, unknown_fileduplication.proc, unknown_methodmetrics.proc],
                    'cleanser': unknown_codecleanser.cleanse_lines}

    metrics_procs = {'cjava': cjava_procs, 'go': go_procs, 'lua': lua_procs, 'python': python_procs, 'rust': rust_procs,
                     'others': others_procs, 'unknown': unknown_procs}

    if metrics_language in metrics_procs.keys():
        return metrics_procs[metrics_language]

    return metrics_procs['unknown']

def load_metrics_process(args, root):
    metrics_procs = {}
    metrics_plugin_dir = os.path.join(root, 'metrics')
    for language in args.language:
        metrics_language = language
        # cmetricsPlus modified by 2022-03-09; for cmetricsPlus Case-insensitive
        if language.lower() in ['clike', 'java', 'microcode', 'javascript', 'typescript', 'c#', 'cangjie', 'arkts']:
            metrics_language = 'cjava'

        if sys.argv[0][-3:] != ".py":
            # cmetricsPlus load process
            language_process = load_language_process_plus(metrics_language)
        else:
            # cmetrics load process
            language_plugins_dir = os.path.join(metrics_plugin_dir, metrics_language)
            if not os.path.exists(language_plugins_dir):
                metrics_language = 'unknown'
                language_plugins_dir = os.path.join(metrics_plugin_dir, metrics_language)
            language_process = load_language_process(metrics_language, language_plugins_dir)

        if not language_process:
            return None
        metrics_procs[language] = language_process
    return metrics_procs
