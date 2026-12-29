---
name: obsidian-search
description: Access the local knowledge base through the Obsidian CLI, supporting operations such as searching, reading files, and listing files.
---
# Obsidian Knowledge Base Query Skill

## Description
Query the local knowledge base through the Obsidian CLI, supporting operations such as searching, reading files, and listing files.

## Trigger Conditions
- The user asks about Obsidian note content
- Specific information in the knowledge base needs to be searched
- Files in the Obsidian Vault need to be read or listed
- Keywords: obsidian, note, knowledge base, vault, search notes

## Usage

### Basic Command Format
```bash
obsidian <command> [options]
```

### Common Commands

#### 1. Search Notes
```bash
# Basic search
obsidian search query="<keyword>"

# Search with context
obsidian search:context query="<keyword>"

# Limit the number of results
obsidian search query="<keyword>" limit=10

# Search within a specified folder
obsidian search query="<keyword>" path="<folder/path>"
```

#### 2. Read File Content
```bash
# Read by path
obsidian read path="<file/path.md>"

# Read by file name
obsidian read file="<filename>"
```

#### 3. List Files
```bash
# List all files
obsidian files

# Filter by folder
obsidian files folder="<folder/path>"

# Filter by extension
obsidian files ext="md"

# Return the total number of files
obsidian files total
```

#### 4. List Folders
```bash
obsidian folders
obsidian folders folder="<parent/path>"
obsidian folders total
```

#### 5. Get File Information
```bash
obsidian file path="<file/path.md>"
obsidian file file="<filename>"
```

#### 6. Other Useful Commands
```bash
# View tags
obsidian tags

# View tasks
obsidian tasks

# View to-do items
obsidian tasks todo

# Get Vault information
obsidian vault
```

## Python Script Usage

```python
from scripts.obsidian_search import search, read_file, list_files

# Search notes
results = search("Change Review Checklist", limit=10)
print(results)

# Read a file
content = read_file("IPDProjectService/ai-map/00-system-overview/change-review-checklist.md")
print(content)

# List files
files = list_files(folder="IPDProjectService/design-document", ext="md")
print(files)
```

## Command Line Usage

```bash
# Search
python .skills/obsidian-search/scripts/obsidian_search.py search "Change Review Checklist" --limit 10

# Read
python .skills/obsidian-search/scripts/obsidian_search.py read "path/to/file.md"

# List files
python .skills/obsidian-search/scripts/obsidian_search.py files --folder IPDProjectService --ext md
```

## Execution Flow

1. **Receive the query request** - Parse the user's search intent
2. **Choose the appropriate command** - Select commands such as search/read/files based on the requirement
3. **Execute the CLI command** - Execute the obsidian command using Python subprocess
4. **Process the results** - Parse and format the output results
5. **Return to the user** - Provide clear, structured results

## Notes

- The Obsidian desktop application must be running
- The CLI connects to the currently active Vault by default
- It is recommended to use accurate keywords when searching
- File paths are case-sensitive
- Chinese search may need to consider encoding issues

## Examples

### Example 1: Search for a specific topic
```bash
obsidian search query="Change Review Checklist"
```

### Example 2: Read a specific document
```bash
obsidian read path="IPDProjectService/ai-map/00-system-overview/change-review-checklist.md"
```

### Example 3: List project documents
```bash
obsidian files folder="IPDProjectService/design-document"
```

## Error Handling

- If "No matches found" is returned, try broader search terms
- If the CLI is unavailable, check whether obsidian-cli is installed
- If there is an encoding problem, try using the read command to read the file directly
