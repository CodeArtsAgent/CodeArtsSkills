import os
import json
import shutil
import sys
from utils import reader

def load_config_data_plus(config_path):
    if getattr(sys, 'frozen', False):
        application_path = os.path.dirname(sys.executable)
    elif __file__:
        application_path = os.path.dirname(os.path.abspath(__file__))
    else:
        application_path = ''

    new_config_path = config_path
    if not config_path:
        new_config_path = os.path.join(application_path, 'huawei.json')

    if not os.path.exists(new_config_path):
        print('[-] The configuration file(%s) not exists.' % new_config_path)
        return None
    return json.loads(reader.read_file_data(new_config_path))

def load_config_data(config_path, version):
    home_dir = os.path.expanduser("~")
    config_dir = os.path.join(home_dir, ".config", config_path + version)
    cmetrics_dir = os.path.abspath(os.path.join(__file__, '../..'))
    if not os.path.isdir(config_dir):
        os.makedirs(config_dir)

    home_config_file = os.path.join(config_dir, 'huawei.json')
    cmetrics_config_file = os.path.join(cmetrics_dir, 'configs', 'huawei.json')
    if (not os.path.isfile(home_config_file) or
            (os.stat(home_config_file).st_mtime < os.stat(cmetrics_config_file).st_mtime)):
        shutil.copyfile(cmetrics_config_file, home_config_file)

    return json.loads(reader.read_file_data(home_config_file))

def verify_threshold_config(config_data):
    if 'metrics_threshold' not in config_data or not config_data['metrics_threshold']:
        print('[-] Incorrect metrics_threshold configuration')
        return False
    if ('huge_folder' not in config_data['metrics_threshold'] or
            'huge_headerfile' not in config_data['metrics_threshold'] or
            'huge_non_headerfile' not in config_data['metrics_threshold'] or
            'huge_method' not in config_data['metrics_threshold'] or
            'huge_cyclomatic_complexity' not in config_data['metrics_threshold'] or
            'huge_cca_cyclomatic_complexity' not in config_data['metrics_threshold'] or
            'huge_depth' not in config_data['metrics_threshold']):
        print('[-] Metrics_threshold configuration needs ({}, {}, {}, {}, {}, {})'.format(
            'huge_folder', 'huge_headerfile', 'huge_non_headerfile',
            'huge_method', 'huge_cyclomatic_complexity','huge_cca_cyclomatic_complexity', 'huge_depth'))
        return False
    return True

def verify_other_config(config_data):
    if 'unsafe_funcs' not in config_data or not config_data['unsafe_funcs']:
        print('[-] Incorrect unsafe_funcs configuration')
        return False
    if 'clike' not in config_data['unsafe_funcs']:
        print('[-] Incorrect clike unsafe_funcs configuration')
        return False
    if 'python' not in config_data['unsafe_funcs']:
        print('[-] Incorrect python unsafe_funcs configuration')
        return False
    if 'file_extensions' not in config_data or not config_data['file_extensions']:
        print('[-] Incorrect file_extensions configuration')
        return False
    if 'config_version' not in config_data or config_data['config_version'] < '2.1.0':
        print('[-] Incorrect config_version configuration')
        return False

    # add for cmetricsPlus
    # Convert all languages to lowercase letters.
    file_ext_keys = list(config_data['file_extensions'].keys())
    for each in file_ext_keys:
        if each == each.lower():
            # The key is all lowercase letters, do not need to be converted.
            continue
        tmp_dict = config_data['file_extensions'].pop(each)
        config_data['file_extensions'][each.lower()] = tmp_dict

    return True

def verify_config_data(config_data):
    if not config_data:
        return False
    if not verify_threshold_config(config_data):
        return False
    return verify_other_config(config_data)
