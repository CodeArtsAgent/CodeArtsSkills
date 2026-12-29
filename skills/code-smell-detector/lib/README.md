# What's the Cmetrics

Cmetrics: Code metrcis tool, it reports the following metrics by scanning the source codes.

Cmetrics is a code measurement tool that measures the various quality metrics mentioned below by scanning source code.

**Cmetrics needs more than Python version 3.6, please reference "How to install python".**

Using Cmetrics requires installing python version 3.6 or higher; for installation, see "How to install python".

**We can use the command 'python cmetrics.py -h' to get the parameters description of Cmetrics.**

The value of 'exclude' is a regular expression, it should be surrounded by quotation marks for the complex expression,
like: -e "/(test|opensource)/".   ---"/" will be specially processed for windows path separative sign, if use "\\" path separative sign, it need be written "\\\\".
**Caution: characters with the same as meta character need to be transferred meaning.**

The 'exclude' parameter is a regular expression; if it is a complex expression, it needs to be surrounded by "".
For example: -e "/(test|opensource)/"    --- In a Windows environment, "/" will be converted to the path separator under Windows; therefore, to be compatible with both Linux and Windows, it is recommended to use "/". If "\\" is used, it needs to be escaped as "\\\\".
**Note: ordinary characters that are the same as regular expression metacharacters need to be escaped, for example . needs to be written as \\.**

Examples of command usage:
python cmetrics.py -fp product/code/source -ft xml -o result.xml -p 4 -d all

Output results sample for "python cmetrics.py -fp tests\clike\data":
```
[*] Code Size: 6363
[*] Raw Lines: 11356
[*] Methods Total: 37
[*] Cyclomatic Complexity Total: 537
[*] Cyclomatic Complexity per Method: 14.51
[*] Maximum Cyclomatic Complexity: 227
[*] Huge Cyclomatic Complexity Total: 2
[*] Huge Cyclomatic Complexity Ratio: 5.41%
[*] Maximum Depth: 10
[*] Huge Depth Total: 2
[*] Huge Depth Ratio: 5.41%
[*] Method Lines: 1987
[*] Lines per Method: 53.7
[*] Huge Method Total: 5
[*] Huge Method Ratio: 13.51%
[*] Files Total: 6
[*] Folders Total: 3
[*] Lines per File: 1060.5
[*] Huge Headerfile Total: 0
[*] Huge Headerfile Ratio: 0.0%
[*] Huge non-headerfile Total: 1
[*] Huge non-headerfile Ratio: 16.67%
[*] Huge Folder Total: 0
[*] Huge Folder Ratio: 0.0%
[*] File Duplication Total: 5
[*] File Duplication Ratio: 83.33%
[*] File Duplication Total(non-headerfiles): 5
[*] File Duplication Ratio(non-headerfiles): 83.33%
[*] Code Duplication Total: 292
[*] Code Duplication Ratio: 4.59%
[*] Code Duplication Total(non-headerfiles): 292
[*] Code Duplication Ratio(non-headerfiles): 4.59%
[*] Unsafe Functions Total: 31
[*] Unsafe Functions Ratio: 4.87/KLOC
[*] Redundant Code Total: 8
[*] Redundant Code Ratio: 1.26/KLOC
[*] Warning Suppression Total: 9
[*] Warning Suppression Ratio: 1.41/KLOC
[*] Huge Folder Threshold: 50
[*] Huge Headerfile Threshold: 500
[*] Huge non-headerfile Threshold: 2000
[*] Huge Method Threshold: 50
[*] Huge Cyclomatic Complexity Threshold: 20
[*] Code Duplication Threshold: 10
[*] Language: clike
[*] Command Line: cmetrics.py -fp tests\clike\data -o summary_result.txt
[*] Configuration Version: 2.1.3
[*] Cmetrics Version: 2.0.0
```

# 1. Code Size

## 1.1 Cmetrics Version

  \>= 0.9.9

## 1.2 Algorithm

  Read the file contents and split lines by '\n'.
  Remove all comments from the result.
  Remove all empty and blank lines from the result.
  Code size is the count of all NBNC lines.

  Code size is the total number of all NBNC (non-blank non-comment) lines.

