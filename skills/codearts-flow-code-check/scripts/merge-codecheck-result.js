#!/usr/bin/env node
/*
 * Deterministic codecheck result merger (no AI judgment).
 *
 * Reads codecheck workflow artifacts and emits a YAML fragment for the
 * codecheck_engine check item inside validation-result.yaml.
 *
 * Artifacts live under <working-dir>/.codecheckcli/:
 *   - workflow-state.json: {status, reason, totalDefects, quickFixable, remainingDefects}
 *   - codecheck-result.json: {diagnostics:[{data:{defectLevel, fixType, ...}}]}
 *
 * defectLevel mapping: 1=Critical, 2=Major, 3=Minor, 4=Suggestion
 *
 * Status logic (based on final remaining alerts in codecheck-result.json):
 *   - remaining==0                      -> Pass
 *   - remaining>0, critical==0, major==0 -> Warning
 *   - critical>0 or major>0             -> Fail
 *
 * Usage:
 *   node .../merge-codecheck-result.js --working-dir <project-root>
 */

const fs = require("fs");
const path = require("path");

function parseArgs() {
  const tokens = process.argv.slice(2);
  let workingDir = process.cwd();
  tokens.forEach((tok, idx) => {
    if (tok === "--working-dir" && idx + 1 < tokens.length) {
      workingDir = tokens[idx + 1];
    }
  });
  return workingDir;
}

const LEVEL_MAP = {
  "1": "critical",
  "2": "major",
  "3": "minor",
  "4": "suggestion",
};

function readJson(filePath) {
  if (!fs.existsSync(filePath)) return null;
  try {
    return JSON.parse(fs.readFileSync(filePath, "utf-8"));
  } catch {
    return null;
  }
}

function emitMissingArtifactError() {
  process.stdout.write(
    "codecheck_engine:\n" +
    "  status: Fail\n" +
    "  error: \"codecheck artifacts missing (.codecheckcli/workflow-state.json and codecheck-result.json both do not exist)\"\n" +
    "  total_defects: 0\n" +
    "  quick_fixed: 0\n" +
    "  ai_fixed: 0\n" +
    "  remaining: 0\n" +
    "  severity_breakdown: {critical: 0, major: 0, minor: 0, suggestion: 0, info: 0}\n" +
    "  report_path: \".codecheckcli/codecheck-result.json\"\n" +
    "  workflow_state: \"unknown\"\n",
  );
}

function decideStatus(remaining, breakdown) {
  if (remaining === 0) return "Pass";
  if (breakdown.critical > 0 || breakdown.major > 0) return "Fail";
  return "Warning";
}

function main() {
  const workingDir = parseArgs();
  const ccDir = path.join(workingDir, ".codecheckcli");

  const state = readJson(path.join(ccDir, "workflow-state.json"));
  const result = readJson(path.join(ccDir, "codecheck-result.json"));

  if (!state && !result) {
    emitMissingArtifactError();
    return;
  }

  const wfStatus = state ? state.status : "unknown";
  const totalDefects = state ? state.totalDefects || 0 : 0;
  const quickFixable = state ? state.quickFixable || 0 : 0;
  const preAiRemaining = state ? state.remainingDefects || 0 : 0;

  const diagnostics = result && Array.isArray(result.diagnostics) ? result.diagnostics : [];
  const finalRemaining = diagnostics.length;

  const breakdown = { critical: 0, major: 0, minor: 0, suggestion: 0, info: 0 };
  diagnostics.forEach((d) => {
    const data = (d && d.data) || {};
    const level = LEVEL_MAP[String(data.defectLevel)] || "minor";
    breakdown[level] = (breakdown[level] || 0) + 1;
  });

  const aiFixed = wfStatus === "completed"
    ? 0
    : Math.max(0, preAiRemaining - finalRemaining);

  const engineStatus = decideStatus(finalRemaining, breakdown);

  const yaml =
    "codecheck_engine:\n" +
    `  status: ${engineStatus}\n` +
    `  total_defects: ${totalDefects}\n` +
    `  quick_fixed: ${quickFixable}\n` +
    `  ai_fixed: ${aiFixed}\n` +
    `  remaining: ${finalRemaining}\n` +
    `  severity_breakdown: {critical: ${breakdown.critical}, major: ${breakdown.major}, minor: ${breakdown.minor}, suggestion: ${breakdown.suggestion}, info: ${breakdown.info}}\n` +
    `  report_path: ".codecheckcli/codecheck-result.json"\n` +
    `  workflow_state: "${wfStatus}"\n`;

  process.stdout.write(yaml);
}

main();
