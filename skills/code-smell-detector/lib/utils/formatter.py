import os
import collections


def format_metrics_data(args, config_data, metrics_data):
    metrics_dict_constructor = MetricsDictConstructor(args, config_data, metrics_data)
    metrics_dict = metrics_dict_constructor.calculate_all_metrics()

    if args.format == 'txt':
        formater = TxtFormater(args, config_data, metrics_data, metrics_dict)
    elif args.format == 'json':
        formater = JsonFormater(args, config_data, metrics_data, metrics_dict)
    elif args.format == 'xml':
        formater = XmlFormater(args, config_data, metrics_data, metrics_dict)
    else:
        yield ''

    yield formater.format_summary()
    if args.detail:
        yield from formater.format_detail()

class MetricsDictConstructor(object):
    def __init__(self, args, config_data, metrics_data):
        self._args = args
        self._config_data = config_data
        self._metrics_data = metrics_data
        self._metrics_dict = collections.Counter()
        # cmetricPlus change:read headfile_extension in huawei.json
        if 'headfile_extensions' in config_data.keys():
            self._headfile_extensions = config_data['headfile_extensions'].keys()
        else:
            self._headfile_extensions = ['.h', '.hh', '.hpp', '.hxx', '.h++', '.inc', '.inl']

    def calculate_all_metrics(self):
        self._metrics_dict.update(self.calc_method_metrics())
        self._metrics_dict.update(self.calc_unsafe_func_metrics())
        self._metrics_dict.update(self.calc_redundant_code_metrics())
        self._metrics_dict.update(self.calc_wsuppression_metrics())
        self._metrics_dict.update(self.calc_code_duplicate_metrics())
        self._metrics_dict.update(self.calc_file_duplicate_metrics())
        self._metrics_dict.update(self.calc_code_size_metrics())
        self._metrics_dict.update(self.calc_file_count_metrics())
        self._metrics_dict.update(self.calc_huge_file_metrics())
        self._metrics_dict.update(self.calc_huge_folder_metrics())
        return self._metrics_dict

    def calc_method_metrics(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        metrics_threshold = self._config_data['metrics_threshold']
        huge_cc_threshold = metrics_threshold['huge_cyclomatic_complexity']
        huge_method_threshold = metrics_threshold['huge_method']
        huge_depth_threshold = metrics_threshold['huge_depth']
        huge_cca_cc_threshold = metrics_threshold['huge_cca_cyclomatic_complexity']

        sum_metrics = collections.Counter()
        for _, (_, _, method_metrics) in file_metrics.items():
            sum_metrics['method_count'] += len(method_metrics)
            for method_metric in method_metrics:
                method_cc = method_metric['cyclomatic_complexity']
                sum_metrics['cyclomatic_complexity'] += method_cc
                method_cca_cc = method_metric['cca_cyclomatic_complexity']
                sum_metrics['cca_cyclomatic_complexity'] += method_cca_cc
                sum_metrics['method_lines'] += method_metric['nbnc_loc']
                if method_metric['max_depth'] > sum_metrics['max_depth']:
                    sum_metrics['max_depth'] = method_metric['max_depth']
                if method_metric['max_depth'] > huge_depth_threshold:
                    sum_metrics['huge_depth'] += 1
                if method_cc > sum_metrics['max_complexity']:
                    sum_metrics['max_complexity'] = method_cc
                if method_cc > huge_cc_threshold:
                    sum_metrics['huge_cyclomatic_complexity'] += 1
                if method_metric['nbnc_loc'] > huge_method_threshold:
                    sum_metrics['huge_method'] += 1
                if method_cca_cc > sum_metrics['max_cca_complexity']:
                    sum_metrics['max_cca_complexity'] = method_cca_cc
                if method_cca_cc > huge_cca_cc_threshold:
                    sum_metrics['huge_cca_cyclomatic_complexity'] += 1

        return sum_metrics

    def calc_unsafe_func_metrics(self):
        unsafe_func_count = 0
        unsafe_funcs = {}
        if 'unsafe_func' in self._metrics_data:
            unsafe_funcs = self._metrics_data['unsafe_func']

        for _, (file_dangfunc_count, _) in unsafe_funcs.items():
            unsafe_func_count += file_dangfunc_count
        return {'unsafe_func': unsafe_func_count}

    def calc_redundant_code_metrics(self):
        redundant_code_count = 0
        redundant_codes = {}
        if 'redundant_code' in self._metrics_data:
            redundant_codes = self._metrics_data['redundant_code']

        for _, redundant_code_lines in redundant_codes.items():
            redundant_code_count += len(redundant_code_lines)
        return {'redundant_code': redundant_code_count}

    def calc_wsuppression_metrics(self):
        warning_suppression_count = 0
        warning_suppression_codes = {}
        if 'warning_suppression' in self._metrics_data:
            warning_suppression_codes = self._metrics_data['warning_suppression']

        for _, warning_suppression_lines in warning_suppression_codes.items():
            warning_suppression_count += len(warning_suppression_lines)
        return {'warning_suppression': warning_suppression_count}

    def calc_code_duplicate_metrics(self):
        code_duplications = {}
        if 'code_duplication' in self._metrics_data:
            code_duplications = self._metrics_data['code_duplication']
        duplicate_slice_digest = get_duplication_code_counter(code_duplications)

        all_files_duplication_lines = 0
        non_hfiles_duplication_lines = 0
        duplication_threshold = self._config_data['metrics_threshold']['duplication_code']
        file_dup_lines_record = collections.Counter()
        for file_path, slice_record in code_duplications.items():
            one_file_duplication_lines = self.calc_one_file_duplicate_lines(
                slice_record, duplicate_slice_digest, duplication_threshold)
            if one_file_duplication_lines > 0:
                file_dup_lines_record[file_path] = one_file_duplication_lines
                all_files_duplication_lines += one_file_duplication_lines
                if not self.is_header_file(file_path):
                    non_hfiles_duplication_lines += one_file_duplication_lines

        duplicate_code_info = duplicate_slice_digest
        duplicate_code_info['duplicate_code'] = all_files_duplication_lines
        duplicate_code_info['non_hfiles_duplicate_code'] = non_hfiles_duplication_lines
        duplicate_code_info.update(file_dup_lines_record)
        return duplicate_code_info

    def calc_file_duplicate_metrics(self):
        file_duplications = {}
        if 'file_duplication' in self._metrics_data:
            file_duplications = self._metrics_data['file_duplication']

        files_duplication_cnt = collections.Counter()
        non_hfiles_duplication_cnt = collections.Counter()
        for file_path, file_digest in file_duplications.items():
            files_duplication_cnt[file_digest] += 1
            if not self.is_header_file(file_path):
                non_hfiles_duplication_cnt[file_digest] += 1

        all_files_duplicate_total = self.calc_duplicate_files_total(files_duplication_cnt)
        non_hfiles_duplicate_total = self.calc_duplicate_files_total(non_hfiles_duplication_cnt)
        return {'duplicate_files': all_files_duplicate_total,
                'non_hfiles_duplicate_files': non_hfiles_duplicate_total}

    def calc_code_size_metrics(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        nbnc_lines, raw_lines = 0, 0
        for _, file_metrics in file_metrics.items():
            nbnc_lines += file_metrics[0]
            raw_lines += file_metrics[1]
        return {'code_size': nbnc_lines, 'raw_lines': raw_lines}

    def calc_file_count_metrics(self):
        file_count = 0
        # Only calculates the files processed with 'file_metrics'
        if 'file_metrics' in self._metrics_data:
            file_count = len(self._metrics_data['file_metrics'])

        return {'file_count': file_count}

    def calc_huge_file_metrics(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        metrics_threshold = self._config_data['metrics_threshold']
        huge_hfile_threshold = metrics_threshold['huge_headerfile']
        huge_non_hfile_threshold = metrics_threshold['huge_non_headerfile']

        huge_file_metrics = collections.Counter()
        for file_path, file_metrics in file_metrics.items():
            nbnc_lines = file_metrics[0]
            if self.is_header_file(file_path) and nbnc_lines > huge_hfile_threshold:
                huge_file_metrics['huge_headerfile'] += 1
            if not self.is_header_file(file_path) and nbnc_lines > huge_non_hfile_threshold:
                huge_file_metrics['huge_non_headerfile'] += 1
        return huge_file_metrics

    def calc_huge_folder_metrics(self):
        folder_size = collections.Counter()
        self.construct_folder_size_info(folder_size)
        self.filter_unrelated_parent_folder(folder_size)
        return self.generate_huge_folder_info(folder_size)

    @staticmethod
    def calc_duplicate_files_total(file_duplication_cnt):
        file_collision_list = list(filter(lambda x: x > 1, file_duplication_cnt.values()))
        file_collision_count = 0
        for value in file_collision_list:
            file_collision_count += value # Count duplicate not rdundant files
        return file_collision_count

    @staticmethod
    def calc_one_file_duplicate_lines(slice_record, duplicate_slice_digest, duplication_threshold):
        file_duplication_lines = 0
        last_duplication_lines = 0
        dup_end_linenum = -1
        last_linenum = -1

        for start_linenum, end_linenum, slice_digest in slice_record:
            if duplicate_slice_digest[slice_digest] > 1:
                dup_end_linenum = end_linenum
                last_duplication_lines = 0
            else:
                # to del single slice digest for performance, it is not good here.
                del duplicate_slice_digest[slice_digest]
            if start_linenum <= dup_end_linenum:
                file_duplication_lines += 1
                last_duplication_lines += 1
                last_linenum = start_linenum
        # Calc last duplication block
        if last_linenum < dup_end_linenum:
            file_duplication_lines += duplication_threshold - last_duplication_lines
        return file_duplication_lines

    def construct_folder_size_info(self, folder_size):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        for file_path, _ in file_metrics.items():
            folder = os.path.dirname(file_path).rstrip(os.sep) + os.sep
            folder_size[folder] += 1

        # Only calculate the folders that contain files.
        for folder in list(folder_size.keys()):
            parent_folder = os.path.dirname(folder.rstrip(os.sep)).rstrip(os.sep) + os.sep
            folder_size[parent_folder] += 1
            while folder_size[parent_folder] == 1:
                sub_folder = parent_folder
                parent_folder = os.path.dirname(sub_folder.rstrip(os.sep)).rstrip(os.sep) + os.sep
                if parent_folder == sub_folder:
                    break
                folder_size[parent_folder] += 1

    def filter_unrelated_parent_folder(self, folder_size):
        for file_path in self._args.file_paths:
            parent_path = ''
            folder_path = file_path
            if os.path.isfile(file_path):
                folder_path = os.path.dirname(file_path).rstrip(os.sep) + os.sep
                folder_size[folder_path] -= 1
                if folder_size[folder_path] <= 0:
                    del folder_size[folder_path]

            parent_path = os.path.dirname(folder_path.rstrip(os.sep)).rstrip(os.sep) + os.sep
            folder_size[parent_path] -= 1
            while folder_size[parent_path] <= 0:
                del folder_size[parent_path]
                parent_path = os.path.dirname(parent_path.rstrip(os.sep)).rstrip(os.sep) + os.sep
                if folder_size[parent_path] == 0:
                    break
                folder_size[parent_path] -= 1

    def generate_huge_folder_info(self, folder_size):
        metrics_threshold = self._config_data['metrics_threshold']
        huge_folder_threshold = metrics_threshold['huge_folder']

        folder_total = len(folder_size)
        huge_folder = dict(sorted(filter(
            lambda x: x[1] > huge_folder_threshold, folder_size.items())))
        huge_folder['huge_folder_count'] = len(huge_folder)
        huge_folder['folder_total'] = folder_total
        return huge_folder

    def is_header_file(self, file_path):
        _, file_extension = os.path.splitext(file_path)
        return file_extension in self._headfile_extensions


_DETAILED_OPTION = ['unsafe-function', 'redundant-code', 'code-duplication',
                    'file-duplication', 'method-metric', 'file-size',
                    'huge-folder', 'warning-suppression']

class TxtFormater(object):
    def __init__(self, args, config_data, metrics_data, metrics_dict):
        self._args = args
        self._config_data = config_data
        self._metrics_data = metrics_data
        self._metrics_dict = metrics_dict

    def format_summary(self):
        summary_dict = get_summary_dict_data(self._metrics_dict, self._config_data)
        out = self.format_code_lines_data(summary_dict)
        out += self.format_method_data(summary_dict)
        out += self.format_file_data(summary_dict)
        out += self.format_code_duplication_data(summary_dict)
        out += self.format_zero_clearing_data(summary_dict)
        out += self.format_basic_data(summary_dict)
        return out

    def format_code_lines_data(self, summary_dict):
        out = '[*] Code Size: {}\n'.format(summary_dict['code_size'])
        out += '[*] Raw Lines: {}\n'.format(summary_dict['raw_lines'])
        return out

    def format_method_data(self, summary_dict):
        out = '[*] Methods Total: {}\n'.format(summary_dict['methods_total'])
        out += '[*] Cyclomatic Complexity Total: {}\n'.format(
            summary_dict['cyclomatic_complexity_total'])
        out += '[*] Cyclomatic Complexity per Method: {}\n'.format(
            summary_dict['cyclomatic_complexity_per_method'])
        out += '[*] Maximum Cyclomatic Complexity: {}\n'.format(
            summary_dict['maximum_cyclomatic_complexity'])
        out += '[*] Huge Cyclomatic Complexity Total: {}\n'.format(
            summary_dict['huge_cyclomatic_complexity_total'])
        out += '[*] Huge Cyclomatic Complexity Ratio: {}%\n'.format(
            summary_dict['huge_cyclomatic_complexity_ratio'])
        out += '[*] Maximum Depth: {}\n'.format(summary_dict['maximum_depth'])
        out += '[*] Huge Depth Total: {}\n'.format(summary_dict['huge_depth_total'])
        out += '[*] Huge Depth Ratio: {}%\n'.format(summary_dict['huge_depth_ratio'])
        out += '[*] Method Lines: {}\n'.format(summary_dict['method_lines'])
        out += '[*] Lines per Method: {}\n'.format(summary_dict['lines_per_method'])
        out += '[*] Huge Method Total: {}\n'.format(summary_dict['huge_method_total'])
        out += '[*] Huge Method Ratio: {}%\n'.format(summary_dict['huge_method_ratio'])
        out += '[*] CCA Cyclomatic Complexity Total: {}\n'.format(
            summary_dict['cca_cyclomatic_complexity_total'])
        out += '[*] CCA Cyclomatic Complexity Per Method: {}\n'.format(
            summary_dict['cca_cyclomatic_complexity_per_method'])
        out += '[*] Maximum CCA Cyclomatic Complexity: {}\n'.format(
            summary_dict['maximum_cca_cyclomatic_complexity'])
        out += '[*] Huge CCA Cyclomatic Complexity Total: {}\n'.format(
            summary_dict['huge_cca_cyclomatic_complexity_total'])
        out += '[*] cyclomatic complexity adequacy: {}%\n'.format(
            summary_dict['cyclomatic_complexity_adequacy'])

        return out

    def format_file_data(self, summary_dict):
        out = '[*] Files Total: {}\n'.format(summary_dict['files_total'])
        out += '[*] Folders Total: {}\n'.format(summary_dict['folders_total'])
        out += '[*] Lines per File: {}\n'.format(summary_dict['lines_per_file'])
        out += '[*] Huge Headerfile Total: {}\n'.format(summary_dict['huge_headerfile_total'])
        out += '[*] Huge Headerfile Ratio: {}%\n'.format(summary_dict['huge_headerfile_ratio'])
        out += '[*] Huge non-headerfile Total: {}\n'.format(
            summary_dict['huge_non_headerfile_total'])
        out += '[*] Huge non-headerfile Ratio: {}%\n'.format(
            summary_dict['huge_non_headerfile_ratio'])
        out += '[*] Huge Folder Total: {}\n'.format(summary_dict['huge_folder_total'])
        out += '[*] Huge Folder Ratio: {}%\n'.format(summary_dict['huge_folder_ratio'])
        out += '[*] File Duplication Total: {}\n'.format(summary_dict['file_duplication_total'])
        out += '[*] File Duplication Ratio: {}%\n'.format(summary_dict['file_duplication_ratio'])
        out += '[*] File Duplication Total(non-headerfiles): {}\n'.format(
            summary_dict['non_hfile_duplication_total'])
        out += '[*] File Duplication Ratio(non-headerfiles): {}%\n'.format(
            summary_dict['non_hfile_duplication_ratio'])
        return out

    def format_code_duplication_data(self, summary_dict):
        out = '[*] Code Duplication Total: {}\n'.format(summary_dict['code_duplication_total'])
        out += '[*] Code Duplication Ratio: {}%\n'.format(summary_dict['code_duplication_ratio'])
        out += '[*] Code Duplication Total(non-headerfiles): {}\n'.format(
            summary_dict['non_hfile_code_duplication_total'])
        out += '[*] Code Duplication Ratio(non-headerfiles): {}%\n'.format(
            summary_dict['non_hfile_code_duplication_ratio'])
        return out

    def format_zero_clearing_data(self, summary_dict):
        out = '[*] Unsafe Functions Total: {}\n'.format(summary_dict['unsafe_functions_total'])
        out += '[*] Unsafe Functions Ratio: {}/KLOC\n'.format(
            summary_dict['unsafe_functions_kloc'])

        out += '[*] Redundant Code Total: {}\n'.format(summary_dict['redundant_code_total'])
        out += '[*] Redundant Code Ratio: {}/KLOC\n'.format(
            summary_dict['redundant_code_kloc'])

        out += '[*] Warning Suppression Total: {}\n'.format(
            summary_dict['warning_suppression_total'])
        out += '[*] Warning Suppression Ratio: {}/KLOC\n'.format(
            summary_dict['warning_suppression_kloc'])
        return out

    def format_basic_data(self, summary_dict):
        out = '[*] Huge Folder Threshold: {}\n'.format(
            summary_dict['metrics_threshold']['huge_folder'])
        out += '[*] Huge Headerfile Threshold: {}\n'.format(
            summary_dict['metrics_threshold']['huge_headerfile'])
        out += '[*] Huge non-headerfile Threshold: {}\n'.format(
            summary_dict['metrics_threshold']['huge_non_headerfile'])
        out += '[*] Huge Method Threshold: {}\n'.format(
            summary_dict['metrics_threshold']['huge_method'])
        out += '[*] Huge Cyclomatic Complexity Threshold: {}\n'.format(
            summary_dict['metrics_threshold']['huge_cyclomatic_complexity'])
        out += '[*] Huge CCA Cyclomatic Complexity Threshold: {}\n'.format(
            summary_dict['metrics_threshold']['huge_cca_cyclomatic_complexity'])
        out += '[*] Huge Depth Threshold: {}\n'.format(
            summary_dict['metrics_threshold']['huge_depth'])
        out += '[*] Code Duplication Threshold: {}\n'.format(
            summary_dict['metrics_threshold']['duplication_code'])
        language = '{}'.format(sorted(summary_dict['language'])).strip('[]').replace("'", '')
        out += '[*] Language: {}\n'.format(language)
        out += '[*] Command Line: {}\n'.format(summary_dict['command_line'])
        out += self.format_version()
        return out

    def format_detail(self):
        format_switch = self._args.detail
        if 'all' in format_switch:
            format_switch.extend(_DETAILED_OPTION)

        yield '****************Detailed Metrics****************'
        if 'unsafe-function' in format_switch:
            yield from self.format_unsafe_function()
        if 'redundant-code' in format_switch:
            yield from self.format_redundant_code()
        if 'warning-suppression' in format_switch:
            yield from self.format_warning_suppression()
        if 'code-duplication' in format_switch:
            yield from self.format_code_duplication_metrics()
        if 'file-duplication' in format_switch:
            yield from self.format_file_duplication_metrics()
        if 'method-metric' in format_switch:
            yield from self.format_method_metrics()
        if 'file-size' in format_switch:
            yield from self.format_file_sizes()
        if 'huge-folder' in format_switch:
            yield from self.format_huge_folder()
        yield self.format_version()

    def format_unsafe_function(self):
        unsafe_funcs = {}
        if 'unsafe_func' in self._metrics_data:
            unsafe_funcs = self._metrics_data['unsafe_func']

        if self._metrics_dict['unsafe_func']:
            yield '[*] Found unsafe functions in the following files:'
        for file_path, (_, unsafe_func_lines) in sorted(unsafe_funcs.items()):
            for linenum, unsafe_func in unsafe_func_lines.items():
                yield '{}({}) uses unsafe functions: {}'.format(
                    file_path, linenum, unsafe_func)

    def format_redundant_code(self):
        redundant_codes = {}
        if 'redundant_code' in self._metrics_data:
            redundant_codes = self._metrics_data['redundant_code']

        if self._metrics_dict['redundant_code']:
            yield '[*] Found redundant codes in the following files:'
        for file_path, redundant_code_lines in sorted(redundant_codes.items()):
            for redundant_code_line in redundant_code_lines:
                yield '{}({}) has redundant codes'.format(file_path, redundant_code_line)

    def format_warning_suppression(self):
        warning_suppressions = {}
        if 'warning_suppression' in self._metrics_data:
            warning_suppressions = self._metrics_data['warning_suppression']

        if self._metrics_dict['warning_suppression']:
            yield '[*] Found warning suppression declarations in the following files:'
        for file_path, warning_suppression_lines in sorted(warning_suppressions.items()):
            for warning_suppression_line in warning_suppression_lines:
                yield '{}({}) has a warning suppression declaration'.format(
                    file_path, warning_suppression_line)

    def format_code_duplication_metrics(self):
        duplication_threshold = self._config_data['metrics_threshold']['duplication_code']
        code_duplication_record = get_code_duplication_record(self._args,
            self._metrics_data, self._metrics_dict, duplication_threshold)

        for _, duplication_slices in code_duplication_record.items():
            duplicate_lines = 0
            for file_path, duplication_slice in duplication_slices.items():
                for slice_info in duplication_slice.values():
                    if duplicate_lines == 0:
                        duplicate_lines = slice_info[2]
                        yield '[*] Found {} duplicate lines in the following files:'.format(
                            duplicate_lines)
                    start_linenum = slice_info[0]
                    end_linenum = slice_info[1]
                    yield '{}({}): {}:{}'.format(
                        file_path, start_linenum, start_linenum, end_linenum)

    def format_file_duplication_metrics(self):
        file_duplications = {}
        if 'file_duplication' in self._metrics_data:
            file_duplications = self._metrics_data['file_duplication']

        duplication_files = get_duplication_file_record(file_duplications)
        for _, files_record in sorted(duplication_files.items()):
            if len(files_record) > 1:
                yield '[*] Found duplicate files'
                for duplication_file in files_record:
                    yield '{}'.format(duplication_file)

    def format_method_metrics(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        for file_path, (_, _, method_metrics) in sorted(file_metrics.items()):
            if len(method_metrics) <= 0:
                continue
            complex_method = {'max_depth_value': 0, 'max_depth_method': '',
                              'max_complexity_value': 0, 'max_complexity_method': '',
                              'max_cca_complexity_value': 0, 'max_cca_complexity_method': ''}

            yield "[*] {}'s method metrics:".format(file_path)
            for method_metric in method_metrics:
                out = '{}({})->{}:\n'.format(
                    file_path, method_metric['start_line'], method_metric['method_name'])
                out += '  - start line: {}\n'.format(method_metric['start_line'])
                out += '  - end line: {}\n'.format(method_metric['end_line'])
                out += '  - cyclomatic complexity: {}\n'.format(
                    method_metric['cyclomatic_complexity'])
                out += '  - cca cyclomatic complexity: {}\n'.format(
                    method_metric['cca_cyclomatic_complexity'])
                out += '  - max depth: {}\n'.format(method_metric['max_depth'])
                out += '  - nbnc loc: {}'.format(method_metric['nbnc_loc'])
                yield out
                find_complex_method(method_metric, complex_method)
            out = 'complex method:\n'
            out += '  - max depth: {}\n'.format(complex_method['max_depth_value'])
            out += '  - max depth method: {}\n'.format(complex_method['max_depth_method'])
            out += '  - max complexity: {}\n'.format(complex_method['max_complexity_value'])
            out += '  - max complexity method: {}'.format(complex_method['max_complexity_method'])
            out += '  - max cca complexity: {}\n'.format(complex_method['max_cca_complexity_value'])
            out += '  - max cca complexity method: {}'.format(complex_method['max_cca_complexity_method'])
            yield out

    def format_file_sizes(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        if file_metrics:
            yield "[*] Code size in the following files:"
        for file_path, file_metric in sorted(file_metrics.items()):
            dup_code_lines = 0
            if file_path in self._metrics_dict:
                dup_code_lines = self._metrics_dict[file_path]
            yield '{}({}): [{}, {}, {}]'.format(
                file_path, file_metric[1],
                file_metric[0], file_metric[1], dup_code_lines)

    def format_huge_folder(self):
        metrics_threshold = self._config_data['metrics_threshold']
        huge_folder_threshold = metrics_threshold['huge_folder']

        if self._metrics_dict['huge_folder_count'] > 0:
            yield "[*] Huge folders in the following(> {}):".format(huge_folder_threshold)
        for folder_name, folder_size in self._metrics_dict.items():
            if isinstance(folder_name, str) and os.path.isdir(folder_name):
                if folder_name.find(os.sep) != -1 and folder_size > huge_folder_threshold:
                    yield "{}: {}".format(folder_name, folder_size)

    def format_version(self):
        out = '[*] Configuration Version: {}\n'.format(self._config_data['config_version'])
        out += '[*] Cmetrics Version: {}'.format(self._config_data['cmetrics_version'])
        return out


class JsonFormater(object):
    def __init__(self, args, config_data, metrics_data, metrics_dict):
        self._args = args
        self._config_data = config_data
        self._metrics_data = metrics_data
        self._metrics_dict = metrics_dict

    def format_summary(self):
        summary_dict = get_summary_dict_data(self._metrics_dict, self._config_data)
        summary_metrics = subdict_to_json({"summary_metrics": summary_dict}, indent=2)
        if not self._args.detail:
            return '{\n' + summary_metrics + '\n}'
        return '{\n' + summary_metrics + ','

    def format_detail(self):
        format_switch = self._args.detail
        if 'all' in format_switch:
            format_switch.extend(_DETAILED_OPTION)

        yield '  "detail_metrics": {'
        if 'unsafe-function' in format_switch:
            yield from self.format_unsafe_function()
        if 'redundant-code' in format_switch:
            yield from self.format_redundant_code()
        if 'warning-suppression' in format_switch:
            yield from self.format_warning_suppression()
        if 'code-duplication' in format_switch:
            yield from self.format_code_duplication_metrics()
        if 'file-duplication' in format_switch:
            yield from self.format_file_duplication_metrics()
        if 'method-metric' in format_switch:
            yield from self.format_method_metrics()
        if 'file-size' in format_switch:
            yield from self.format_file_sizes()
        if 'huge-folder' in format_switch:
            yield from self.format_huge_folder()
        yield self.format_version()
        yield '  }'
        yield '}'

    def format_unsafe_function(self):
        unsafe_funcs = {}
        if 'unsafe_func' in self._metrics_data:
            unsafe_funcs = self._metrics_data['unsafe_func']

        yield '    "unsafe_functions": {'
        dict_dumps = ''
        for file_path, (_, unsafe_func_lines) in sorted(unsafe_funcs.items()):
            if unsafe_func_lines:
                if dict_dumps:
                    yield dict_dumps + ','
                dict_dumps = subdict_to_json({file_path: unsafe_func_lines}, indent=6)

        if dict_dumps:
            yield dict_dumps
        yield '    },'

    def format_redundant_code(self):
        redundant_codes = {}
        if 'redundant_code' in self._metrics_data:
            redundant_codes = self._metrics_data['redundant_code']

        yield '    "redundant_codes": {'
        dict_dumps = ''
        for file_path, redundant_code_lines in sorted(redundant_codes.items()):
            if redundant_code_lines:
                if dict_dumps:
                    yield dict_dumps + ','
                dict_dumps = subdict_to_json({file_path: redundant_code_lines}, indent=6)

        if dict_dumps:
            yield dict_dumps
        yield '    },'

    def format_warning_suppression(self):
        warning_suppressions = {}
        if 'warning_suppression' in self._metrics_data:
            warning_suppressions = self._metrics_data['warning_suppression']

        yield '    "warning_suppressions": {'
        dict_dumps = ''
        for file_path, warning_suppression_lines in sorted(warning_suppressions.items()):
            if warning_suppression_lines:
                if dict_dumps:
                    yield dict_dumps + ','
                dict_dumps = subdict_to_json({file_path: warning_suppression_lines}, indent=6)

        if dict_dumps:
            yield dict_dumps
        yield '    },'

    def format_code_duplication_metrics(self):
        duplication_threshold = self._config_data['metrics_threshold']['duplication_code']
        code_duplication_record = get_code_duplication_record(self._args,
            self._metrics_data, self._metrics_dict, duplication_threshold)

        duplication_code_num = 1
        yield '    "duplication_codes": {'
        dict_dumps = ''
        for _, duplication_slices in code_duplication_record.items():
            file_info = {}
            for file_path, duplication_slice in duplication_slices.items():
                for slice_info in duplication_slice.values():
                    if 'duplicate_lines' not in file_info:
                        file_info['duplicate_lines'] = slice_info[2]
                    if file_path not in file_info:
                        file_info[file_path] = []
                    file_info[file_path].append((slice_info[0], slice_info[1]))
            if not file_info:
                continue

            duplication_code_name = 'duplication_code_{}'.format(duplication_code_num)
            duplication_code_num += 1
            if dict_dumps:
                yield dict_dumps + ','
            dict_dumps = subdict_to_json({duplication_code_name: file_info}, indent=6)

        if dict_dumps:
            yield dict_dumps
        yield '    },'

    def format_file_duplication_metrics(self):
        file_duplications = {}
        if 'file_duplication' in self._metrics_data:
            file_duplications = self._metrics_data['file_duplication']

        duplication_files = get_duplication_file_record(file_duplications)
        duplication_file_num = 1
        yield '    "duplication_files": {'
        dict_dumps = ''
        for _, files_record in sorted(duplication_files.items()):
            if len(files_record) > 1:
                duplication_file_name = 'duplication_file_{}'.format(duplication_file_num)
                duplication_file_num += 1
                if dict_dumps:
                    yield dict_dumps + ','
                dict_dumps = subdict_to_json({duplication_file_name: files_record}, indent=6)

        if dict_dumps:
            yield dict_dumps
        yield '    },'

    def format_method_metrics(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        yield '    "method_metrics": {'
        dict_dumps = ''
        for file_path, (_, _, method_metrics) in sorted(file_metrics.items()):
            if not method_metrics:
                continue
            complex_method = {'max_depth_value': 0, 'max_depth_method': '',
                              'max_complexity_value': 0, 'max_complexity_method': '',
                              'max_cca_complexity_value': 0, 'max_cca_complexity_method': ''}
            for method_metric in method_metrics:
                find_complex_method(method_metric, complex_method)
            method_metrics.append(complex_method)
            if dict_dumps:
                yield dict_dumps + ','
            dict_dumps = subdict_to_json({file_path: method_metrics}, indent=6)
            del method_metrics[-1]

        if dict_dumps:
            yield dict_dumps
        yield '    },'

    def format_file_sizes(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        yield '    "file_sizes": {'
        dict_dumps = ''
        for file_path, file_metric in sorted(file_metrics.items()):
            dup_code_lines = 0
            if file_path in self._metrics_dict:
                dup_code_lines = self._metrics_dict[file_path]
            all_size = [file_metric[0], file_metric[1]]
            all_size.append(dup_code_lines)
            if dict_dumps:
                yield dict_dumps + ','
            dict_dumps = subdict_to_json({file_path: all_size}, indent=6)

        if dict_dumps:
            yield dict_dumps
        yield '    },'

    def format_huge_folder(self):
        metrics_threshold = self._config_data['metrics_threshold']
        huge_folder_threshold = metrics_threshold['huge_folder']

        yield '    "huge_folder": {'
        dict_dumps = ''
        for folder_name, folder_size in self._metrics_dict.items():
            if not isinstance(folder_name, str) or not os.path.isdir(folder_name):
                continue
            if folder_name.find(os.sep) != -1 and folder_size > huge_folder_threshold:
                if dict_dumps:
                    yield dict_dumps + ','
                dict_dumps = subdict_to_json({folder_name: folder_size}, indent=6)

        if dict_dumps:
            yield dict_dumps
        yield '    },'

    def format_version(self):
        return subdict_to_json(
            {'config_version': self._config_data['config_version'],
             'cmetrics_version': self._config_data['cmetrics_version']},
            indent=4)


class XmlFormater(object):
    def __init__(self, args, config_data, metrics_data, metrics_dict):
        self._args = args
        self._config_data = config_data
        self._metrics_data = metrics_data
        self._metrics_dict = metrics_dict

    def format_summary(self):
        out = '<?xml version="1.0" encoding="utf-8"?>\n'
        # For less store space, no indent for next level element of code_metrics
        out += '<code_metrics>\n'
        summary_dict = get_summary_dict_data(self._metrics_dict, self._config_data)
        summary_xml = dict_to_xml(summary_dict, indent=2)
        out += '<summary_metrics>\n{}\n</summary_metrics>'.format(summary_xml)
        if not self._args.detail:
            out += '\n</code_metrics>'
        return out

    def format_detail(self):
        format_switch = self._args.detail
        if 'all' in format_switch:
            format_switch.extend(_DETAILED_OPTION)

        yield '<detail_metrics>'
        if 'unsafe-function' in format_switch:
            yield from self.format_unsafe_function()
        if 'redundant-code' in format_switch:
            yield from self.format_redundant_code()
        if 'warning-suppression' in format_switch:
            yield from self.format_warning_suppresion()
        if 'code-duplication' in format_switch:
            yield from self.format_code_duplication_metrics()
        if 'file-duplication' in format_switch:
            yield from self.format_file_duplication_metrics()
        if 'method-metric' in format_switch:
            yield from self.format_method_metrics()
        if 'file-size' in format_switch:
            yield from self.format_file_sizes()
        if 'huge-folder' in format_switch:
            yield from self.format_huge_folder()
        yield from self.format_version()
        yield '</detail_metrics>'
        yield '</code_metrics>'

    def format_unsafe_function(self):
        unsafe_funcs = {}
        if 'unsafe_func' in self._metrics_data:
            unsafe_funcs = self._metrics_data['unsafe_func']

        yield '  <unsafe_functions>'
        for file_path, (_, unsafe_func_lines) in sorted(unsafe_funcs.items()):
            if unsafe_func_lines:
                yield '    <file_path name="{}">'.format(file_path).replace('&', '&amp;')
                for linenum, unsafe_func_names in unsafe_func_lines.items():
                    dang_func_string = '{}'.format(unsafe_func_names).strip('[]')
                    dang_func_tag = '      <unsafe_function line="{}">{}</unsafe_function>'
                    yield dang_func_tag.format(linenum, dang_func_string.replace("'", ''))
                yield '    </file_path>'
        yield '  </unsafe_functions>'

    def format_redundant_code(self):
        redundant_codes = {}
        if 'redundant_code' in self._metrics_data:
            redundant_codes = self._metrics_data['redundant_code']

        yield '  <redundant_codes>'
        for file_path, redundant_code_lines in sorted(redundant_codes.items()):
            if redundant_code_lines:
                yield '    <file_path name="{}">'.format(file_path).replace('&', '&amp;')
                line_string = '{}'.format(redundant_code_lines).strip('[]')
                yield '      <line>{}</line>'.format(line_string)
                yield '    </file_path>'
        yield '  </redundant_codes>'

    def format_warning_suppresion(self):
        warning_suppressions = {}
        if 'warning_suppression' in self._metrics_data:
            warning_suppressions = self._metrics_data['warning_suppression']

        yield '  <warning_suppressions>'
        for file_path, warning_suppression_lines in sorted(warning_suppressions.items()):
            if warning_suppression_lines:
                yield '    <file_path name="{}">'.format(file_path).replace('&', '&amp;')
                line_string = '{}'.format(warning_suppression_lines).strip('[]')
                yield '      <line>{}</line>'.format(line_string)
                yield '    </file_path>'
        yield '  </warning_suppressions>'

    def format_code_duplication_metrics(self):
        duplication_threshold = self._config_data['metrics_threshold']['duplication_code']
        code_duplication_record = get_code_duplication_record(self._args,
            self._metrics_data, self._metrics_dict, duplication_threshold)

        yield '  <duplication_codes>'
        for _, duplication_slices in code_duplication_record.items():
            file_info = {}
            duplicate_lines = 0
            for file_path, duplication_slice in duplication_slices.items():
                file_info[file_path] = []
                for slice_info in duplication_slice.values():
                    if duplicate_lines == 0:
                        duplicate_lines = slice_info[2]
                    file_info[file_path].append((slice_info[0], slice_info[1]))
            if not file_info:
                continue

            yield '    <duplication_code>'
            yield dict_to_xml({'duplicate_lines': duplicate_lines}, indent=6)
            yield dict_to_xml(
                file_info, key_name='file_path', value_name='duplication_block', indent=6)
            yield '    </duplication_code>'
        yield '  </duplication_codes>'

    def format_file_duplication_metrics(self):
        file_duplications = {}
        if 'file_duplication' in self._metrics_data:
            file_duplications = self._metrics_data['file_duplication']

        duplication_files = get_duplication_file_record(file_duplications)
        yield '  <duplication_files>'
        for _, files_record in sorted(duplication_files.items()):
            if len(files_record) > 1:
                yield '      <duplication_file>'
                for file_path in files_record:
                    yield '        <file_path>{}</file_path>'.format(
                        file_path).replace('&', '&amp;')
                yield '      </duplication_file>'
        yield '  </duplication_files>'

    def format_method_metrics(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        yield '  <method_metrics>'
        for file_path, (_, _, method_metrics) in sorted(file_metrics.items()):
            complex_method = {'max_depth_value': 0, 'max_depth_method': '',
                              'max_complexity_value': 0, 'max_complexity_method': '',
                              'max_cca_complexity_value': 0, 'max_cca_complexity_method': ''}
            yield '    <file_path name="{}">'.format(file_path).replace('&', '&amp;')
            for method_metric in method_metrics:
                yield '      <method>'
                yield dict_to_xml(method_metric, indent=8)
                yield '      </method>'
                find_complex_method(method_metric, complex_method)
            if complex_method['max_depth_method'] or complex_method['max_complexity_method']:
                yield '      <complex_method>'
                yield dict_to_xml(complex_method, indent=8)
                yield '      </complex_method>'
            yield '    </file_path>'
        yield '  </method_metrics>'

    def format_file_sizes(self):
        file_metrics = {}
        if 'file_metrics' in self._metrics_data:
            file_metrics = self._metrics_data['file_metrics']

        yield '  <file_sizes>'
        for file_path, file_metric in sorted(file_metrics.items()):
            dup_code_lines = 0
            if file_path in self._metrics_dict:
                dup_code_lines = self._metrics_dict[file_path]
            size_list = [file_metric[0], file_metric[1], dup_code_lines]
            size_string = '{}'.format(size_list).strip('[]')
            yield '    <file_size name="{}">{}</file_size>'.format(
                file_path, size_string).replace('&', '&amp;')
        yield '  </file_sizes>'

    def format_huge_folder(self):
        metrics_threshold = self._config_data['metrics_threshold']
        huge_folder_threshold = metrics_threshold['huge_folder']

        yield '  <huge_folder>'
        for folder_name, folder_size in self._metrics_dict.items():
            if isinstance(folder_name, str) and os.path.isdir(folder_name):
                if folder_name.find(os.sep) != -1 and folder_size > huge_folder_threshold:
                    yield '    <folder name="{}">{}</folder>'.format(
                        folder_name, folder_size).replace('&', '&amp;')
        yield '  </huge_folder>'

    def format_version(self):
        yield dict_to_xml(
            {'config_version': self._config_data['config_version'],
             'cmetrics_version': self._config_data['cmetrics_version']}, indent=2)


def get_summary_dict_data(metrics_dict, config_data):
    summary_dict = {}
    get_code_lines_data(metrics_dict, summary_dict)
    get_method_data(metrics_dict, summary_dict)
    get_file_data(metrics_dict, summary_dict)
    get_code_duplication_data(metrics_dict, summary_dict)
    get_zero_clearing_data(metrics_dict, summary_dict)
    get_basic_data(config_data, summary_dict)
    return summary_dict

def get_code_lines_data(metrics_dict, summary_dict):
    summary_dict['code_size'] = 0 if 'code_size' not in metrics_dict else metrics_dict['code_size']
    summary_dict['raw_lines'] = 0 if 'raw_lines' not in metrics_dict else metrics_dict['raw_lines']

def get_method_data(metrics_dict, summary_dict):
    method_count = metrics_dict['method_count']
    summary_dict['methods_total'] = method_count
    huge_cca_cyclomatic_complexity_ratio = 0.0
    if method_count > 0:
        huge_cca_cyclomatic_complexity_ratio=round(metrics_dict['huge_cca_cyclomatic_complexity'] / method_count * 100, 2)
    summary_dict['cyclomatic_complexity_total'] = metrics_dict['cyclomatic_complexity']
    summary_dict['cyclomatic_complexity_per_method'] = 0.0 if method_count <= 0 else round(
        metrics_dict['cyclomatic_complexity'] / method_count, 2)
    summary_dict['maximum_cyclomatic_complexity'] = metrics_dict['max_complexity']
    summary_dict['huge_cyclomatic_complexity_total'] = \
        metrics_dict['huge_cyclomatic_complexity']
    summary_dict['huge_cyclomatic_complexity_ratio'] = 0.0 if method_count <= 0 else round(
        metrics_dict['huge_cyclomatic_complexity'] / method_count * 100, 2)
    summary_dict['cca_cyclomatic_complexity_total'] = metrics_dict['cca_cyclomatic_complexity']
    summary_dict['cca_cyclomatic_complexity_per_method'] = 0.0 if method_count <= 0 else round(
        metrics_dict['cca_cyclomatic_complexity'] / method_count, 2)
    summary_dict['maximum_cca_cyclomatic_complexity'] = metrics_dict['max_cca_complexity']
    summary_dict['huge_cca_cyclomatic_complexity_total'] = \
        metrics_dict['huge_cca_cyclomatic_complexity']
    summary_dict['cyclomatic_complexity_adequacy'] = 100.0 if method_count <= 0 else round(
        100-huge_cca_cyclomatic_complexity_ratio,2)
    summary_dict['maximum_depth'] = metrics_dict['max_depth']
    summary_dict['huge_depth_total'] = metrics_dict['huge_depth']
    summary_dict['huge_depth_ratio'] = 0.0 if method_count <= 0 else round(
        metrics_dict['huge_depth'] / method_count * 100, 2)
    summary_dict['method_lines'] = metrics_dict['method_lines']
    summary_dict['lines_per_method'] = 0.0 if method_count <= 0 else round(
        metrics_dict['method_lines'] / method_count, 2)
    summary_dict['huge_method_total'] = metrics_dict['huge_method']
    summary_dict['huge_method_ratio'] = 0.0 if method_count <= 0 else round(
        metrics_dict['huge_method'] / method_count * 100, 2)

def get_file_data(metrics_dict, summary_dict):
    file_count = metrics_dict['file_count']
    code_size = 0 if 'code_size' not in metrics_dict else metrics_dict['code_size']
    summary_dict['files_total'] = file_count
    summary_dict['folders_total'] = metrics_dict['folder_total']
    summary_dict['lines_per_file'] = 0.0 if file_count <= 0 else round(code_size / file_count, 2)
    summary_dict['huge_headerfile_total'] = metrics_dict['huge_headerfile']
    summary_dict['huge_headerfile_ratio'] = 0.0 if file_count <= 0 else round(
        metrics_dict['huge_headerfile'] / file_count * 100, 2)
    summary_dict['huge_non_headerfile_total'] = metrics_dict['huge_non_headerfile']
    summary_dict['huge_non_headerfile_ratio'] = 0.0 if file_count <= 0 else  round(
        metrics_dict['huge_non_headerfile'] / file_count * 100, 2)
    summary_dict['huge_folder_total'] = metrics_dict['huge_folder_count']
    summary_dict['huge_folder_ratio'] = 0.0 if metrics_dict['folder_total'] <= 0 else round(
        metrics_dict['huge_folder_count'] / metrics_dict['folder_total'] * 100, 2)
    summary_dict['file_duplication_total'] = metrics_dict['duplicate_files']
    summary_dict['file_duplication_ratio'] = 0.0
    summary_dict['file_duplication_ratio'] = 0.0 if file_count <= 0 else round(
        (metrics_dict['duplicate_files'] / file_count) * 100, 2)
    summary_dict['non_hfile_duplication_total'] = metrics_dict['non_hfiles_duplicate_files']
    summary_dict['non_hfile_duplication_ratio'] = 0.0 if file_count <= 0 else round(
        (metrics_dict['non_hfiles_duplicate_files'] / file_count) * 100, 2)

def get_code_duplication_data(metrics_dict, summary_dict):
    code_size = 0 if 'code_size' not in metrics_dict else metrics_dict['code_size']
    code_duplication_ratio = 0.0 if code_size == 0 else (
        metrics_dict['duplicate_code'] / code_size) * 100
    summary_dict['code_duplication_total'] = metrics_dict['duplicate_code']
    summary_dict['code_duplication_ratio'] = round(code_duplication_ratio, 2)
    summary_dict['non_hfile_code_duplication_total'] = metrics_dict['non_hfiles_duplicate_code']
    non_hfile_code_dup_ratio = 0.0 if code_size == 0 else (
        metrics_dict['non_hfiles_duplicate_code'] / code_size) * 100
    summary_dict['non_hfile_code_duplication_ratio'] = round(non_hfile_code_dup_ratio, 2)

def get_zero_clearing_data(metrics_dict, summary_dict):
    code_size = 0 if 'code_size' not in metrics_dict else metrics_dict['code_size']
    summary_dict['unsafe_functions_total'] = metrics_dict['unsafe_func']
    summary_dict['unsafe_functions_kloc'] = 0.0 if code_size < 1000 else round(
        metrics_dict['unsafe_func'] / (code_size / 1000), 2)

    summary_dict['redundant_code_total'] = metrics_dict['redundant_code']
    summary_dict['redundant_code_kloc'] = 0.0 if code_size < 1000 else round(
        metrics_dict['redundant_code'] / (code_size / 1000), 2)

    summary_dict['warning_suppression_total'] = metrics_dict['warning_suppression']
    summary_dict['warning_suppression_kloc'] = 0.0 if code_size < 1000 else round(
        metrics_dict['warning_suppression'] / (code_size / 1000), 2)

def get_basic_data(config_data, summary_dict):
    summary_dict['metrics_threshold'] = config_data['metrics_threshold']
    summary_dict['language'] = sorted(config_data['language'])
    summary_dict['command_line'] = config_data['command_line']
    summary_dict['config_version'] = config_data['config_version']
    summary_dict['cmetrics_version'] = config_data['cmetrics_version']

def dict_to_xml(dict_data, key_name=None, value_name=None, indent=0):
    xml = ''
    for key, val in dict_data.items():
        if isinstance(val, dict):
            val = '\n' + dict_to_xml(val, indent=indent + 2) + '\n' + ' '*indent
        elif isinstance(val, list):
            val = '{}'.format(val).strip('[]').replace("'", '')
        elif isinstance(val, str):
            val = val.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        key = key.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        if key_name and value_name:
            xml += ' '*indent + '<{key}>{value}</{key}>\n'.format(key=key_name, value=key)
            xml += ' '*indent + '<{key}>{value}</{key}>\n'.format(key=value_name, value=val)
        else:
            xml += ' '*indent + '<{key}>{value}</{key}>\n'.format(key=key, value=val)
    return xml.rstrip('\n')

# Uses private implement to replace json.dumps for better performance(less time and memory)
def subdict_to_json(dict_data, indent=None):
    """
    indent: indention to format the dict_data, and +2 for next level indention
    """
    dict_dumps = ''
    if not isinstance(dict_data, dict):
        return dict_dumps
    if not indent or not isinstance(indent, int):
        indent = 0
    indent_str = indent * ' '

    for key, val in dict_data.items():
        dict_dumps += indent_str + '"{}": '.format(key).replace('\\', '/')
        dict_dumps += value_to_json(val, indent) + ',\n'
    return dict_dumps.rstrip(',\n')

def value_to_json(val, indent=None):
    if not indent or not isinstance(indent, int):
        indent = 0
    indent_str = indent * ' '
    next_indent = indent + 2
    dict_dumps = ''

    if isinstance(val, (list, tuple, set)):
        dict_dumps += list_to_json(list(val), indent)
    elif isinstance(val, dict):
        dict_dumps += '{\n'
        dict_dumps += subdict_to_json(val, next_indent)
        dict_dumps += '\n' + indent_str + '}'
    elif isinstance(val, str):
        dict_dumps += '"' + '{}'.format(val).replace('\\', '/') + '"'
    else:
        dict_dumps += '{}'.format(val)
    return dict_dumps

def list_to_json(list_data, indent=None):
    dict_dumps = ''
    if not list_data or not isinstance(list_data, list):
        return dict_dumps
    if not indent or not isinstance(indent, int):
        indent = 0
    indent_str = indent * ' '
    next_indent = indent + 2

    if isinstance(list_data[0], (list, tuple, set, dict)):
        dict_dumps += '[\n'
        for val in list_data:
            dict_dumps += indent_str + '  ' + value_to_json(val, next_indent) + ',\n'
        dict_dumps = dict_dumps.rstrip(',\n') + '\n' + indent_str + ']'
    else:
        list_fmt = '{}'.format(list_data)
        list_fmt = list_fmt.replace('\\\\', '/')
        list_fmt = list_fmt.replace("['", '["').replace("']", '"]')
        dict_dumps += list_fmt.replace("',", '",').replace(", '", ', "')

    return dict_dumps

def get_code_duplication_record(args_info, metrics_data, duplicate_digest, duplication_threshold):
    code_duplications = {}
    if 'code_duplication' in metrics_data:
        code_duplications = metrics_data['code_duplication']
    file_duplications = {}
    if 'file_duplication' in metrics_data:
        file_duplications = metrics_data['file_duplication']

    code_duplication_slices = get_duplicate_slices(
        code_duplications, duplicate_digest, duplication_threshold)
    if args_info.simplify_codedup_detail:
        remove_duplicate_file_slices(file_duplications, code_duplication_slices)
    merge_duplication_slices(code_duplication_slices)
    return code_duplication_slices

def get_duplicate_slices(code_duplications, duplicate_digest, duplication_threshold):
    code_duplication_slices = {}
    for file_path, slice_record in sorted(code_duplications.items()):
        slice_no = 0
        for slice_info in slice_record:
            slice_no += 1
            slice_digest = slice_info[2]
            if slice_digest not in duplicate_digest:
                continue
            # Only records the duplication slice information.
            if slice_digest not in code_duplication_slices:
                code_duplication_slices[slice_digest] = {}
            if file_path not in code_duplication_slices[slice_digest]:
                code_duplication_slices[slice_digest][file_path] = {}
            duplication_info = [slice_info[0], slice_info[1], duplication_threshold]
            code_duplication_slices[slice_digest][file_path][slice_no] = duplication_info
    return code_duplication_slices

def remove_duplicate_file_slices(file_duplications, code_duplication_slices):
    deleting_digests = []
    for slice_digest, duplicate_files in code_duplication_slices.items():
        if len(duplicate_files) <= 1:
            continue
        file_digest = None
        is_duplicate_file = True
        for file_path in duplicate_files:
            if file_digest and file_digest != file_duplications[file_path]:
                is_duplicate_file = False
                break
            file_digest = file_duplications[file_path]
        if is_duplicate_file:
            deleting_digests.append(slice_digest)
    for deleting_digest in deleting_digests:
        del code_duplication_slices[deleting_digest]

def noncontinuous_duplication_slice(merging_duplicate_slice, merged_duplicate_slice):
    if (not merged_duplicate_slice or
            len(merged_duplicate_slice) != len(merging_duplicate_slice)):
        return True

    for file_path, merging_duplication_infos in merging_duplicate_slice.items():
        if (not file_path in merged_duplicate_slice or
                len(merged_duplicate_slice[file_path]) != len(merging_duplication_infos)):
            return True
        merged_duplication_infos = merged_duplicate_slice[file_path]
        for slice_no in merging_duplication_infos.keys():
            if slice_no - 1 not in merged_duplication_infos:
                return True
    return False

def merge_duplication_slice(merging_duplicate_slice, merged_duplicate_slice):
    for file_path, merging_duplication_infos in merging_duplicate_slice.items():
        merged_duplication_infos = merged_duplicate_slice[file_path]
        for slice_no in merging_duplication_infos.keys():
            merged_duplication_infos[slice_no] = merged_duplication_infos[slice_no - 1]
            merged_duplication_infos[slice_no][1] = merging_duplication_infos[slice_no][1]
            merged_duplication_infos[slice_no][2] += 1
            del merged_duplication_infos[slice_no - 1]

def merge_duplication_slices(code_duplication_slices):
    merged_duplicate_slice = None
    merged_duplicate_digest = []
    for slice_digest, merging_duplicate_slice in code_duplication_slices.items():
        if noncontinuous_duplication_slice(merging_duplicate_slice, merged_duplicate_slice):
            merged_duplicate_slice = merging_duplicate_slice
            continue
        merged_duplicate_digest.append(slice_digest)
        merge_duplication_slice(merging_duplicate_slice, merged_duplicate_slice)

    for slice_digest in merged_duplicate_digest:
        del code_duplication_slices[slice_digest]

def get_duplication_code_counter(code_duplications):
    code_duplication_cnt = collections.Counter()
    for _, slice_record in code_duplications.items():
        for _, _, slice_digest in slice_record:
            code_duplication_cnt[slice_digest] += 1
    return code_duplication_cnt

def get_duplication_file_record(file_duplications):
    duplication_files = {}
    for file_path, file_digest in sorted(file_duplications.items()):
        if file_digest not in duplication_files:
            duplication_files[file_digest] = []
        duplication_files[file_digest].append(file_path)
    return duplication_files

def find_complex_method(method_metric, complex_method):
    max_depth_value = complex_method['max_depth_value']
    max_complexity_value = complex_method['max_complexity_value']
    method_depth_value = method_metric['max_depth']
    method_cc_value = method_metric['cyclomatic_complexity']
    max_cca_complexity_value = complex_method['max_cca_complexity_value']
    method_cca_cc_value = method_metric['cca_cyclomatic_complexity']

    if (method_depth_value > max_depth_value
            or (method_depth_value == max_depth_value
                and method_cc_value > max_complexity_value)):
        complex_method['max_depth_value'] = method_depth_value
        complex_method['max_depth_method'] = method_metric['method_name']

    if (method_cc_value > max_complexity_value
            or (method_cc_value == max_complexity_value
                and method_depth_value > max_depth_value)):
        complex_method['max_complexity_value'] = method_cc_value
        complex_method['max_complexity_method'] = method_metric['method_name']
    if (method_cca_cc_value > max_cca_complexity_value
            or (method_cca_cc_value == max_cca_complexity_value
                and method_depth_value > max_depth_value)):
        complex_method['max_cca_complexity_value'] = method_cca_cc_value
        complex_method['max_cca_complexity_method'] = method_metric['method_name']