## 1.3 Notes

  Code size also contains the lines in #if 0 which should not present.

  Code size also counts the code lines commented out by #if 0, which differs from the CCT tool.

# 2. Cyclomatic Complexity per Method

## 2.1 Cmetrics Version

  \>= 0.9.9

## 2.2 Algorithm

  Read the file contents and split lines by '\n'.
  Remove all comments from the result.
  Remove all empty and blank lines from the result.
  Find out the all method define, calculate the count of cyclomatic complexity and method in each file.
  Sum the total of cyclomatic complexity and method for all files.
  Calculate average cyclomatic complexity using (total of all cyclomatic complexity)/(total of methods)

  Calculate the cyclomatic complexity of all functions and sum them as the numerator, with the total number of functions as the denominator, and calculate their average ratio to obtain the average cyclomatic complexity per method.

## 2.3 Notes

  The wrong methods may be found for some unknown or unexpected exception scenarios.

  Due to the various complex ways code is written, in unknown scenarios too many or too few functions may be found, resulting in calculation errors. When this situation is found, the algorithm can be corrected to avoid it.

# 3. Lines per File

## 3.1 Cmetrics Version

  \>= 0.9.9

## 3.2 Algorithm

  Count the number of files with an extension described in 'file_extensions' list in huawei.json.
  Calculate the average lines per file using (code size)/(file count).

  The numerator is Code size and the denominator is the number of files; calculate their ratio to obtain the average NBNC code lines per file.
  The file types participating in the calculation must be all file types defined by the "file_extensions" (file extension) field in the huawei.json configuration file.
  Currently only source files of the c/c++/java languages are supported.

## 3.3 Notes

  Cmetrics will calculate incorrectly the non-c/c++/java files with the fake extension.

  If the extension of a non-C/c++/java file happens to be of the c/c++/java file extension type, the calculation result will be biased.

# 4. Lines per Method

## 4.1 Cmetrics Version

  \>= 0.9.9

## 4.2 Algorithm

  Calculate the code size of all methods, and sum the total method count for all files.
  Calculate the lines per method using (code size of all methods)/(total of methods).

  The sum of the NBNC lines of all methods is the numerator and the total number of methods is the denominator; calculate their ratio to obtain the average NBNC lines per method.
  The NBNC lines of a method do not include the method name definition line, but start from the NBNC lines after '{'.

## 4.3 Notes

  Code size of all methods only include the NBNC lines of the methods. it doesn't contain global statements(#include, #define and the statements end with ';').

  The NBNC lines of a method only include the NBNC lines inside the method, and do not include global NBNC lines outside the method.

# 5. File Duplication

## 5.1 Cmetrics Version

  \>= 0.9.9

## 5.2 Algorithm

  Generate a md5 of all relevant files and return a md5 digest list of the files.
  More storage memory is saved by using md5 than sha256.
  Iterate over the list, create a dictionary indexed by the digests and increment the entries by one each time.
  Create a file collision list that contains digests with >= 2 occurrences i.e. where a collision has been found.
  Iterate over the collision list and sum the values(all file collision count).
  Calculate the duplicate file percentage using (all file collision count)/(file count)*100

  Calculate the md5 value of all files; if the md5 values are the same, they are considered duplicate files.
  The total number of duplicate files is the numerator and the total number of files is the denominator; calculate their percentage to obtain the duplicate file ratio.
  For example, if there are 100 files in total and 2 of them are duplicates, the duplicate file ratio is 2%; if 10 files are duplicates of each other, the duplicate file ratio is 10%.

## 5.3 Notes

  The 'File Duplication' calculate the count of the duplicate not redundant files, so the collision count includes the original and duplicate files.

  "File Duplication" calculates the duplicate files, not the redundant files. For example, if 2 files are duplicates, the duplicate files are 2, not 1.

# 6. Code Duplication

## 6.1 Cmetrics Version

  \>= 0.9.9

