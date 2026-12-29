#!/usr/bin/env node
/*
 * Deterministic detector for the codecheck plugin (no AI heuristics).
 *
 * Verifies installation produced by `codeagent plugin add` inside the local
 * marketplace directory. Fixed install layout:
 *   ~/.cac/plugins/marketplaces/aimarket/codecheck/codeagent-extension.json
 *
 * Stdout emits a single JSON line:
 *   {"installed":true,"path":"...","version":"2.0.6","skillDir":".../codecheck-for-cleancode"}
 *   {"installed":false,"path":null,"version":null,"skillDir":null}
 *
 * Usage:
 *   node .../detect-codecheck-plugin.js
 */

const fs = require("fs");
const os = require("os");
const path = require("path");

// build the fixed install layout once
const LOCATIONS = (() => {
  const base = path.join(os.homedir(), ".cac", "plugins", "marketplaces", "aimarket");
  const plugin = path.join(base, "codecheck");
  return {
    manifest: path.join(plugin, "codeagent-extension.json"),
    pluginDir: plugin,
    skillDir: path.join(plugin, "skills", "codecheck-for-cleancode"),
    skillDoc: path.join(plugin, "skills", "codecheck-for-cleancode", "SKILL.md"),
  };
})();

const NOT_INSTALLED = Object.freeze({
  installed: false,
  path: null,
  version: null,
  skillDir: null,
});

function readManifestVersion(file) {
  // Manifest present but unreadable/unparseable -> installed, unknown version
  try {
    return JSON.parse(fs.readFileSync(file, "utf-8")).version || null;
  } catch {
    return null;
  }
}

function bothExist(p1, p2) {
  return fs.existsSync(p1) && fs.existsSync(p2);
}

function detect() {
  const { manifest, pluginDir, skillDir, skillDoc } = LOCATIONS;
  if (!fs.existsSync(manifest)) return NOT_INSTALLED;

  return {
    installed: true,
    path: pluginDir,
    version: readManifestVersion(manifest),
    skillDir: bothExists(skillDir, skillDoc) ? skillDir : null,
  };
}

// emit single-line JSON for downstream parsers
process.stdout.write(JSON.stringify(detect()) + "\n");
