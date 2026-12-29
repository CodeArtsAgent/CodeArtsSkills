# Changelog

## [1.0.0] - 2026-03-16

### Added
- Initial version release
- Implemented the core code smell detection functionality for Java code
- Support for detecting magic hardcoded values (IP addresses, configuration values, etc.)
- Support for detecting long methods (default threshold: 50 lines)
- Support for detecting deep nesting (default threshold: 4 levels)
- Support for detecting high cyclomatic complexity (default threshold: 20)
- Support for detecting code duplication (default threshold: 10%)
- Integrated the fixbot-server-cli tool for code quality checks
- Integrated the cmetrics tool for complexity analysis
- Provide comprehensive report generation, including problem category statistics and fix suggestions
- Support directory-level and file-level checks
- Provide prioritized suggestions for fixing problems

### Fixed

NA
