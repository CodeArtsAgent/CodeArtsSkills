#!/usr/bin/env node
// Public edition: local identifiers, paths or packaging details adapted for distribution.
/**
 * CodeArts Workflow Package (CWP) installer.
 *
 * Usage: npx <package> install --dir <target-directory>
 *
 * Steps:
 *   1. Parse the --dir flag.
 *   2. Load package name from codeagent-extension.json.
 *   3. Copy package assets into the target dir (skip npm metadata).
 *   4. Remove npm metadata (install.js, package.json, package-lock.json, node_modules).
 *   5. Emit workflow-registry.json so the engine can discover installed workflows.
 */
import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL, fileURLToPath } from 'node:url'

const NPM_META_FILES = ['package.json', 'install.js', 'package-lock.json']
const NPM_META_DIRS = ['node_modules']

function parseArgs(argv) {
  const rest = argv.slice(2)
  let targetDir = null
  rest.forEach((token, idx) => {
    if (token === '--dir' && idx + 1 < rest.length) {
      targetDir = rest[idx + 1]
    }
  })
  return { targetDir }
}

function shouldSkip(name, skipFiles, skipDirs) {
  return skipFiles.includes(name) || skipDirs.includes(name)
}

function copyTree(from, to, skipFiles, skipDirs) {
  const entries = fs.readdirSync(from, { withFileTypes: true })
  entries.forEach((entry) => {
    if (shouldSkip(entry.name, skipFiles, skipDirs)) return
    const src = path.join(from, entry.name)
    const dst = path.join(to, entry.name)
    if (entry.isDirectory()) {
      fs.mkdirSync(dst, { recursive: true })
      copyTree(src, dst, skipFiles, skipDirs)
    } else {
      fs.copyFileSync(src, dst)
    }
  })
}

// Copy package assets into the workflow dir, omitting skills/ (merged separately)
function copyAssetsWithoutSkills(from, to, skipFiles, skipDirs) {
  fs.mkdirSync(to, { recursive: true })
  const entries = fs.readdirSync(from, { withFileTypes: true })
  entries.forEach((entry) => {
    if (shouldSkip(entry.name, skipFiles, skipDirs)) return
    if (entry.name === 'skills') return // skills/ handled by mergeSkills
    const src = path.join(from, entry.name)
    const dst = path.join(to, entry.name)
    if (entry.isDirectory()) {
      fs.mkdirSync(dst, { recursive: true })
      copyTree(src, dst, skipFiles, skipDirs)
    } else {
      fs.copyFileSync(src, dst)
    }
  })
}

// Convert a semver string into a comparable [major, minor, patch] triple.
// Missing or malformed versions collapse to [0, 0, 0].
function toVersionTuple(raw) {
  if (!raw) return [0, 0, 0]
  const m = raw.match(/^(\d+)\.(\d+)\.(\d+)/)
  return m ? [parseInt(m[1], 10), parseInt(m[2], 10), parseInt(m[3], 10)] : [0, 0, 0]
}

function compareSemver(left, right) {
  const [lMaj, lMin, lPatch] = toVersionTuple(left)
  const [rMaj, rMin, rPatch] = toVersionTuple(right)
  if (lMaj !== rMaj) return lMaj - rMaj
  if (lMin !== rMin) return lMin - rMin
  return lPatch - rPatch
}

// Read the version field from SKILL.md frontmatter (tolerant of LF/CRLF).
function readSkillVersion(skillDir) {
  const mdPath = path.join(skillDir, 'SKILL.md')
  if (!fs.existsSync(mdPath)) return null
  const text = fs.readFileSync(mdPath, 'utf8')
  const fm = text.match(/^---\r?\n([\s\S]*?)\r?\n---/)
  if (!fm) return null
  const vm = fm[1].match(/^version:\s*(.+)$/m)
  return vm ? vm[1].trim() : null
}

const DISPLAY_VERSION = (v) => v || '0.0.0'

/**
 * Merge the package's skills/ directory into the root skills/ directory.
 * Higher semver wins; a missing version is treated as 0.0.0.
 *
 * @param {string} pkgDir - Package directory (may contain skills/ subdir)
 * @param {string} rootSkillsDir - Root skills/ directory
 * @returns {Array<{name: string, action: string, reason: string}>} merge log
 */
