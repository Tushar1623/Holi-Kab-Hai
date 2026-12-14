#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const DATA_PATH = path.join(ROOT, "data", "holi-calendar.json");
const SKIP_DIRS = new Set([".git", "node_modules", "scripts", "__pycache__", ".private", "docs"]);
const SKIP_FILES = new Set(["audit.md", "audit-eeat.md"]);
const SCAN_EXTS = new Set([".html", ".md", ".js"]);
const WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const DRAFT_RE = /\[VERIFY(?::[^\]]*)?\]|HinduTone|\b(?:TODO|FIXME|TBD)\b|\[DATE\]/i;

function parseISO(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ""));
  if (!m) return null;
  const y = Number(m[1]);
  const mo = Number(m[2]);
  const d = Number(m[3]);
  const dt = new Date(Date.UTC(y, mo - 1, d));
  if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) {
    return null;
  }
  return dt;
}

function walk(dir, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (!SKIP_DIRS.has(entry.name)) walk(path.join(dir, entry.name), out);
    } else if (SCAN_EXTS.has(path.extname(entry.name).toLowerCase()) && !SKIP_FILES.has(entry.name)) {
      out.push(path.join(dir, entry.name));
    }
  }
  return out;
}

const errors = [];
const data = JSON.parse(fs.readFileSync(DATA_PATH, "utf8"));

for (const entry of data) {
  const hd = parseISO(entry.holikaDahan);
  const rw = parseISO(entry.rangwaliHoli);
  if (!hd || !rw) {
    errors.push(`data/holi-calendar.json: invalid ISO date for year ${entry.year}`);
    continue;
  }
  const diffDays = Math.round((rw.getTime() - hd.getTime()) / 86400000);
  if (diffDays !== 1 && !entry.panchangException) {
    errors.push(
      `data/holi-calendar.json: ${entry.year} holikaDahan (${entry.holikaDahan}) is ${diffDays} day(s) before rangwaliHoli (${entry.rangwaliHoli}) without panchangException`
    );
  }
  if (entry.weekday && entry.weekday !== WEEKDAYS[rw.getUTCDay()]) {
    errors.push(`data/holi-calendar.json: ${entry.year} weekday mismatch (${entry.weekday} vs ${WEEKDAYS[rw.getUTCDay()]})`);
  }
}

for (const fp of walk(ROOT)) {
  const rel = path.relative(ROOT, fp);
  const lines = fs.readFileSync(fp, "utf8").split(/\r?\n/);
  lines.forEach((line, idx) => {
    const m = DRAFT_RE.exec(line);
    if (m) {
      errors.push(`${rel}:${idx + 1}: forbidden marker '${m[0]}'`);
    }
  });
}

if (errors.length > 0) {
  console.error(`FAIL: ${errors.length} issue(s) found:`);
  for (const e of errors) console.error(" ", e);
  process.exit(1);
}

console.log(`OK: Validated ${data.length} years in data/holi-calendar.json and scanned all HTML/MD/JS files (0 issues).`);
