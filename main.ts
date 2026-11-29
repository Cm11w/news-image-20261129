// News-image entry for 29 November 2026.
//
// The front page is rendered at build time by draw_entry.py (Pillow, run on
// the builder's machine) and shipped here as entry.png. This program only
// copies that PNG to the output directory, after checking it is a whole,
// valid 1024x1024 PNG under 1 MiB. Node 22, standard library only: no
// network, no dependencies, no writes besides the single copy.
//
// Run locally with:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { createHash } from "node:crypto";
import { closeSync, copyFileSync, fstatSync, mkdirSync, openSync, readFileSync, readSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576; // 1 MiB, the gate's cap
const WANT_WIDTH = 1024;
const WANT_HEIGHT = 1024;

const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

// CRC-32 (IEEE, the one PNG chunks carry), computed from a table built here
// so the program needs nothing beyond the standard library.
const CRC_TABLE: number[] = (() => {
  const table: number[] = [];
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table.push(c >>> 0);
  }
  return table;
})();

function crc32(buf: Buffer, start: number, end: number): number {
  let c = 0xffffffff;
  for (let i = start; i < end; i++) {
    c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

// Walk every PNG chunk, checking its length, its CRC and the order the
// format demands, so a truncated or corrupted file can never be shipped.
function checkPng(buf: Buffer): { width: number; height: number } {
  if (buf.length < 8) throw new Error("file too short to be a PNG");
  for (let i = 0; i < 8; i++) {
    if (buf[i] !== PNG_SIGNATURE[i]) throw new Error("not a PNG file");
  }
  let off = 8;
  let seenIhdr = false;
  let seenIend = false;
  let width = 0;
  let height = 0;
  let first = true;
  while (off + 12 <= buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.toString("ascii", off + 4, off + 8);
    const dataStart = off + 8;
    const dataEnd = dataStart + len;
    if (dataEnd + 4 > buf.length) throw new Error(`chunk ${type} overruns file`);
    const stored = buf.readUInt32BE(dataEnd);
    if (crc32(buf, off + 4, dataEnd) !== stored) {
      throw new Error(`chunk ${type} has a bad CRC`);
    }
    if (first && type !== "IHDR") throw new Error("first chunk is not IHDR");
    first = false;
    if (type === "IHDR") {
      if (seenIhdr) throw new Error("duplicate IHDR");
      seenIhdr = true;
      width = buf.readUInt32BE(dataStart);
      height = buf.readUInt32BE(dataStart + 4);
    }
    if (type === "IEND") {
      if (len !== 0) throw new Error("IEND carries data");
      seenIend = true;
      off = dataEnd + 4;
      break;
    }
    off = dataEnd + 4;
  }
  if (!seenIhdr) throw new Error("no IHDR chunk");
  if (!seenIend) throw new Error("no IEND chunk: file is truncated");
  if (off !== buf.length) throw new Error("trailing bytes after IEND");
  return { width, height };
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const src = join(here, "entry.png");
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
  const png = readFileSync(src);
  if (png.length > MAX_BYTES) {
    throw new Error(`entry.png is ${png.length} bytes, over the 1 MiB cap`);
  }
  const { width, height } = checkPng(png);
  if (width !== WANT_WIDTH || height !== WANT_HEIGHT) {
    throw new Error(`entry.png is ${width}x${height}, want 1024x1024`);
  }
  // Confirm the copy lands whole: read the written file back and compare
  // its size, its first bytes and its SHA-256 against the source before
  // declaring success, so a partial write can never pass as an entry.
  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, "entry.png");
  copyFileSync(src, dest);
  const copied = readFileSync(dest);
  if (copied.length !== png.length) {
    throw new Error(`copied ${copied.length} bytes, expected ${png.length}`);
  }
  const wantHash = createHash("sha256").update(png).digest("hex");
  const gotHash = createHash("sha256").update(copied).digest("hex");
  if (gotHash !== wantHash) {
    throw new Error(`copy hash ${gotHash} does not match ${wantHash}`);
  }
  const fd = openSync(dest, "r");
  try {
    const { size } = fstatSync(fd);
    if (size !== png.length) {
      throw new Error(`copied ${size} bytes, expected ${png.length}`);
    }
    const head = Buffer.alloc(8);
    if (readSync(fd, head, 0, 8, 0) !== 8) {
      throw new Error("could not re-read the copied file");
    }
    for (let i = 0; i < 8; i++) {
      if (head[i] !== PNG_SIGNATURE[i]) throw new Error("copy is not a PNG");
    }
  } finally {
    closeSync(fd);
  }
  console.log(`wrote ${dest} (${png.length} bytes, ${width}x${height})`);
}

main();
