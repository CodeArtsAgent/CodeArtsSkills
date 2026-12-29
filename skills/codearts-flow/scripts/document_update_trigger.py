#!/usr/bin/env python3
# Public edition: local identifiers, paths or packaging details adapted for distribution.
"""
Document update trigger
Triggers document updates based on requirement changes or DTS issue fixes
"""

import json
from datetime import datetime
from pathlib import Path


class DocumentUpdateTrigger:
    def __init__(self, product_doc_path: str, architecture_doc_path: str):
        self.product_doc_path = Path(product_doc_path)
        self.architecture_doc_path = Path(architecture_doc_path)
        self.product_changelog_path = (
            Path(product_doc_path).parent / "PRODUCT_CHANGELOG.md"
        )
        self.architecture_changelog_path = (
            Path(architecture_doc_path).parent / "ARCHITECTURE_CHANGELOG.md"
        )

    def trigger_from_requirement_change(self, requirement_info: dict):
        """
        Trigger document updates from a requirement change
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        # Update the product document
        self._update_product_doc(requirement_info)

        # Update the product changelog
        self._update_product_changelog(requirement_info, now)

        # Prompt to update the architecture document (if needed)
        if requirement_info.get("need_architecture_update"):
            self._update_architecture_doc(requirement_info)
            self._update_architecture_changelog(requirement_info, now)

        return {
            "product_doc_updated": True,
            "product_changelog_updated": True,
            "architecture_doc_updated": requirement_info.get(
                "need_architecture_update", False
            ),
            "architecture_changelog_updated": requirement_info.get(
                "need_architecture_update", False
            ),
        }

    def trigger_from_dts_fix(self, dts_info: dict):
        """
        Trigger document updates from a DTS issue fix
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        # Update the product document (issue impact section)
        self._update_product_doc_for_dts(dts_info)

        # Update the architecture document (fix approach section)
        self._update_architecture_doc_for_dts(dts_info)

        # Update the changelogs
        self._update_product_changelog_for_dts(dts_info, now)
        self._update_architecture_changelog_for_dts(dts_info, now)

        return {
            "product_doc_updated": True,
            "architecture_doc_updated": True,
            "product_changelog_updated": True,
            "architecture_changelog_updated": True,
        }

    def _update_product_doc(self, requirement_info: dict):
        """Update the product document"""
        if not self.product_doc_path.exists():
            return

        content = self.product_doc_path.read_text()

        # Add a new scenario
        new_scenario = requirement_info.get("new_scenario")
        if new_scenario:
            scenario_section = self._find_scenario_section(content)
            if scenario_section:
                new_content = f"""
#### Scenario {self._get_next_scenario_number(content)}: {new_scenario["name"]}

**Preconditions**:
- {new_scenario["given"]}

**User actions**:
- {new_scenario["when"]}

**Expected results**:
- {new_scenario["then"]}

"""
                content = content.replace(
                    scenario_section, scenario_section + new_content
                )

        # Update the feature list
        new_feature = requirement_info.get("new_feature")
        if new_feature:
            feature_table = self._find_feature_table(content)
            if feature_table:
                new_row = f"| {new_feature['name']} | {new_feature['description']} | {new_feature['priority']} |\n"
                content = content.replace(feature_table, feature_table + new_row)

        self.product_doc_path.write_text(content)

    def _update_product_doc_for_dts(self, dts_info: dict):
        """Update the product document (DTS issue impact)"""
        if not self.product_doc_path.exists():
            return

        content = self.product_doc_path.read_text()

        # Add an issue impact record
        problem_section = self._find_problem_section(content)
        if problem_section:
            new_row = f"| {dts_info['dts_no']} | {dts_info['affected_scenario']} | {dts_info['severity']} | {dts_info['solution']} |\n"
            content = content.replace(problem_section, problem_section + new_row)

        self.product_doc_path.write_text(content)

    def _update_architecture_doc(self, requirement_info: dict):
        """Update the architecture document"""
        if not self.architecture_doc_path.exists():
            return

        content = self.architecture_doc_path.read_text()

        # Add a new module
        new_module = requirement_info.get("new_module")
        if new_module:
            module_table = self._find_module_table(content)
            if module_table:
                new_row = f"| {new_module['name']} | {new_module['description']} | {new_module['tech_stack']} | {new_module['dependencies']} |\n"
                content = content.replace(module_table, module_table + new_row)

        self.architecture_doc_path.write_text(content)

    def _update_architecture_doc_for_dts(self, dts_info: dict):
        """Update the architecture document (DTS fix approach)"""
        if not self.architecture_doc_path.exists():
            return

        content = self.architecture_doc_path.read_text()

        # Add a fix approach record
        fix_section = self._find_fix_section(content)
        if fix_section:
            new_row = f"| {dts_info['dts_no']} | {dts_info['problem']} | {dts_info['solution']} | {dts_info['affected_modules']} | {dts_info['verification']} |\n"
            content = content.replace(fix_section, fix_section + new_row)

        self.architecture_doc_path.write_text(content)

    def _update_product_changelog(self, requirement_info: dict, timestamp: str):
        """Update the product changelog"""
        self._ensure_changelog_exists(self.product_changelog_path, "Product document changelog")

        content = self.product_changelog_path.read_text()
        new_entry = f"""
## [{timestamp}] Requirement change

### Requirement ticket
{requirement_info.get("requirement_no", "N/A")}

### Change content
{requirement_info.get("change_description", "N/A")}

### Impact scope
{requirement_info.get("affected_scope", "N/A")}

"""
        content = content + new_entry
        self.product_changelog_path.write_text(content)

    def _update_product_changelog_for_dts(self, dts_info: dict, timestamp: str):
        """Update the product changelog (DTS)"""
        self._ensure_changelog_exists(self.product_changelog_path, "Product document changelog")

        content = self.product_changelog_path.read_text()
        new_entry = f"""
## [{timestamp}] DTS issue fix

### DTS ticket
{dts_info.get("dts_no", "N/A")}

### Issue description
{dts_info.get("problem", "N/A")}

### Affected scenarios
{dts_info.get("affected_scenario", "N/A")}

### Solution
{dts_info.get("solution", "N/A")}

"""
        content = content + new_entry
        self.product_changelog_path.write_text(content)

    def _update_architecture_changelog(self, requirement_info: dict, timestamp: str):
        """Update the architecture changelog"""
        self._ensure_changelog_exists(
            self.architecture_changelog_path, "Architecture document changelog"
        )

        content = self.architecture_changelog_path.read_text()
        new_entry = f"""
## [{timestamp}] Requirement change

### Requirement ticket
{requirement_info.get("requirement_no", "N/A")}

### Change content
{requirement_info.get("change_description", "N/A")}

### Affected modules
{requirement_info.get("affected_modules", "N/A")}

"""
        content = content + new_entry
        self.architecture_changelog_path.write_text(content)

    def _update_architecture_changelog_for_dts(self, dts_info: dict, timestamp: str):
        """Update the architecture changelog (DTS)"""
        self._ensure_changelog_exists(
            self.architecture_changelog_path, "Architecture document changelog"
        )

        content = self.architecture_changelog_path.read_text()
        new_entry = f"""
## [{timestamp}] DTS issue fix

### DTS ticket
{dts_info.get("dts_no", "N/A")}

### Issue description
{dts_info.get("problem", "N/A")}

### Fix approach
{dts_info.get("solution", "N/A")}

### Affected modules
{dts_info.get("affected_modules", "N/A")}

"""
        content = content + new_entry
        self.architecture_changelog_path.write_text(content)

    def _ensure_changelog_exists(self, changelog_path: Path, title: str):
        """Ensure the changelog file exists"""
        if not changelog_path.exists():
            changelog_path.parent.mkdir(parents=True, exist_ok=True)
            changelog_path.write_text(f"# {title}\n\n")

    def _find_scenario_section(self, content: str) -> str:
        """Find the scenario section"""
        pattern = r"### 2\.2 Scenario details\n"
        match = re.search(pattern, content)
        if match:
            return match.group()
        return ""

    def _find_feature_table(self, content: str) -> str:
        """Find the feature table"""
        pattern = r"\| Feature module \| Feature description \| Priority \|\n"
        match = re.search(pattern, content)
        if match:
            return match.group()
        return ""

    def _find_module_table(self, content: str) -> str:
        """Find the module table"""
        pattern = r"\| Module name \| Function description \| Technology stack \| Dependencies \|\n"
        match = re.search(pattern, content)
        if match:
            return match.group()
        return ""

    def _find_problem_section(self, content: str) -> str:
        """Find the issue impact section"""
        pattern = r"\| DTS ticket \| Affected scenarios \| Impact severity \| Solution \|\n"
        match = re.search(pattern, content)
        if match:
            return match.group()
        return ""

    def _find_fix_section(self, content: str) -> str:
        """Find the fix approach section"""
        pattern = r"\| DTS ticket \| Issue description \| Fix approach \| Affected modules \| Verification method \|\n"
        match = re.search(pattern, content)
        if match:
            return match.group()
        return ""

    def _get_next_scenario_number(self, content: str) -> int:
        """Get the next scenario number"""
        pattern = r"#### Scenario (\d+):"
        matches = re.findall(pattern, content)
        if matches:
            return max([int(m) for m in matches]) + 1
        return 1


import re

if __name__ == "__main__":
    # Test
    trigger = DocumentUpdateTrigger(
        "docs/product/PRODUCT.md", "docs/architecture/ARCHITECTURE.md"
    )

    # Simulate a requirement change
    requirement_info = {
        "requirement_no": "SR2000010100001",
        "change_description": "Add login feature",
        "affected_scope": "User authentication module",
        "new_scenario": {
            "name": "Normal login",
            "given": "The user is on the login page",
            "when": "Enter the correct account and password and click login",
            "then": "Redirect to the home page",
        },
        "new_feature": {
            "name": "Login",
            "description": "User login feature",
            "priority": "P0",
        },
        "need_architecture_update": True,
        "new_module": {
            "name": "auth",
            "description": "Authentication module",
            "tech_stack": "Python + Flask",
            "dependencies": "user",
        },
        "affected_modules": "auth",
    }

    result = trigger.trigger_from_requirement_change(requirement_info)
    print(f"Requirement change triggered: {result}")
