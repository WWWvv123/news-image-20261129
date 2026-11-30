/**
 * news-image-20261129 — build the front-page image for 29 November 2026.
 *
 * Runs tools/make_image.py twice into scratch folders, checks the two
 * outputs are byte-identical (the drawing is deterministic), then copies
 * the verified image into MAKEFUN_OUTPUT_DIR as entry.png and re-checks
 * the delivered file: PNG, exactly 1024x1024, at most 1 MiB.
 *
 * Usage:
 *   MAKEFUN_OUTPUT_DIR=out node main.ts
 */

import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024;
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const scriptPath = join(here, "tools", "make_image.py");

function sha256(path) {
  return createHash("sha256").update(readFileSync(path)).digest("hex");
}

function checkPng(path, label) {
  if (!existsSync(path)) {
    throw new Error(label + ": file is missing: " + path);
  }
  const buf = readFileSync(path);
  const magic = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (!buf.subarray(0, 8).equals(magic)) {
    throw new Error(label + ": not a PNG file");
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    throw new Error(
      label + ": expected 1024x1024, got " + width + "x" + height
    );
  }
  if (buf.length > MAX_BYTES) {
    throw new Error(label + ": " + buf.length + " bytes exceeds 1 MiB");
  }
  return buf.length;
}

function renderInto(dir) {
  mkdirSync(dir, { recursive: true });
  const target = join(dir, "entry.png");
  execFileSync("python3", [scriptPath, target], { stdio: "inherit" });
  return target;
}

function main() {
  const outDir = process.env.MAKEFUN_OUTPUT_DIR;
  if (!outDir) {
    throw new Error("MAKEFUN_OUTPUT_DIR is not set");
  }

  const scratch = mkdtempSync(join(tmpdir(), "news-image-20261129-"));
  try {
    const first = renderInto(join(scratch, "run-a"));
    const second = renderInto(join(scratch, "run-b"));
    const hashA = sha256(first);
    const hashB = sha256(second);
    if (hashA !== hashB) {
      throw new Error("non-deterministic output: two runs differ");
    }
    console.log("determinism OK: sha256 " + hashA);

    mkdirSync(outDir, { recursive: true });
    const dest = join(outDir, "entry.png");
    copyFileSync(first, dest);
    const size = checkPng(dest, "entry.png");
    console.log("wrote " + dest + " (" + size + " bytes, 1024x1024)");
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
}

main();
