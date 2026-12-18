import type {Source} from "./cleaner.js";
import {indentation, matchKey, position, range, type Unit} from "./text.js";

const SAME = /^\[identical to (.+)\]$/s;
const LIKE = /^\[like (.+), except:$/s;
const REPEATED = /^\[previous line repeated (\d+) more times?\]$/;
// The body is split at \n, so a line's text may still hold \r or another terminator: the patterns take any character (s).
const POSITION = String.raw`(lines? \d+(?:-\d+)?(?: sentence \d+)?)`;
const AFTER = new RegExp(String.raw`^ after ${POSITION}, new: (.*)$`, "s");
const BEFORE = new RegExp(String.raw`^ before ${POSITION}, new: (.*)$`, "s");
const MISSING = new RegExp(String.raw`^ ${POSITION} missing here: (.*)$`, "s");
const CHANGED = new RegExp(String.raw`^ ${POSITION}: (.*)$`, "s");

/** What decoded and original text are compared by: a match key's sentences, so a long line split into sentence
 * units compares the same as the whole line shown verbatim. */
function pieces(key: string): string[] {
  return key.split(/(?<=[.!?]) /);
}

function positions(source: Source): Map<string, number> {
  source.positions ??= new Map(source.units.map((unit, index) => [position(unit), index]));
  return source.positions;
}

/** The units a range names in a source, if the range is written exactly as the cleaner writes it. */
function span(source: Source, middle: string): {first: number; last: number} | null {
  let first: number | undefined;
  let last: number | undefined;
  const whole = /^lines? (\d+)(?:-(\d+))?$/.exec(middle);
  if (whole) {
    const a = Number(whole[1]);
    const b = Number(whole[2] ?? whole[1]);
    first = source.units.findIndex((unit) => unit.a === a);
    for (let index = source.units.length - 1; index >= 0; index--) {
      if (source.units[index].b === b) {
        last = index;
        break;
      }
    }
  } else {
    const ends = middle.split(" to ");
    if (ends.length !== 2) return null;
    first = positions(source).get(ends[0]);
    last = positions(source).get(ends[1]);
  }
  if (first === undefined || last === undefined || first < 0 || last < first) return null;
  return range(source.units[first], source.units[last]) === middle ? {first, last} : null;
}

/** The one source and units a reference names, or null when none or more than one fits. */
function resolve(text: string, sources: Source[]): {source: Source; first: number; last: number} | null {
  const found: {source: Source; first: number; last: number}[] = [];
  for (const source of sources) {
    const head = source.name ? `${source.name} ` : "";
    if (text.length < head.length + source.suffix.length || !text.startsWith(head) || !text.endsWith(source.suffix)) continue;
    const units = span(source, text.slice(head.length, text.length - source.suffix.length));
    if (units) found.push({source, ...units});
  }
  return found.length === 1 ? found[0] : null;
}

/** A word-diffed line ("indent words [-old-][+new+] words") as the new line's match key. */
function changed(text: string): string {
  const indent = indentation(text);
  const rest = text.slice(indent.length).replace(/\[-(.*?)-\]/g, "").replace(/\[\+(.*?)\+\]/g, "$1");
  return indent + rest.split(" ").filter(Boolean).join(" ");
}

/** A [like ..., except: ...] block's units with every listed difference applied, or null if a line of it is not
 * one the cleaner writes for that range. */
function like(found: {source: Source; first: number; last: number}, except: string[]): string[] | null {
  const units: Unit[] = found.source.units.slice(found.first, found.last + 1);
  const kept: (string[] | null)[] = units.map((unit) => pieces(unit.key));
  const after: string[][] = units.map(() => []);
  const before: string[][] = units.map(() => []);
  const at = (where: string) => {
    const index = positions(found.source).get(where);
    return index !== undefined && index >= found.first && index <= found.last ? index - found.first : -1;
  };
  for (const line of except) {
    let match: RegExpExecArray | null;
    if ((match = AFTER.exec(line))) {
      const index = at(match[1]);
      if (index < 0) return null;
      after[index].push(...pieces(matchKey(match[2])));
    } else if ((match = BEFORE.exec(line))) {
      const index = at(match[1]);
      if (index < 0) return null;
      before[index].push(...pieces(matchKey(match[2])));
    } else if ((match = MISSING.exec(line))) {
      const index = at(match[1]);
      if (index < 0 || units[index].text !== match[2]) return null;
      kept[index] = null;
    } else if ((match = CHANGED.exec(line))) {
      const index = at(match[1]);
      if (index < 0) return null;
      kept[index] = pieces(changed(match[2]));
    } else {
      return null;
    }
  }
  return units.flatMap((_, index) => [...before[index], ...(kept[index] ?? []), ...after[index]]);
}

/** The decoder: a cleaned body rebuilt, as match-key sentences, from its verbatim lines and the sources its
 * references name (`self` is the result's own lines, which "above" references name). A line that reads like a
 * reference but names no single source's range is taken as verbatim text, as the model would. */
export function decode(body: string, sources: Source[], self: Source): string[] {
  const all = [...sources, self];
  const lines = body.split("\n");
  const out: string[] = [];
  let previous: string[] | null = null;
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    let match: RegExpExecArray | null;
    if ((match = SAME.exec(line))) {
      const found = resolve(match[1], all);
      if (found) {
        out.push(...found.source.units.slice(found.first, found.last + 1).flatMap((unit) => pieces(unit.key)));
        previous = null;
        continue;
      }
    }
    if ((match = LIKE.exec(line))) {
      const end = lines.indexOf("]", i + 1);
      const found = resolve(match[1], all);
      const rebuilt = found && end > i ? like(found, lines.slice(i + 1, end)) : null;
      if (rebuilt) {
        out.push(...rebuilt);
        previous = null;
        i = end;
        continue;
      }
    }
    if ((match = REPEATED.exec(line)) && previous) {
      for (let r = 0; r < Number(match[1]); r++) out.push(...previous);
      previous = null;
      continue;
    }
    previous = pieces(matchKey(line));
    out.push(...previous);
  }
  return out;
}

