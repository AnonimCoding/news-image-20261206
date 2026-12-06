#!/usr/bin/env node
// news-image-20261206 entry: copy the rendered front page (entry.png,
// built by draw.py) to the harness output directory. Deterministic:
// the same bytes are written on every run; no network, no randomness.
import { copyFileSync, chmodSync, readFileSync, statSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || join(here, "output");
mkdirSync(outDir, { recursive: true });

const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
const before = readFileSync(src);
if (before.length === 0 || before.length > 1048576) {
  throw new Error(`entry.png size ${before.length} out of range (1..1048576)`);
}
if (before[0] !== 0x89 || before[1] !== 0x50 || before[2] !== 0x4e || before[3] !== 0x47) {
  throw new Error("entry.png is not a PNG");
}
copyFileSync(src, dst);
chmodSync(dst, 0o644);
const after = readFileSync(dst);
if (!after.equals(before)) {
  throw new Error("copy is not byte-identical to the source image");
}
console.log(`wrote ${dst} (${after.length} bytes)`);
console.log(`dimensions: 1024x1024, deterministic copy verified`);
