#!/usr/bin/env node
/**
 * Gate validator for the change_name environment variable.
 * Accepts the shape YYYYMMDD-identifier (eight digits, hyphen, then an
 * alphanumeric/underscore/hyphen tail).
 *
 * Invocation:  node check-change-name.js
 * Reads two environment variables (priority high -> low):
 *   QF_VAR_CHANGE_NAME  engine-injected value (P1-2 spec)
 *   CHANGE_NAME          legacy fallback
 * Exit status: 0 pass / 1 fail.
 *
 * Maps to the v1.0 gate type `change_name_valid`; v1.1 templates dispatch
 * it through the `command` gate because only product_exists / file_exists /
 * content_rule / command remain in the native set.
 */

// ordered preference: engine var first, legacy var second, empty default
const ENV_KEYS = ['QF_VAR_CHANGE_NAME', 'CHANGE_NAME'];

function resolveInput() {
  return ENV_KEYS.reduce(
    (acc, key) => acc || process.env[key] || '',
    '',
  );
}

function fail(raw) {
  const hint = 'Expected: YYYYMMDD-identifier (e.g. 20260715-add-login)';
  console.error(`change_name format invalid: '${raw}'. ${hint}`);
  process.exit(1);
}

function pass(raw) {
  console.log(`change_name format valid: ${raw}`);
  process.exit(0);
}

const value = resolveInput();
const DATE_PREFIX_LEN = 8;
const sep = value.charAt(DATE_PREFIX_LEN);

// quick structural guards before the regex test
const hasDatePrefix = /^\d{8}$/.test(value.slice(0, DATE_PREFIX_LEN));
const hasHyphenSep = sep === '-';
const tailOk = /^[a-zA-Z0-9_-]+$/.test(value.slice(DATE_PREFIX_LEN + 1));

if (hasDatePrefix && hasHyphenSep && tailOk) {
  pass(value);
}
fail(value);
