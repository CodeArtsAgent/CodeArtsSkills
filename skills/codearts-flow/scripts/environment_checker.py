#!/usr/bin/env python3
"""
Codearts Flow environment checker
Checks all environment conditions required for the skill to run
"""

import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime


class EnvironmentChecker:
    def __init__(self):
        self.skills_dir = Path.home() / ".config" / "opencode" / "skills"
        self.codearts_flow_dir = self.skills_dir / "hw-codearts-flow"
        self.results = {}
        self.errors = []

    def run_all_checks(self):
        """Run all environment checks"""
        print("Codearts Flow environment check")
        print("=" * 60)

        # 1. Skill installation check
        print("\n[1] Skill installation check...")
        self.results["skill_installation"] = self.check_skill_installation()

        # 2. Python environment check
        print("\n[2] Python environment check...")
        self.results["python_environment"] = self.check_python_environment()

        # 3. Reused Skill availability check
        print("\n[3] Reused Skill availability check...")
        self.results["required_skills"] = self.check_required_skills()

        # 4. Configuration file check (project level)
        print("\n[4] Configuration file check...")
        self.results["config_file"] = self.check_config_file()

        # 5. MCP tool availability check
        print("\n[5] MCP tool availability check...")
        self.results["mcp_tools"] = self.check_mcp_tools()

        # Generate the report
        self.print_report()

        return self.results

    def check_skill_installation(self) -> dict:
        """Check whether the hw-codearts-flow skill is installed correctly"""
        checks = {}

        # Main directory
        checks["skill_dir_exists"] = self.codearts_flow_dir.exists()
        if not checks["skill_dir_exists"]:
            self.errors.append("The hw-codearts-flow skill directory does not exist")
            return checks

        # SKILL.md
        checks["skill_md_exists"] = (self.codearts_flow_dir / "SKILL.md").exists()
        if not checks["skill_md_exists"]:
            self.errors.append("The SKILL.md file does not exist")

        # _meta.json
        checks["meta_json_exists"] = (self.codearts_flow_dir / "_meta.json").exists()

        # scripts directory
        checks["scripts_dir_exists"] = (self.codearts_flow_dir / "scripts").exists()

        # Sub-skills
        sub_skills = [
            "hw-requirement",
            "hw-design",
            "hw-development",
            "hw-code-check",
            "hw-review",
            "hw-mr",
            "hw-testing",
        ]
        checks["sub_skills"] = {}
        for sub in sub_skills:
            sub_path = self.codearts_flow_dir / "skills" / sub / "SKILL.md"
            checks["sub_skills"][sub] = sub_path.exists()
            if not sub_path.exists():
                self.errors.append(f"Sub-skill {sub} does not exist")

        return checks

    def check_python_environment(self) -> dict:
        """Check the Python environment"""
        checks = {}

        # Python version
        checks["python_version"] = sys.version_info >= (3, 10)
        checks["python_version_str"] = (
            f"{sys.version_info.major}.{sys.version_info.minor}"
        )
        if not checks["python_version"]:
            self.errors.append(
                f"Python version too low: {checks['python_version_str']}; requires >= 3.10"
            )

        # Standard library dependencies
        std_packages = ["pathlib", "datetime", "json", "re", "os"]
        checks["std_packages"] = {}
        for pkg in std_packages:
            try:
                __import__(pkg)
                checks["std_packages"][pkg] = True
            except ImportError:
                checks["std_packages"][pkg] = False
                self.errors.append(f"Standard library {pkg} is unavailable")

        return checks

    def check_required_skills(self) -> dict:
        """Check whether the dependent skills are installed"""
        required_skills = [
            "acceptance-criteria-generator",
            "brainstorming",
            "doc-expert",
            "git-master",
            "mr-creator",
            "mr-reviewer",
            "committer-audit",
            "huawei-java-coding-standards",
            "code-smell-detector",
            "java-ut-generator",
            "test-parallelizer",
            "html-report-exporter",
            "unit-test-fixer",
            # "auto-ui-test",  # Under development by the user; optional
        ]

        checks = {}
        missing_skills = []

        for skill in required_skills:
            skill_path = self.skills_dir / skill / "SKILL.md"
            checks[skill] = skill_path.exists()
            if not skill_path.exists():
                missing_skills.append(skill)

        if missing_skills:
            self.errors.append(f"Missing dependent skills: {', '.join(missing_skills)}")

        checks["missing_skills"] = missing_skills

        return checks

    def check_config_file(self) -> dict:
        """Check the project configuration file"""
        checks = {}

        # Check the current working directory
        config_path = Path.cwd() / "hw-codearts-flow.yaml"
        checks["config_file_exists"] = config_path.exists()

        if checks["config_file_exists"]:
            try:
                import yaml

                with open(config_path) as f:
                    config = yaml.safe_load(f)
                checks["config_valid"] = True
                checks["config_content"] = config
            except Exception as e:
                checks["config_valid"] = False
                self.errors.append(f"Failed to parse the configuration file: {e}")
        else:
            self.errors.append("The project configuration file hw-codearts-flow.yaml does not exist")

        return checks

    def check_mcp_tools(self) -> dict:
        """Check MCP tool availability"""
        # Note: this is only a simulated check; the MCP tools must actually be invoked
        # When the Agent runs, it will actually invoke the MCP tools to test them

        checks = {
            "requirement-mcp-server": "To be checked when the Agent runs",
            "dts-mcp-server": "To be checked when the Agent runs",
            "CodeHub-Mcp-Server": "To be checked when the Agent runs",
            "codebase-mcp-plus": "To be checked when the Agent runs",
        }

        checks["note"] = "MCP tools can only be verified as available by actually invoking them when the Agent runs"

        return checks

    def print_report(self):
        """Print the check report"""
        print("\n" + "=" * 60)
        print("Environment check report")
        print("=" * 60)

        # Skill installation
        print("\n[Skill installation]")
        install = self.results.get("skill_installation", {})
        status = (
            "✅"
            if install.get("skill_dir_exists") and install.get("skill_md_exists")
            else "❌"
        )
        print(f"  Main Skill: {status}")

        if install.get("sub_skills"):
            for sub, exists in install["sub_skills"].items():
                sub_status = "✅" if exists else "❌"
                print(f"  Sub-skill {sub}: {sub_status}")

        # Python environment
        print("\n[Python environment]")
        py = self.results.get("python_environment", {})
        py_status = "✅" if py.get("python_version") else "❌"
        print(f"  Python version ({py.get('python_version_str', 'N/A')}): {py_status}")

        # Reused Skills
        print("\n[Reused Skills]")
        skills = self.results.get("required_skills", {})
        missing = skills.get("missing_skills", [])
        if missing:
            print(f"  ❌ Missing: {', '.join(missing)}")
        else:
            print("  ✅ All dependent Skills are installed")

        # Configuration file
        print("\n[Configuration file]")
        config = self.results.get("config_file", {})
        config_status = "✅" if config.get("config_file_exists") else "❌"
        print(f"  hw-codearts-flow.yaml: {config_status}")

        # MCP tools
        print("\n[MCP tools]")
        mcp = self.results.get("mcp_tools", {})
        print(f"  {mcp.get('note', 'N/A')}")

        # Error summary
        print("\n[Error summary]")
        if self.errors:
            for err in self.errors:
                print(f"  ❌ {err}")
        else:
            print("  ✅ No errors")

        # Overall status
        print("\n" + "=" * 60)
        if self.errors:
            print("⚠️ The environment check found problems; fix them and retry")
        else:
            print("✅ Environment check passed; hw-codearts-flow can be run")
        print("=" * 60)

    def save_report(self, output_path: str):
        """Save the check report to a file"""
        report = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "results": self.results,
            "errors": self.errors,
            "status": "PASS" if not self.errors else "FAIL",
        }

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text(json.dumps(report, indent=2))

        return output_path


if __name__ == "__main__":
    checker = EnvironmentChecker()
    checker.run_all_checks()

    # Optional: save the report
    # checker.save_report("docs/reports/environment-check-report.json")
