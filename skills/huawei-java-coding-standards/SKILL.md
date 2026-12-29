---
name: huawei-java-coding-standards
description: Look up a Java coding rule by ID in a locally supplied, authorized copy of the Huawei Java coding standards. Use for a scoped Java review when a project requires a specific rule.
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Huawei Java rule lookup

This public adaptation contains no standards text. The standards belong to Huawei Technologies Co., Ltd. Use the document only within its authorized scope.

1. Confirm the requested rule ID, the Java source files to review and permission to use a local reference. Do not upload the PDF or include its contents in prompts sent outside the approved environment.
2. If the local reference is unavailable, report the missing prerequisite. Do not invent rules or claim compliance.
3. In an authorized local environment, install the packages listed in `scripts/requirements.txt`. Use the bundled `scripts/query_rule.py` locally with the requested rule ID. Check its help for the document location.
4. Review only the requested source. Report the file, line, rule ID, impact and suggested change. Separate observed deviations from cases requiring manual confirmation.
5. Confirm scope before editing code and rerun relevant tests after any authorized changes.
