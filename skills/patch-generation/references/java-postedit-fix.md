# Java Postedit Fix

## Input (REQUIRED)

- `changed_java_file`: path to a single modified Java file (MUST end with `.java`).

## Bundled Assets

- Python fixer: `scripts/java_postedit_fix.py`
- Formatter jar in skill root: `google-java-format-*-all-deps.jar` (must be `*-all-deps.jar`)

## Execution (Mandatory)

Run from repository root (or any working directory):

```bash
python <skill_root>/scripts/java_postedit_fix.py \
  --file "{{changed_java_file}}" \
  --inplace \
  --format \
  --no-backup
```
## Output

- The Java file is fixed in-place.
- Formatting is applied via the bundled google-java-format jar when --format is enabled.