function clip(text: string | undefined): string {
  if (text === undefined) return "nothing";
  return JSON.stringify(text.length > 80 ? `${text.slice(0, 77)}...` : text);
}

// A tool output's own line that reads like a tag (<result, </result>, <chunk, </chunk>, <same, <like, </like>),
// after any backslashes, gets one more backslash when wrapped, which decoding takes off again.
const TAG_LIKE = /^\\*<\/?(?:result|chunk|same|like)\b/;

export function escapeTags(text: string): string {
  return text.split("\n").map((line) => (TAG_LIKE.test(line) ? `\\${line}` : line)).join("\n");
}

function unescapeTag(line: string): string {
  return line.startsWith("\\") && TAG_LIKE.test(line) ? line.slice(1) : line;
}

const RESULT = /^<result id="\d+" cmd="[^"]*">$/s;
const CHUNK = /^<chunk id="([^"]+)">$/s;
const SAME_TAG = /^<same as="([^"]+)"(?: lines="(\d+)-(\d+)")?\/>$/s;
const LIKE_TAG = /^<like as="([^"]+)">$/s;

/** The chunks tagged references can name: one by id, or a span of one result's chunks in order. */
export interface Tags {
  chunk(id: string): Unit[] | null;
  span(from: string, to: string): Unit[] | null;
}

/** The units a tag's as="..." names: a chunk, or a span "first-last" (tried at each "-" when no chunk has that id). */
function named(as: string, tags: Tags): Unit[] | null {
  const chunk = tags.chunk(as);
  if (chunk) return chunk;
  for (let at = as.indexOf("-"); at > 0; at = as.indexOf("-", at + 1)) {
    const span = tags.span(as.slice(0, at), as.slice(at + 1));
    if (span) return span;
  }
  return null;
}

/** The tagged decoder: a <result> rebuilt, as match-key sentences, from its chunks written out (with their repeat
 * notes), <same> and <like> tags resolved against the chunks they name; a result with no chunk tags is its own text. */
export function decodeTagged(text: string, tags: Tags): string[] {
  const empty: Source = {order: 0, name: "", suffix: " above", units: []};
  const lines = text.split("\n");
  if (lines.length < 2 || !RESULT.test(lines[0]) || lines.at(-1) !== "</result>") return lines.flatMap((line) => pieces(matchKey(line)));
  const inner = lines.slice(1, -1);
  if (!inner.length || !(CHUNK.test(inner[0]) || SAME_TAG.test(inner[0]) || LIKE_TAG.test(inner[0]))) return inner.flatMap((line) => pieces(matchKey(unescapeTag(line))));
  const out: string[] = [];
  for (let i = 0; i < inner.length; i++) {
    const line = inner[i];
    let match: RegExpExecArray | null;
    if ((match = CHUNK.exec(line))) {
      const end = inner.indexOf("</chunk>", i + 1);
      if (end > i) {
        out.push(...decode(inner.slice(i + 1, end).map(unescapeTag).join("\n"), [], empty));
        i = end;
        continue;
      }
    } else if ((match = SAME_TAG.exec(line))) {
      const units = named(match[1], tags);
      const slice = units && match[2] ? units.slice(Number(match[2]) - 1, Number(match[3])) : units;
      if (slice && slice.length && (!match[2] || Number(match[3]) <= units!.length)) {
        out.push(...slice.flatMap((unit) => pieces(unit.key)));
        continue;
      }
    } else if ((match = LIKE_TAG.exec(line))) {
      const end = inner.indexOf("</like>", i + 1);
      const units = named(match[1], tags);
      const rebuilt = units && end > i ? like({source: {order: 0, name: match[1], suffix: "", units}, first: 0, last: units.length - 1}, inner.slice(i + 1, end)) : null;
      if (rebuilt) {
        out.push(...rebuilt);
        i = end;
        continue;
      }
    }
    out.push(...pieces(matchKey(unescapeTag(line))));
  }
  return out;
}

/** Throws, naming the result and the first place they differ, unless `got` (decoded) equals `list` (the result
 * after filler removal) by match keys: what every reference promises. */
function compare(ref: string, got: string[], list: Unit[]): void {
  const expected = list.flatMap((unit) => pieces(unit.key).map((piece) => ({piece, unit})));
  for (let at = 0; at < Math.max(expected.length, got.length); at++) {
    if (expected[at]?.piece === got[at]) continue;
    const where = at < expected.length ? position(expected[at].unit) : "its end";
    throw new Error(`the decoder rebuilt ${ref} differently from its cleaned text, at ${where}: expected ${clip(expected[at]?.piece)}, got ${clip(got[at])}`);
  }
}

/** The line modes' check: the body decodes, against the sources its references name, to `list`. */
export function verify(ref: string, body: string, list: Unit[], sources: Source[]): void {
  compare(ref, decode(body, sources, {order: sources.length, name: "", suffix: " above", units: list}), list);
}

/** The tagged mode's check: the <result> decodes, against the chunks its tags name, to `list`. */
export function verifyTagged(ref: string, text: string, list: Unit[], tags: Tags): void {
  compare(ref, decodeTagged(text, tags), list);
}