## 6.2 Algorithm

  Read the file contents and split lines by '\n'.
  Remove all comments from the result.
  Remove all empty and blank lines from the result.
  Remove all all redundant white spaces from every line.
  Split the file into overlapping slices of 10 lines.
  Generate a md5 digest for each slice, record the start line and end line of the slice.
  Create a dictionary with the start line as an index and digest as a value.
  Create a dictionary with the digest as an index incrementing by one each time for all files.
  Iterate the all slice and calculate the duplicate lines if the value >=2 in digest dictionary.
  If it is a independent duplicate slice, the duplicate lines count is 10.
  If it is a continuous duplicate slice, increment the duplicate lines count i.e. +1.
  Count the total duplicate lines for all slices of all files.
  Calculate the duplicate code percentage using (total duplicate lines)/(code size)*100.

  Calculating duplicate code is very time- and resource-consuming; to simplify the calculation, we slice the file content into overlapping slices of 10 lines and calculate the md5 value of each slice.
  Finally, compare whether all slices of all files are the same; if they are the same, they are considered duplicate code.
  The content of a 10-line slice only contains NBNC lines, excluding blank lines, comment lines, all-blank lines, redundant whitespace, and other code lines.
  The number of duplicate code lines for one duplicate slice is 10; if two consecutive slices are duplicates, the number of duplicate code lines is 11, and so on, finally obtaining the number of duplicate code lines for each file.
  The sum of all duplicate code lines of all files is the numerator and code size is the denominator; calculate their percentage to obtain the duplicate code ratio.

## 6.3 Notes

  The 'Code Duplication' calculate the duplicate not redundant lines, so the duplicate lines includes the original and copy lines.

  Code duplication calculates duplication rather than redundancy; for example, if two code segments are duplicates and each segment is 20 lines, the number of duplicate code lines is 2*20=40, not 20.

# 7. Unsafe Functions

## 7.1 Cmetrics Version

  \>= 0.9.9

## 7.2 Algorithm

  Read the file contents and split lines by '\n'.
  Remove all comments from the result.
  Remove all empty and blank lines from the result.
  Construct a regular expression of all unsafe functions found within huawei.json.
  Match the regular expression with case-insensitive for every line of all files.
  Count the total matches.

  Match whether unsafe functions exist in NBNC code lines through a regular expression (case-insensitive); the list of unsafe functions is predefined in the "unsafe_funcs" configuration file item of huawei.json.
  Then count the number of matches.
  If a string in a multi-line string happens to be the same as an unsafe function, or even a macro definition or variable name is the same as an unsafe function name, then this string will be mistakenly considered an unsafe function.
  Therefore, code should avoid using strings, macro definitions, or variables with the same name as unsafe functions.

## 7.3 Notes

  It is always considered bad if a unsafe method is called, declared, macro-defined, used as a method pointer or even in a string.

  If an unsafe function is called, declared, macro-defined, used as a function pointer, or appears in a multi-line string, it will be considered as using an unsafe function.
  Java code does not count unsafe functions.

# 8. Redundant Code

## 8.1 Cmetrics Version

  \>= 0.9.9

## 8.2 Algorithm

  Read the file contents and split lines by '\n'.
  Remove all empty and blank lines from the result.
  Count the occurrences of #if 0 and the code in the comment within a file.
  The regular expression of the code in the comment is defined in metrics/redundantcode.py.

  Find all #if 0 code and code in comments through a regular expression, and record the number of matches.
  If the following expressions appear in comments, they are considered redundant code:
  return;
  return ......;
  };
  }......;
  =......;
  ......(......);
  ......[......];
  if/else/else if/for/while/switch/case/catch/finally/try/default and other expressions

## 8.3 Notes

  For good performance, it does not check whether #if 0 contains the actual codes.

  For performance reasons, we do not analyze whether #if 0 actually contains code.

# 9. Warning Suppression

## 9.1 Cmetrics Version

  \>= 0.9.9

