# Public edition: local identifiers, paths or packaging details adapted for distribution.
"""
Archive Mechanism Implementation for CodeSpec (SDD-v1.0)
Handles archiving of completed changes with proper directory structure and merge-log generation
"""

import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class ArchiveManager:
    """Manages archiving of completed changes according to CodeSpec SDD-v1.0"""

    def __init__(self, codespec_root: Path):
        """
        Initialize archive manager

        Args:
            codespec_root: Root directory of codespec structure
        """
        self.codespec_root = Path(codespec_root)
        self.archive_root = self.codespec_root / "archive"
        self.changes_root = self.codespec_root / "changes"
        self.specs_root = self.codespec_root / "specs"

        self.archive_root.mkdir(parents=True, exist_ok=True)
        logger.info(f"ArchiveManager initialized with root: {codespec_root}")

    def archive_change(
        self,
        change_name: str,
        archive_date: Optional[str] = None,
        validation_result: Optional[Dict[str, Any]] = None,
    ) -> Path:
        """
        Archive a completed change

        Args:
            change_name: Name of the change to archive
            archive_date: Archive date (default: current date)
            validation_result: Validation result data

        Returns:
            Path to archive directory

        Raises:
            ValueError: If change directory not found
            Exception: If archive operation fails
        """
        logger.info(f"Archiving change: {change_name}")

        if not archive_date:
            archive_date = datetime.now().strftime("%Y-%m-%d")

        archive_dir_name = f"{archive_date}-{change_name}"
        archive_dir = self.archive_root / archive_dir_name

        change_dir = self.changes_root / change_name
        if not change_dir.exists():
            raise ValueError(f"Change directory not found: {change_dir}")

        try:
            archive_dir.mkdir(parents=True, exist_ok=True)

            self._copy_change_documents(change_dir, archive_dir)
            self._generate_merge_log(change_name, archive_dir, validation_result)
            self._copy_validation_result(change_dir, archive_dir)

            logger.info(f"Successfully archived change to: {archive_dir}")
            return archive_dir

        except Exception as e:
            logger.error(f"Failed to archive change {change_name}: {e}")
            if archive_dir.exists():
                shutil.rmtree(archive_dir)
            raise

    def _copy_change_documents(self, change_dir: Path, archive_dir: Path):
        """
        Copy change documents to archive directory

        Args:
            change_dir: Source change directory
            archive_dir: Target archive directory
        """
        logger.info("Copying change documents to archive")

        documents_to_copy = [
            "proposal.md",
            "delta-spec.md",
            "delta-design.md",
            "validation-design.md",
            "validation-task.md",
            "tasks.md",
            "validation-result.yaml",
        ]

        for doc_name in documents_to_copy:
            source_file = change_dir / doc_name
            if source_file.exists():
                target_file = archive_dir / doc_name
                shutil.copy2(source_file, target_file)
                logger.info(f"Copied: {doc_name}")

    def _generate_merge_log(
        self,
        change_name: str,
        archive_dir: Path,
        validation_result: Optional[Dict[str, Any]] = None,
    ):
        """
        Generate merge-log.md for archived change

        Args:
            change_name: Name of the change
            archive_dir: Archive directory path
            validation_result: Validation result data
        """
        logger.info("Generating merge-log.md")

        merge_log_content = self._create_merge_log_content(
            change_name, validation_result
        )

        merge_log_file = archive_dir / "merge-log.md"
        merge_log_file.write_text(merge_log_content, encoding="utf-8")

        logger.info(f"Generated merge-log.md at: {merge_log_file}")

    def _create_merge_log_content(
        self, change_name: str, validation_result: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create merge-log.md content

        Args:
            change_name: Name of the change
            validation_result: Validation result data

        Returns:
            Merge log content in Markdown format
        """
        archive_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        validation_status = "Unknown"
        if validation_result:
            validation_status = validation_result.get("overall_status", "Unknown")

        content = f"""# Merge Log - {change_name}

**Archive Date**: {archive_date}
**Change Name**: {change_name}
**Validation Status**: {validation_status}

---

## Merge Summary

This document records the archival of change `{change_name}` from active development to historical archive.

### Documents Archived

| Document | Status | Location |
|----------|--------|----------|
| proposal.md | Archived | archive/{archive_date}-{change_name}/proposal.md |
| delta-spec.md | Archived | archive/{archive_date}-{change_name}/delta-spec.md |
| delta-design.md | Archived | archive/{archive_date}-{change_name}/delta-design.md |
| validation-design.md | Archived | archive/{archive_date}-{change_name}/validation-design.md |
| validation-task.md | Archived | archive/{archive_date}-{change_name}/validation-task.md |
| tasks.md | Archived | archive/{archive_date}-{change_name}/tasks.md |
| validation-result.yaml | Archived | archive/{archive_date}-{change_name}/validation-result.yaml |

---

## Merge Details

### Delta Documents Merged

**Delta-Spec Merge**:
- Source: `changes/{change_name}/delta-spec.md`
- Target: `specs/spec.md`
- Merge Type: Incremental append
- Merge Status: Completed

**Delta-Design Merge**:
- Source: `changes/{change_name}/delta-design.md`
- Target: `specs/design.md`
- Merge Type: Incremental append
- Merge Status: Completed

### Validation Results

**Overall Status**: {validation_status}

"""

        if validation_result:
            content += f"""**Test Summary**:
- Total Test Cases: {validation_result.get("test_summary", {}).get("total_cases", "N/A")}
- Passed: {validation_result.get("test_summary", {}).get("passed", "N/A")}
- Warnings: {validation_result.get("test_summary", {}).get("warnings", "N/A")}
- Failed: {validation_result.get("test_summary", {}).get("failed", "N/A")}

**Defect Summary**:
- Critical: {validation_result.get("defect_summary", {}).get("critical", "N/A")}
- Major: {validation_result.get("defect_summary", {}).get("major", "N/A")}
- Minor: {validation_result.get("defect_summary", {}).get("minor", "N/A")}
"""

        content += f"""
---

## Archive Information

**Archive Location**: `codespec/archive/{archive_date}-{change_name}/`
**Archived By**: ArchiveManager
**Archive Method**: Full document copy with merge-log generation

---

## Notes

{self._generate_archive_notes(validation_status)}

---

**Document Generated**: {archive_date}
**Archive Mechanism**: CodeSpec SDD-v1.0
"""

        return content

    def _generate_archive_notes(self, validation_status: str) -> str:
        """Generate archive notes based on validation status"""
        if validation_status == "Pass":
            return "Change successfully validated and archived. All requirements met."
        elif validation_status == "Warning":
            return "Change archived with warnings. Review validation-result.yaml for details."
        elif validation_status == "Fail":
            return "Change archived with failures. Critical issues identified during validation."
        else:
            return "Change archived. Validation status unknown."

    def _copy_validation_result(self, change_dir: Path, archive_dir: Path):
        """
        Copy validation-result.yaml to archive

        Args:
            change_dir: Source change directory
            archive_dir: Target archive directory
        """
        validation_file = change_dir / "validation-result.yaml"
        if validation_file.exists():
            target_file = archive_dir / "validation-result.yaml"
            shutil.copy2(validation_file, target_file)
            logger.info("Copied validation-result.yaml")

    def list_archives(self) -> List[Dict[str, Any]]:
        """
        List all archived changes

        Returns:
            List of archive information dictionaries
        """
        logger.info("Listing all archives")

        archives = []
        for archive_dir in self.archive_root.iterdir():
            if archive_dir.is_dir():
                archive_info = self._parse_archive_directory(archive_dir)
                archives.append(archive_info)

        archives.sort(key=lambda x: x["archive_date"], reverse=True)
        logger.info(f"Found {len(archives)} archives")
        return archives

    def _parse_archive_directory(self, archive_dir: Path) -> Dict[str, Any]:
        """
        Parse archive directory to extract metadata

        Args:
            archive_dir: Archive directory path

        Returns:
            Archive metadata dictionary
        """
        dir_name = archive_dir.name

        if "-" in dir_name:
            parts = dir_name.split("-", 3)
            if len(parts) >= 4:
                archive_date = f"{parts[0]}-{parts[1]}-{parts[2]}"
                change_name = parts[3]
            else:
                archive_date = "Unknown"
                change_name = dir_name
        else:
            archive_date = "Unknown"
            change_name = dir_name

        validation_result = None
        validation_file = archive_dir / "validation-result.yaml"
        if validation_file.exists():
            try:
                import yaml

                with open(validation_file, "r", encoding="utf-8") as f:
                    validation_result = yaml.safe_load(f)
            except Exception as e:
                logger.warning(f"Failed to parse validation-result.yaml: {e}")

        validation_status = "Unknown"
        if validation_result:
            if "overall_status" in validation_result:
                validation_status = validation_result["overall_status"]
            elif (
                "validation_result" in validation_result
                and "overall_status" in validation_result["validation_result"]
            ):
                validation_status = validation_result["validation_result"][
                    "overall_status"
                ]

        return {
            "archive_dir": str(archive_dir),
            "archive_date": archive_date,
            "change_name": change_name,
            "validation_status": validation_status,
            "documents": self._list_archived_documents(archive_dir),
        }

    def _list_archived_documents(self, archive_dir: Path) -> List[str]:
        """List documents in archive directory"""
        documents = []
        for file in archive_dir.iterdir():
            if file.is_file() and file.suffix in [".md", ".yaml"]:
                documents.append(file.name)
        return documents

    def get_archive(self, change_name: str) -> Optional[Dict[str, Any]]:
        """
        Get specific archive information

        Args:
            change_name: Name of the change

        Returns:
            Archive information dictionary or None
        """
        logger.info(f"Getting archive for change: {change_name}")

        for archive_dir in self.archive_root.iterdir():
            if archive_dir.is_dir() and change_name in archive_dir.name:
                return self._parse_archive_directory(archive_dir)

        logger.warning(f"Archive not found for change: {change_name}")
        return None

    def delete_archive(self, change_name: str) -> bool:
        """
        Delete archive for specific change

        Args:
            change_name: Name of the change

        Returns:
            True if deleted, False if not found

        Raises:
            Exception: If deletion fails
        """
        logger.info(f"Deleting archive for change: {change_name}")

        for archive_dir in self.archive_root.iterdir():
            if archive_dir.is_dir() and change_name in archive_dir.name:
                try:
                    shutil.rmtree(archive_dir)
                    logger.info(f"Deleted archive: {archive_dir}")
                    return True
                except Exception as e:
                    logger.error(f"Failed to delete archive: {e}")
                    raise

        logger.warning(f"Archive not found for deletion: {change_name}")
        return False


def create_archive_manager(codespec_root: Path) -> ArchiveManager:
    """Factory function to create ArchiveManager instance"""
    return ArchiveManager(codespec_root)
