# Changelog

All notable changes to this skill will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-04-16

### Added
- Initial version of the HTML test report exporter skill
- Support for multiple test framework formats (Jest, Mocha, Pytest, JUnit, etc.)
- Implemented HTML and PDF format test report generation
- Provide rich visualization charts (pie charts, bar charts, progress bars)
- Support test data parsing and normalization
- Support interactive features such as filtering, sorting, and searching
- All resources embedded to ensure offline availability

### Features
- **Prerequisites:**\n\n- Requires a Node.js environment to run\n- PDF generation requires Puppeteer\n- Supports test data in JSON, XML, and YAML formats\n\n**Features:**\n\n- Support for multiple test framework formats (Jest, Mocha, Pytest, JUnit, etc.)\n- Generate comprehensive test reports in HTML and PDF formats\n- Provide rich visualization charts (pie charts, bar charts, progress bars)\n- All resources embedded to ensure offline availability\n- Support interactive features such as filtering, sorting, and searching\n\n**Scenarios:**\n\n- Generate HTML reports from Jest test results\n- Merge results from multiple test frameworks into a comprehensive report\n- Generate PDF-format test reports for archiving\n- Analyze test statistics and visualize them

### Technical
- Use native Canvas to implement chart display
- Embed all CSS and JavaScript resources
- Responsive design, supporting multiple devices
- Print-friendly styles
