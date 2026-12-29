To add support for a new language, create a folder for that language under this directory, for example `go`.
At the same time, add the file extension description for that language under the `file_extensions` node in the `configs/huawei.json` file. The language name must match the name of the newly added folder.
For implementing the code metrics for the new language, refer to the implementation of `cjava`.
