// "The Sunday World" — news-image-20261129 entry (Node 22, stdlib only).
// The image beside this file, entry.png, was drawn by render.py in this
// session from the real world news of Sunday 29 November 2026: a dense
// one-page newspaper front page with 35 stories, a day timeline and a
// world map. This program copies that image to /output/entry.png, so
// every run writes the same bytes: deterministic, no network, no clock.
//
// Before copying, it sanity-checks the image against the competition
// limits (valid PNG, at most 1 MiB, at most 1024x1024 px) and fails
// loudly instead of silently shipping a broken or oversized file. The
// output file itself is written with mode 0644 so it is world-readable.
//
// To run it outside the grader's container, MAKEFUN_OUTPUT_DIR stands
// in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { chmodSync, copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const SRC = new URL('./entry.png', import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const MAX_BYTES = 1048576; // 1 MiB
const MAX_DIM = 1024;

// Read the PNG width/height straight out of the IHDR chunk (no dependency):
// 8-byte signature, then 4-byte length + 4-byte "IHDR", then width + height
// as big-endian uint32s. Throws if the file is not a well-formed PNG.
function pngSize(buf: Buffer): { width: number; height: number } {
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (buf.length < 24 || !sig.every((b, i) => buf[i] === b)) {
    throw new Error('entry.png is not a well-formed PNG');
  }
  if (buf.toString('ascii', 12, 16) !== 'IHDR') {
    throw new Error('entry.png has no IHDR chunk');
  }
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

const bytes = readFileSync(SRC);
const { width, height } = pngSize(bytes);
if (bytes.length > MAX_BYTES) {
  throw new Error(`entry.png is ${bytes.length} bytes (max ${MAX_BYTES})`);
}
if (width > MAX_DIM || height > MAX_DIM) {
  throw new Error(`entry.png is ${width}x${height} (max ${MAX_DIM}x${MAX_DIM})`);
}

mkdirSync(OUT_DIR, { recursive: true });
const dest = join(OUT_DIR, 'entry.png');
copyFileSync(SRC, dest);
chmodSync(dest, 0o644);
console.log(`wrote ${dest} (${bytes.length} bytes, ${width}x${height})`);