## 9.2 Algorithm

  Read the file contents and split lines by '\n'.
  Remove all empty and blank lines from the result.
  Count the occurrences the warning suppression declarations for pclint/coverity/compiler.
  The regular expression of the code in the comment is defined in metrics/warningsuppression.py.

  Match warning suppression declarations in code through a regular expression, and record the number of matches.
  If the following expressions appear in code, they are considered warning suppression declarations:
  // lint ......
  /\* lint ......
  // coverity [......]
  /\* coverity [......]
  \#pragma ... diagnostic ignored
  \#pragma ... diagnostic warning
  \#pragma warning(disable)
  @......SuppressWarnings

# 10. Other Basic Data

## 10.1 Cyclomatic Complexity Total

  The total of cyclomatic complexity of all methods in all files.

  The total cyclomatic complexity is the sum of the cyclomatic complexity of all methods.

## 10.2 Methods Total

  The total of methods in all files.

  The sum of all methods in all files.

  **The 'methods' contains the methods and functions, it's just a generic output name.**

  Here, 'method' is a generic term that includes C language functions as well as methods of object-oriented languages.

## 10.3 Files Total

  The total of files checked.

  The total number of all files checked.

## 10.4 Raw lines
  The raw lines in all files.

  The physical lines of all files checked.
  Physical lines are the actual text lines of a file.

## 10.5 Huge metrics
  Huge metrics contain huge headerfile, huge non-headerfile, huge folder, huge method, huge cyclomatic complexity, huge_depth.
  The thresholds are defined in configs/huawei.json.

  Huge metrics include huge header files, huge source files, huge folders, huge methods, huge cyclomatic complexity, and huge method depth; their thresholds are defined in the configs/huawei.json file.

# 11. Detailed Locator Data

  Cmetrics will output detailed locator data using -d/--detail parameter.
  The detailed data contains the file name and line number of redundant code/unsafe functions/code duplicate,
  duplicate files list, method metrics(method name, start line number, end line number, cyclomatic_complexity,
  valid_loc, NBNC_loc, max_depth), file code size list(contains NBNC/physical/duplicate code size of all files).
  **Important: In order to use less storage space, duplicate code details do not contain duplicate code information generated by duplicate files.**

  Cmetrics supports using the -d or --detail parameter to output detailed localization data.
  The detailed localization information includes file names and line numbers as well as data type (redundant code, unsafe functions, duplicate code, duplicate files, method data, file size, etc.) information.
  Method data includes method name, start line, end line, cyclomatic complexity, NBNC lines, and maximum depth.
  File size includes NBNC lines, physical lines, and duplicate code lines.
  **To save storage space, the detailed information of duplicate code lines does not include the duplication information produced by two exactly duplicate files.**

# 12. How to install python.

# 12.1 install python for windows
  Enter the official website of downloading python:
  https://www.python.org/downloads
  Select the windows from:
  ```
  Looking for Python with a different OS? Python for Windows, Linux/UNIX, Mac OS X, Other
  ```
  Seletc a release, for example "Python 3.7.0 - 2018-06-27".

  Select "Download Windows x86 executable installer" for x86 windows.

  Doesn't select amd or embeddable for x86 windows desktop.

  Save the python-3.7.0.exe and run it to install.

  Select "Customize Installation", "Install launcher for all users (recommended)" and "Add Python 3.7 to PATH" when installation.

  Go to the official python download website https://www.python.org/downloads,
  select windows from the "Looking for Python with a different OS? Python for Windows, Linux/UNIX, Mac OS X, Other" link,
  select an installation version, for example "Python 3.7.0 - 2018-06-27",
  for x86 windows systems, select and download "Download Windows x86 executable installer"; do not select the amd or embeddable installation package.
  Then save the installation package python-3.7.0.exe and run this installer.
  During installation, it is recommended to select the three options "Customize Installation", "Install launcher for all users (recommended)" and "Add Python 3.7 to PATH".

