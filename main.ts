// news-image-20261205 entrypoint (Node 22, standard library only).
// The image is the entry.png beside this file, drawn by draw_image.py
// (Pillow, system fonts, no network). This program copies it to
// /output/entry.png and verifies the copy byte-for-byte.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
// /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);
const dst = join(outDir, 'entry.png');

copyFileSync(src, dst);

// Read the copy back and check it matches the source byte-for-byte,
// then print a SHA-256 fingerprint so two runs can be compared.
const original = readFileSync(src);
const copied = readFileSync(dst);
if (!original.equals(copied)) {
  throw new Error('main.ts: copied entry.png differs from the source');
}
const sha = createHash('sha256').update(copied).digest('hex');
console.error(`main.ts: copied entry.png (${copied.length} bytes, sha256 ${sha})`);

// A whole PNG ends with the IEND chunk; refuse a truncated copy.
// (Also confirm the PNG signature up front, so a non-PNG fails loudly.)
if (copied.length < 8 || !copied.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]))) {
  throw new Error('main.ts: entry.png is not a PNG (bad signature)');
}
if (copied.subarray(-8, -4).toString('ascii') !== 'IEND') {
  throw new Error('main.ts: copied entry.png has no IEND chunk (truncated?)');
}

// The gate's limits (reference/gate.json): at most 1 MiB and at most
// 1024 by 1024 pixels; the gate refuses a picture past them, not this
// program, which copies it either way.
for (const line of pictureRefusals(copied, { max_bytes: 1048576, max_width: 1024, max_height: 1024 })) {
  console.error(line);
}

// ---- picture refusals: this block is the same in every make.fun image kit's main.ts ----

/**
 * Each gate limit the picture at `file` is past, one line each, under a line naming it: its bytes (`picture cap:`), its
 * pixel size from the PNG's IHDR or the JPEG's frame header, or no PNG or JPEG at all (`picture:`); none when it is
 * within them. The gate checks the whole file besides (every PNG chunk, the JPEG's segments), so passing here is no
 * promise; it reads at most the file's first 4 MiB.
 */
function pictureRefusals(bytes: Buffer, limits: { max_bytes: number; max_width: number; max_height: number }): string[] {
  const n = (v: number): string => v.toLocaleString('en-US');
  const head = bytes.subarray(0, Math.min(bytes.length, 4 * 1024 * 1024));
  const size = pictureSize(head);
  const found: string[] = [];
  if (bytes.length > limits.max_bytes) found.push(`picture cap: entry.png is ${n(bytes.length)} bytes (max ${n(limits.max_bytes)})`);
  if (size === null) found.push(`picture: entry.png is neither a PNG nor a JPEG whose size can be read (by its first bytes, whatever its name says)`);
  else if (size.width > limits.max_width || size.height > limits.max_height) found.push(`picture cap: entry.png is ${size.width}x${size.height} pixels (max ${limits.max_width}x${limits.max_height})`);
  else if (size.width < 1 || size.height < 1) found.push(`picture cap: entry.png is ${size.width}x${size.height} pixels (min 1x1)`);
  if (found.length === 0) return [];
  const facts = size === null ? `${n(bytes.length)} bytes` : `${n(bytes.length)} bytes, ${size.width}x${size.height} pixels`;
  return [`main.ts: copied entry.png (${facts}), but the gate refuses it (${found.length === 1 ? '1 reason' : `${found.length} reasons`}):`, ...found.map((line) => `  ${line}`)];
}

/** A PNG's or a JPEG's width and height in pixels from its first bytes, or null when they are neither. */
function pictureSize(b: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const png = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && png.every((v, i) => b[i] === v) && String.fromCharCode(...b.subarray(12, 16)) === 'IHDR') return { width: u32(16), height: u32(20) };
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  // A JPEG: its segments walked to the first frame header (SOF0 to SOF15 but DHT, JPG and DAC).
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const m = b[at + 1]!;
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { width: u16(at + 7), height: u16(at + 5) };
    else if (m === 0xd9 || m === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
