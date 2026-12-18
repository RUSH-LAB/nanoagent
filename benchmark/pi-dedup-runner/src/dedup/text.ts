import {PARAMETERS} from "./config.js";

/** A token estimate, for decisions and statistics only: the proxy reports the real counts. */
export function est(text: string): number {
  return Math.ceil(text.length / 4);
}

// CSI, OSC and two-character escape sequences.
const ANSI = /\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-Z\\-_]/g;

export function stripAnsi(text: string): string {
  return text.replace(ANSI, "");
}

/** A line as shown to the model, with the span of raw lines (1-based, inclusive) it came from. */
export interface Line {
  text: string;
  a: number;
  b: number;
}

/** What matching works on: a whole line, or one sentence of a long line (sub 1..subs; 0 for a whole line). */
export interface Unit {
  key: string;
  text: string;
  a: number;
  b: number;
  line: number;
  sub: number;
  subs: number;
}

/** A line's match key: no ANSI codes, no leading email-quote markers, its leading indentation as it is (so a
 * re-indented line of code never matches), whitespace runs after it as one space, no trailing whitespace; a blank
 * line's key is empty. Case, digits and punctuation stay, so two log lines differing only in their time never match. */
export function matchKey(text: string): string {
  const unquoted = stripAnsi(text).replace(/^(\s*>)+\s?/, "");
  const indent = indentation(unquoted);
  const rest = unquoted.slice(indent.length).replace(/[ \t]+/g, " ").trimEnd();
  return rest ? indent + rest : "";
}

export function indentation(text: string): string {
  return /^[ \t]*/.exec(text)![0];
}

/** A line too short to start a reference (blank, "}", "--"), by its text after the indentation. */
export function trivial(unit: Unit): boolean {
  return unit.key.trimStart().length < 4;
}

export function rawLines(text: string): Line[] {
  return text.split("\n").map((line, index) => ({text: line, a: index + 1, b: index + 1}));
}

/** The units of display lines: a line longer than long_line_chars is split into its sentences. */
export function units(lines: Line[]): Unit[] {
  const found: Unit[] = [];
  lines.forEach((line, index) => {
    const sentences = line.text.length > PARAMETERS.long_line_chars ? line.text.split(/(?<=[.!?])\s+/) : [line.text];
    const subs = sentences.length > 1 ? sentences.length : 0;
    sentences.forEach((sentence, at) => {
      found.push({key: matchKey(sentence), text: sentence, a: line.a, b: line.b, line: index, sub: subs ? at + 1 : 0, subs});
    });
  });
  return found;
}

/** Where a unit is, in raw line numbers. */
export function position(unit: Unit): string {
  return `${unit.a === unit.b ? `line ${unit.a}` : `lines ${unit.a}-${unit.b}`}${unit.sub ? ` sentence ${unit.sub}` : ""}`;
}

/** Where a run of units is: whole raw lines as "lines a-b", else from a sentence to a sentence. */
export function range(first: Unit, last: Unit): string {
  const partial = first.sub > 1 || (last.sub > 0 && last.sub < last.subs);
  if (!partial) return first.a === last.b ? `line ${first.a}` : `lines ${first.a}-${last.b}`;
  return `${position(first)} to ${position(last)}`;
}

export function words(text: string): string[] {
  return text.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? [];
}

/** MurmurHash3 (x86, 32-bit) of a string's UTF-8 bytes. */
export function murmur3(text: string | Uint8Array, seed: number): number {
  const bytes = typeof text === "string" ? Buffer.from(text, "utf8") : text;
  let h = seed >>> 0;
  const blocks = bytes.length >> 2;
  for (let i = 0; i < blocks; i++) {
    let k = bytes[i * 4] | (bytes[i * 4 + 1] << 8) | (bytes[i * 4 + 2] << 16) | (bytes[i * 4 + 3] << 24);
    k = Math.imul(k, 0xcc9e2d51);
    k = (k << 15) | (k >>> 17);
    k = Math.imul(k, 0x1b873593);
    h ^= k;
    h = (h << 13) | (h >>> 19);
    h = (Math.imul(h, 5) + 0xe6546b64) | 0;
  }
  let k = 0;
  const tail = blocks * 4;
  switch (bytes.length & 3) {
    case 3:
      k ^= bytes[tail + 2] << 16;
    // falls through
    case 2:
      k ^= bytes[tail + 1] << 8;
    // falls through
    case 1:
      k ^= bytes[tail];
      k = Math.imul(k, 0xcc9e2d51);
      k = (k << 15) | (k >>> 17);
      k = Math.imul(k, 0x1b873593);
      h ^= k;
  }
  h ^= bytes.length;
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return h >>> 0;
}
