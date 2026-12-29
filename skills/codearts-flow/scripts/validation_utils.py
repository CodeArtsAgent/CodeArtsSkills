"""
Three-State Validation Logic Implementation for CodeSpec (SDD-v1.0)
Implements Pass/Warning/Fail validation states with comprehensive validation-result.yaml generation
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml

logger = logging.getLogger(__name__)


class ThreeStateValidator:
    """
    Implements three-state validation logic (Pass/Warning/Fail)
    according to CodeSpec SDD-v1.0 standard
    """

    VALIDATION_STATES = ["Pass", "Warning", "Fail"]

    def __init__(self, validation_root: Path):
        """
        Initialize three-state validator

        Args:
            validation_root: Root directory for validation artifacts
        """
        self.validation_root = Path(validation_root)
        self.validation_root.mkdir(parents=True, exist_ok=True)
        logger.info(f"ThreeStateValidator initialized with root: {validation_root}")

    def perform_validation(
        self,
        change_name: str,
        test_results: Optional[Dict[str, Any]] = None,
        defect_results: Optional[Dict[str, Any]] = None,
        performance_results: Optional[Dict[str, Any]] = None,
        security_results: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Perform comprehensive validation and determine overall status

        Args:
            change_name: Name of the change being validated
            test_results: Test execution results
            defect_results: Defect analysis results
            performance_results: Performance validation results
            security_results: Security validation results

        Returns:
            Complete validation result dictionary
        """
        logger.info(f"Performing validation for change: {change_name}")

        test_summary = self._validate_tests(test_results)
        defect_summary = self._validate_defects(defect_results)
        performance_validation = self._validate_performance(performance_results)
        security_validation = self._validate_security(security_results)

        overall_status = self._determine_overall_status(
            test_summary, defect_summary, performance_validation, security_validation
        )

        validation_result = {
            "validation_result": {
                "overall_status": overall_status,
                "test_summary": test_summary,
                "defect_summary": defect_summary,
                "performance_validation": performance_validation,
                "security_validation": security_validation,
                "validation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "validated_by": "ThreeStateValidator",
                "validation_duration": "N/A",
                "recommendations": self._generate_recommendations(overall_status),
            }
        }

        logger.info(f"Validation complete with status: {overall_status}")
        return validation_result

    def _validate_tests(self, test_results: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate test execution results

        Args:
            test_results: Test execution data

        Returns:
            Test summary dictionary
        """
        if not test_results:
            return {
                "total_cases": 0,
                "executed": 0,
                "passed": 0,
                "warnings": 0,
                "failed": 0,
                "not_run": 0,
                "pass_rate": 0.0,
            }

        total = test_results.get("total_cases", 0)
        passed = test_results.get("passed", 0)
        warnings = test_results.get("warnings", 0)
        failed = test_results.get("failed", 0)
        executed = passed + warnings + failed
        not_run = total - executed

        pass_rate = (passed / total * 100) if total > 0 else 0.0

        return {
            "total_cases": total,
            "executed": executed,
            "passed": passed,
            "warnings": warnings,
            "failed": failed,
            "not_run": not_run,
            "pass_rate": round(pass_rate, 2),
        }

    def _validate_defects(
        self, defect_results: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Validate defect analysis results

        Args:
            defect_results: Defect analysis data

        Returns:
            Defect summary dictionary
        """
        if not defect_results:
            return {
                "total_defects": 0,
                "critical": 0,
                "major": 0,
                "minor": 0,
                "resolved": 0,
                "open": 0,
            }

        return {
            "total_defects": defect_results.get("total_defects", 0),
            "critical": defect_results.get("critical", 0),
            "major": defect_results.get("major", 0),
            "minor": defect_results.get("minor", 0),
            "resolved": defect_results.get("resolved", 0),
            "open": defect_results.get("open", 0),
        }

    def _validate_performance(
        self, performance_results: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Validate performance metrics

        Args:
            performance_results: Performance test data

        Returns:
            Performance validation dictionary
        """
        if not performance_results:
            return {
                "response_time_avg": "N/A",
                "throughput": "N/A",
                "resource_utilization": "N/A",
                "meets_requirements": "Unknown",
            }

        meets_requirements = self._evaluate_performance_thresholds(performance_results)

        return {
            "response_time_avg": performance_results.get("response_time_avg", "N/A"),
            "throughput": performance_results.get("throughput", "N/A"),
            "resource_utilization": performance_results.get(
                "resource_utilization", "N/A"
            ),
            "meets_requirements": meets_requirements,
        }

    def _validate_security(
        self, security_results: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Validate security requirements

        Args:
            security_results: Security test data

        Returns:
            Security validation dictionary
        """
        if not security_results:
            return {
                "vulnerabilities_found": 0,
                "high_severity": 0,
                "medium_severity": 0,
                "low_severity": 0,
                "compliance_status": "Unknown",
            }

        compliance_status = self._evaluate_security_compliance(security_results)

        return {
            "vulnerabilities_found": security_results.get("vulnerabilities_found", 0),
            "high_severity": security_results.get("high_severity", 0),
            "medium_severity": security_results.get("medium_severity", 0),
            "low_severity": security_results.get("low_severity", 0),
            "compliance_status": compliance_status,
        }

    def _determine_overall_status(
        self,
        test_summary: Dict[str, Any],
        defect_summary: Dict[str, Any],
        performance_validation: Dict[str, Any],
        security_validation: Dict[str, Any],
    ) -> str:
        """
        Determine overall validation status based on all criteria

        Args:
            test_summary: Test validation summary
            defect_summary: Defect validation summary
            performance_validation: Performance validation results
            security_validation: Security validation results

        Returns:
            Overall status: Pass/Warning/Fail
        """
        logger.info("Determining overall validation status")

        if self._has_blocking_issues(defect_summary, security_validation):
            return "Fail"

        if self._has_warning_issues(
            test_summary, defect_summary, performance_validation, security_validation
        ):
            return "Warning"

        return "Pass"

    def _has_blocking_issues(
        self, defect_summary: Dict[str, Any], security_validation: Dict[str, Any]
    ) -> bool:
        """
        Check for blocking issues that cause Fail status

        Args:
            defect_summary: Defect summary
            security_validation: Security validation

        Returns:
            True if blocking issues found
        """
        if defect_summary["critical"] > 0:
            logger.warning("Critical defects found - Fail status")
            return True

        if security_validation["high_severity"] > 0:
            logger.warning("High severity security vulnerabilities - Fail status")
            return True

        if security_validation["compliance_status"] == "Non-Compliant":
            logger.warning("Security non-compliance - Fail status")
            return True

        return False

    def _has_warning_issues(
        self,
        test_summary: Dict[str, Any],
        defect_summary: Dict[str, Any],
        performance_validation: Dict[str, Any],
        security_validation: Dict[str, Any],
    ) -> bool:
        """
        Check for warning issues

        Args:
            test_summary: Test summary
            defect_summary: Defect summary
            performance_validation: Performance validation
            security_validation: Security validation

        Returns:
            True if warning issues found
        """
        if defect_summary["major"] > 0:
            logger.info("Major defects found - Warning status")
            return True

        if test_summary["pass_rate"] < 80.0:
            logger.info(f"Low pass rate {test_summary['pass_rate']}% - Warning status")
            return True

        if performance_validation["meets_requirements"] == "No":
            logger.info("Performance requirements not met - Warning status")
            return True

        if security_validation["medium_severity"] > 0:
            logger.info("Medium severity security issues - Warning status")
            return True

        return False

    def _evaluate_performance_thresholds(
        self, performance_results: Dict[str, Any]
    ) -> str:
        """Evaluate if performance meets requirements"""
        response_time = performance_results.get("response_time_avg", 0)
        if response_time and response_time > 2000:
            return "No"

        throughput = performance_results.get("throughput", 0)
        if throughput and throughput < 100:
            return "No"

        return "Yes"

    def _evaluate_security_compliance(self, security_results: Dict[str, Any]) -> str:
        """Evaluate security compliance status"""
        if security_results.get("high_severity", 0) > 0:
            return "Non-Compliant"

        if security_results.get("medium_severity", 0) > 3:
            return "Non-Compliant"

        return "Compliant"

    def _generate_recommendations(self, overall_status: str) -> List[str]:
        """Generate recommendations based on validation status"""
        if overall_status == "Pass":
            return [
                "All validation criteria met successfully",
                "Proceed to next phase or release",
                "Continue monitoring for any emerging issues",
            ]
        elif overall_status == "Warning":
            return [
                "Review and address identified warnings",
                "Monitor warning metrics closely",
                "Consider remediation before release",
                "Document accepted risks if proceeding",
            ]
        else:
            return [
                "Critical issues require immediate attention",
                "Do not proceed to next phase",
                "Resolve blocking issues before re-validation",
                "Escalate to appropriate stakeholders",
            ]

    def generate_validation_result_yaml(
        self, validation_result: Dict[str, Any], output_path: Optional[Path] = None
    ) -> Path:
        """
        Generate validation-result.yaml file

        Args:
            validation_result: Validation result dictionary
            output_path: Output file path (default: validation_root/validation-result.yaml)

        Returns:
            Path to generated YAML file
        """
        if not output_path:
            output_path = self.validation_root / "validation-result.yaml"

        logger.info(f"Generating validation-result.yaml at: {output_path}")

        with open(output_path, "w", encoding="utf-8") as f:
            yaml.dump(
                validation_result, f, default_flow_style=False, allow_unicode=True
            )

        logger.info("validation-result.yaml generated successfully")
        return output_path

    def read_validation_result(self, yaml_path: Path) -> Dict[str, Any]:
        """
        Read validation-result.yaml file

        Args:
            yaml_path: Path to YAML file

        Returns:
            Validation result dictionary

        Raises:
            FileNotFoundError: If file not found
            Exception: If parsing fails
        """
        logger.info(f"Reading validation-result.yaml from: {yaml_path}")

        if not yaml_path.exists():
            raise FileNotFoundError(f"validation-result.yaml not found: {yaml_path}")

        try:
            with open(yaml_path, "r", encoding="utf-8") as f:
                result = yaml.safe_load(f)

            logger.info("validation-result.yaml read successfully")
            return result

        except Exception as e:
            logger.error(f"Failed to read validation-result.yaml: {e}")
            raise

    def get_validation_status(self, yaml_path: Path) -> str:
        """
        Get overall validation status from YAML file

        Args:
            yaml_path: Path to YAML file

        Returns:
            Overall validation status (Pass/Warning/Fail)
        """
        result = self.read_validation_result(yaml_path)

        if "validation_result" in result:
            return result["validation_result"].get("overall_status", "Unknown")

        return result.get("overall_status", "Unknown")

    def compare_validation_results(
        self, yaml_path1: Path, yaml_path2: Path
    ) -> Dict[str, Any]:
        """
        Compare two validation results

        Args:
            yaml_path1: First validation result
            yaml_path2: Second validation result

        Returns:
            Comparison result dictionary
        """
        logger.info("Comparing validation results")

        result1 = self.read_validation_result(yaml_path1)
        result2 = self.read_validation_result(yaml_path2)

        status1 = self._extract_status(result1)
        status2 = self._extract_status(result2)

        comparison = {
            "status_changed": status1 != status2,
            "status1": status1,
            "status2": status2,
            "improvement": self._is_improvement(status1, status2),
            "test_summary_diff": self._compare_test_summaries(result1, result2),
            "defect_summary_diff": self._compare_defect_summaries(result1, result2),
        }

        logger.info(f"Comparison complete: {comparison['status_changed']}")
        return comparison

    def _extract_status(self, result: Dict[str, Any]) -> str:
        """Extract overall status from result"""
        if "validation_result" in result:
            return result["validation_result"].get("overall_status", "Unknown")
        return result.get("overall_status", "Unknown")

    def _is_improvement(self, status1: str, status2: str) -> bool:
        """Check if status improved"""
        status_order = {"Fail": 0, "Warning": 1, "Pass": 2, "Unknown": -1}
        return status_order.get(status2, -1) > status_order.get(status1, -1)

    def _compare_test_summaries(
        self, result1: Dict[str, Any], result2: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare test summaries between two results"""
        test1 = result1.get("validation_result", {}).get("test_summary", {})
        test2 = result2.get("validation_result", {}).get("test_summary", {})

        return {
            "pass_rate_diff": test2.get("pass_rate", 0) - test1.get("pass_rate", 0),
            "failed_diff": test2.get("failed", 0) - test1.get("failed", 0),
        }

    def _compare_defect_summaries(
        self, result1: Dict[str, Any], result2: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare defect summaries between two results"""
        defect1 = result1.get("validation_result", {}).get("defect_summary", {})
        defect2 = result2.get("validation_result", {}).get("defect_summary", {})

        return {
            "critical_diff": defect2.get("critical", 0) - defect1.get("critical", 0),
            "major_diff": defect2.get("major", 0) - defect1.get("major", 0),
        }


def create_three_state_validator(validation_root: Path) -> ThreeStateValidator:
    """Factory function to create ThreeStateValidator instance"""
    return ThreeStateValidator(validation_root)