export function mergeSkills(pkgDir, rootSkillsDir) {
  const pkgSkillsDir = path.join(pkgDir, 'skills')
  if (!fs.existsSync(pkgSkillsDir)) return []

  return fs.readdirSync(pkgSkillsDir, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => {
      const skillName = entry.name
      const pkgSkillPath = path.join(pkgSkillsDir, skillName)
      const rootSkillPath = path.join(rootSkillsDir, skillName)

      // Brand-new skill: copy it straight in.
      if (!fs.existsSync(rootSkillPath)) {
        try {
          fs.cpSync(pkgSkillPath, rootSkillPath, { recursive: true })
        } catch (err) {
          throw new Error(`Failed to copy new skill '${skillName}': ${err.message}`)
        }
        return { name: skillName, action: 'added', reason: 'not exists' }
      }

      const pkgVer = readSkillVersion(pkgSkillPath)
      const rootVer = readSkillVersion(rootSkillPath)

      if (compareSemver(pkgVer, rootVer) > 0) {
        // Package version is newer — overwrite.
        try {
          fs.cpSync(pkgSkillPath, rootSkillPath, { recursive: true })
        } catch (err) {
          throw new Error(`Failed to overwrite skill '${skillName}': ${err.message}`)
        }
        return {
          name: skillName,
          action: 'overwritten',
          reason: `package v${DISPLAY_VERSION(pkgVer)} > existing v${DISPLAY_VERSION(rootVer)}`,
        }
      }

      // Existing version is equal or newer — keep it.
      return {
        name: skillName,
        action: 'skipped',
        reason: `existing v${DISPLAY_VERSION(rootVer)} >= package v${DISPLAY_VERSION(pkgVer)}`,
      }
    })
}

// Persist the skill-merge log into the matching workflow-registry.json entry.
function recordMergeLog(registryPath, workflowName, mergeLog) {
  if (!fs.existsSync(registryPath)) return
  const registry = JSON.parse(fs.readFileSync(registryPath, 'utf-8'))
  const entry = registry.workflows?.find((w) => w.name === workflowName)
  if (entry) {
    entry.skills_merged = mergeLog
    fs.writeFileSync(registryPath, JSON.stringify(registry, null, 2) + '\n', 'utf8')
  }
}

function getPackageSourceDir() {
  return path.dirname(fileURLToPath(import.meta.url))
}

function loadExtensionManifest(sourceDir) {
  const extPath = path.join(sourceDir, 'codeagent-extension.json')
  if (!fs.existsSync(extPath)) {
    console.error('codeagent-extension.json not found in package root')
    process.exit(1)
  }
  const ext = JSON.parse(fs.readFileSync(extPath, 'utf-8'))
  if (!ext.name) {
    console.error('codeagent-extension.json missing "name" field')
    process.exit(1)
  }
  return ext
}

function loadOrCreateRegistry(registryPath) {
  if (!fs.existsSync(registryPath)) {
    return { version: '1.0.0', workflows: [] }
  }
  return JSON.parse(fs.readFileSync(registryPath, 'utf-8'))
}

function main() {
  const { targetDir } = parseArgs(process.argv)
  if (!targetDir) {
    console.error('Usage: npx <package> install --dir <target-directory>')
    process.exit(1)
  }

  const sourceDir = getPackageSourceDir()
  const ext = loadExtensionManifest(sourceDir)
  const pkgName = ext.name

  // Workflow installation directory.
  const workflowDir = path.join(targetDir, pkgName)
  fs.mkdirSync(workflowDir, { recursive: true })

  // 1. Copy non-skill assets (skip npm metadata + skills/).
  copyAssetsWithoutSkills(sourceDir, workflowDir, NPM_META_FILES, NPM_META_DIRS)

  // 2. Merge skills/ into root skills/ with semver resolution.
  const rootSkillsDir = path.join(targetDir, 'skills')
  fs.mkdirSync(rootSkillsDir, { recursive: true })
  const mergeLog = mergeSkills(sourceDir, rootSkillsDir)

  // 3. Write/update workflow-registry.json.
  const registryPath = path.join(targetDir, 'workflow-registry.json')
  const registry = loadOrCreateRegistry(registryPath)
  // Drop any stale entry with the same name, then add the fresh one.
  registry.workflows = registry.workflows.filter((w) => w.name !== pkgName)
  registry.workflows.push({
    name: pkgName,
    version: ext.version,
    path: workflowDir,
    workflow_file: ext.workflow || 'workflow.yaml',
    triggers: ext.triggers || {},
    installed_at: new Date().toISOString(),
    capabilities: ext.capabilities || [],
    skills_merged: mergeLog,
  })
  fs.writeFileSync(registryPath, JSON.stringify(registry, null, 2))

  console.log(`QWP workflow '${pkgName}' (v${ext.version}) installed to ${workflowDir}`)
  if (mergeLog.length > 0) {
    console.log(`  Skills merged: ${mergeLog.length} entries`)
    mergeLog.forEach((entry) => {
      console.log(`    - ${entry.name}: ${entry.action} (${entry.reason})`)
    })
  } else {
    console.log('  No skills to merge (package has no skills/ directory)')
  }
}

// Run main only when invoked as a CLI entry point, not when imported.
if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  main()
}