# 12.2 install python for linux
  Enter the official website of downloading python:
  https://www.python.org/downloads
  Select the Linux/UNIX from:
  ```
  Looking for Python with a different OS? Python for Windows, Linux/UNIX, Mac OS X, Other
  ```
  Seletc a release, for example "Python 3.7.0 - 2018-06-27"

  Select "Python 3.7.0 - 2018-06-27" and "Download Gzipped source tarball" to download "Python-3.7.0.tgz".

  Save "Python-3.7.0.tgz" and excute the following commands.

  tar -zxvf Python-3.7.0.tgz
  cd python-3.7.0
  ./configure --prefix=/usr/local/python3
  make && make install
  ln -s /usr/local/python3/bin/python3 /usr/bin/python
  ln -s /usr/local/python3/bin/pip3 /usr/bin/pip

  Go to the official python download website https://www.python.org/downloads,
  select Linux/UNIX from the "Looking for Python with a different OS? Python for Windows, Linux/UNIX, Mac OS X, Other" link,
  select an installation version, for example "Python 3.7.0 - 2018-06-27",
  select "Download Gzipped source tarball" under "Python 3.7.0 - 2018-06-27" to download "Python-3.7.0.tgz",
  then execute the following commands:
  tar -zxvf Python-3.7.0.tgz
  cd python-3.7.0
  ./configure --prefix=/usr/local/python3
  make && make install
  ln -s /usr/local/python3/bin/python3 /usr/bin/python
  ln -s /usr/local/python3/bin/pip3 /usr/bin/pip

# 13. FAQ

# 13.1 How to ignore some folders or files
  Use -e parameter to filter the folders or files that you don't want to scan.
  Example: only scan c/c++ files.
  python.exe cmetrics.py -fp=. -e "\\.java"
  Caution: the value of -e parameter is a regular expression Enclosed in quotation marks.

  Use the -e parameter to filter out folders or files that do not need to be checked.
  For example: the following command line only checks c/c++ files:
  python.exe cmetrics.py -fp=. -e "\\.java"
  The following command line does not check test- and llt-related directories and files:
  python.exe cmetrics.py -fp=. -e "(test|llt)"
  Note:
    1) The -e parameter value is a regular expression enclosed in quotation marks, and regular expression metacharacters need to be escaped.
    2) **To filter directories or files, you do not need to write the full path; you only need to write the characteristic string to filter by; as long as it matches the characteristic string, the filtering purpose is achieved.**

# 13.2 How to scan separately c/c++ or java files
  Use -l parameter to specify the language.
  Example: only scan c/c++ like files.
  python.exe cmetrics.py -fp=. -l clike

  Use the -l parameter to specify the scanning language; currently two types, clike and java, are supported.

# 13.3 How to scan a new file type
  Add the extension type in 'file_extensions' in huawei.json for a existing language.
  Add the any language name and extension type in 'file_extensions' in huawei.json for new file types.
  It only support to measure LOC, duplicate codes and files for new language.

  Open the huawei.json file, and under 'file_extensions' add new type files for an existing language or add a new language and its extension types.
  Note: adding a new language only supports counting code lines and calculating duplicate code and files, and because it is an unknown language, the measurement result cannot be guaranteed to be 100% accurate. It is recommended to add it at the end, and do not forget that a ',' is needed in front of the newly added file type for separation.

# 13.4 Meaning of file size
  File size has 3 value, like: 107, 351, 51
  107 is NBNC lines, 351 is physical lines, 51 is duplicate lines.

  File size contains 3 values, for example 107, 351, 51
  The first value 107 is NBNC lines, the second value 351 is physical lines, and the third value 51 is duplicate code lines.

# 13.5 What's the redundant codes
  The redundant codes contain #if 0...#endif and the codes in // and /\*\*/ comments.
  Cmetrics will find the rough codes (not exact or all) in // and /\*\*/ comments, include:
  return;
  return ......;
  };
  }......;
  =......;
  ......(......);
  ......[......];
  if/} else {/} else if/for/while/switch/case/catch/finally/try/default.

  Redundant code includes the number of #if 0 and the code commented out with // and /\*\*/. The commented-out code is only approximate, not exact or all of the commented-out code.
  To reduce false positives, commented code only matches the above several cases, and each comment counts redundant code at most once.
  If it is a block comment, it is recommended to follow the format required by the following programming specification:
  /\*\*
   \*
   \*
   \*
   \*/
  If it is a programming example, please add an Example: comment, for example:
  /\*\*
   \* Example:
   \*
   \*/
   **Do not put code in comments, do not use code to comment out code**
  If false positives exist, they can be ignored or solved by adjusting the comment format; for typical scenarios, the algorithm can also be optimized to avoid them.
  For different languages, different ways can be used to avoid false positives of redundant code; for example, python and go can use an extra @ or # as a prefix, while lua can use an extra @ or - as a prefix, and for languages that support /\*\*/ comments, \* can be used as a prefix.

