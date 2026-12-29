# Testing the Obsidian Query Script

## Running the Tests

```bash
# Test the search function
python .skills/obsidian-search/scripts/obsidian_search.py search "Change Review Checklist" --limit 5

# Test the read function
python .skills/obsidian-search/scripts/obsidian_search.py read "IPDProjectService/ai-map/00-system-overview/change-review-checklist.md" | head -20

# Test file listing
python .skills/obsidian-search/scripts/obsidian_search.py files --ext md --total

# Test Vault information
python .skills/obsidian-search/scripts/obsidian_search.py vault
```

## Python Code Tests

```python
# test_obsidian_search.py
from scripts.obsidian_search import (
    search,
    read_file,
    list_files,
    get_vault_info
)

def test_search():
    """Test the search function"""
    results = search("Change Review Checklist", limit=5)
    assert len(results) > 0, "Search results should not be empty"
    print(f"✓ Search test passed, found {len(results.split(chr(10)))} results")

def test_read_file():
    """Test reading a file"""
    content = read_file("IPDProjectService/ai-map/00-system-overview/change-review-checklist.md")
    assert len(content) > 0, "File content should not be empty"
    assert "# Change Review Checklist" in content, "The file should contain the heading"
    print("✓ Read file test passed")

def test_list_files():
    """Test listing files"""
    total = list_files(total=True)
    assert total.isdigit(), "The total number of files should be a number"
    print(f"✓ File list test passed, {total} files in total")

def test_vault_info():
    """Test Vault information"""
    info = get_vault_info()
    assert len(info) > 0, "Vault information should not be empty"
    print("✓ Vault information test passed")

if __name__ == "__main__":
    test_search()
    test_read_file()
    test_list_files()
    test_vault_info()
    print("\n✅ All tests passed!")
```