# 13.6 About unsafe function
  For C/C++ codes, the occurrence of unsafe functions is not allowed, and the Java codes haven't unsafe functions. However, it is also recommended that you don't use strings with the same name as unsafe functions.

  For C/C++ code, the appearance of unsafe function wording is not allowed; Java code has no unsafe functions. In any case, we also do not recommend using strings with the same name as unsafe functions.

# 13.7 How to use -p parameter
  Use -p parameter to specify the process number, default is cpu core number - 1. Typically, the value is less than the number of CPUs in the system.

  Use the -p parameter to specify how many processes to use to run the script; the default is the number of physical CPU cores of the system minus 1. Usually, this value should be less than the number of CPU (physical cores) of the system; otherwise, it will actually affect execution efficiency.

# 13.8 How to use --followlinks parameter
  Use --followlinks parameter to specify Whether to check soft link files, default is false.
  Use the --followlinks parameter to specify whether to check linked files or directories; by default they are not checked.

# 13.9 Which files belong to the header file
  The header file extensions contain '.h', '.hh', '.hpp', '.hxx', '.h++', '.inc', '.inl'.

  Header file extensions include '.h', '.hh', '.hpp', '.hxx', '.h++', '.inc', '.inl'.

# 13.10 Why MemoryErr occurs
  Memory errors occur if there is too much code to measure and not enough physical memory.

  If there is too much code to measure and not enough physical memory, a memory error will occur. In this case, it is recommended to reduce the code to be measured or increase the system memory.
  The memory required by the measurement tool is closely related to information such as the number of files, the amount of code, and the number of methods. **Through actual measurement, about 2G of memory is required for every ten million lines of code.**

# 13.11 Why is the data in the measurement report incomplete or incorrect，or occurs data index exception
  A large number of CPU and memory may be occupied during tool measurement, the Linux operating system may kill the busy tool processes. As a result, report data may be incomplete or incorrect, or data index exceptions may occur.

  During tool measurement, a large amount of memory and CPU may be occupied, which will cause the Linux operating system to actively kill the busy CMetrics process, resulting in incomplete or incorrect measurement report data, or even data index exceptions.
  To avoid this situation, it is recommended to reduce the code to be measured or increase the system memory.

# 13.12 Why Cyclomatic Complexity algorithms are inconsistent with theoretical standards
  The theoretical standard algorithm needs to draw a control flow diagram and then use the calculation formula to calculate the control flow diagram.
  For complex programs, it is difficult to ensure that everyone can draw their control flow diagram accurately, and it is difficult to calculate cyclomatic complexity intuitively and quickly.

  The theoretical standard algorithm requires drawing a control flow graph and then using the calculation formula to calculate it. For complex programs, making sure everyone can accurately draw their control flow graph is still relatively difficult, and it is not possible to calculate cyclomatic complexity intuitively and quickly.
  Therefore, CMetrics adopts a simple method that is intuitive and convenient and that everyone can manually calculate and compare, namely counting the number of control conditions, which includes the number of if, else if, else, for, while, case, ? expressions, &&, ||, etc.; the result of adding +1 on this basis is the cyclomatic complexity count of the method.
  This calculation method is also consistent with the calculation method of the SourceMonitor tool used earlier by Huawei. Other tools in the industry may not count the number of else, which is the most important difference. By comparison, counting the number of else is more reasonable, that is, whether else exists or not, the code complexity still differs slightly.
