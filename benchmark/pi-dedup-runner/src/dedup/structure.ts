import {PARAMETERS} from "./config.js";
import {est, indentation, type Line, matchKey, murmur3} from "./text.js";

/** A named part of a tool result for the tagged mode: display lines [from, to), its id within the result, and the
 * name later results' parts are matched by (a JSON key, "status"; empty when it has none). */
export interface Part {
  id: string;
  name: string;
  from: number;
  to: number;
}

function size(lines: Line[], from: number, to: number): number {
  return est(lines.slice(from, to).map((line) => line.text).join("\n"));
}

function blank(lines: Line[], from: number, to: number): boolean {
  return lines.slice(from, to).every((line) => !line.text.trim());
}

/** Content-defined chunks of lines [from, to), as the line modes cut them: a chunk ends after a line whose key
 * hash is 0 mod M once it has chunk_min_lines, or at chunk_max_lines or chunk_max_tokens. */
function cdc(lines: Line[], from: number, to: number): [number, number][] {
  const found: [number, number][] = [];
  let start = from;
  let tokens = 0;
  for (let i = from; i < to; i++) {
    tokens += est(lines[i].text);
    const length = i - start + 1;
    if ((length >= PARAMETERS.chunk_min_lines && murmur3(matchKey(lines[i].text), 0) % PARAMETERS.M === 0) || length >= PARAMETERS.chunk_max_lines || tokens >= PARAMETERS.chunk_max_tokens) {
      found.push([start, i + 1]);
      start = i + 1;
      tokens = 0;
    }
  }
  if (start < to) found.push([start, to]);
  return found;
}

/** A part over chunk_max_tokens cut into content-defined chunks <id>.1, <id>.2, ... */
function bounded(lines: Line[], part: Part): Part[] {
  if (size(lines, part.from, part.to) <= PARAMETERS.chunk_max_tokens) return [part];
  return cdc(lines, part.from, part.to).map(([from, to], index) => ({id: `${part.id}.${index + 1}`, name: "", from, to}));
}

function word(text: string): string {
  return text.replace(/[^A-Za-z0-9_]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 24) || "_";
}

function slug(text: string): string {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 24) || "section";
}

const FIELD = /^\s*"((?:[^"\\]|\\.)*)"\s*:/;

/** The fields of a pretty-printed JSON object on lines [from, to) (its opening line ends with "{", its last line is
 * its "}"), each with the lines it spans; the opening line goes with the first field, the closing with the last. */
function fields(lines: Line[], from: number, to: number): {key: string; from: number; to: number}[] | null {
  if (to - from < 3) return null;
  const indent = indentation(lines[from + 1].text);
  if (!FIELD.test(lines[from + 1].text) || indent.length <= indentation(lines[from].text).length) return null;
  const starts: {key: string; at: number}[] = [];
  for (let i = from + 1; i < to - 1; i++) {
    const match = FIELD.exec(lines[i].text);
    if (match && indentation(lines[i].text) === indent) starts.push({key: match[1], at: i});
  }
  return starts.map((start, index) => ({key: start.key, from: index ? start.at : from, to: index + 1 < starts.length ? starts[index + 1].at : to}));
}

/** One part per field of the object on lines [from, to), named by its key; consecutive fields under
 * tag_small_field_tokens grouped into one part ("head" for a first group of several, else the first field's key);
 * a field over chunk_max_tokens split one level deeper (<key>.<subkey>) when its value is an object, else into
 * content-defined chunks. */
function objectParts(lines: Line[], from: number, to: number, prefix: string): Part[] | null {
  const found = fields(lines, from, to);
  if (!found) return null;
  const parts: Part[] = [];
  let group: typeof found = [];
  const flush = () => {
    if (!group.length) return;
    const name = group.length > 1 && group[0].from === from ? "head" : word(group[0].key);
    parts.push({id: prefix + name, name, from: group[0].from, to: group.at(-1)!.to});
    group = [];
  };
  for (const field of found) {
    const tokens = size(lines, field.from, field.to);
    if (tokens < PARAMETERS.tag_small_field_tokens) {
      group.push(field);
      continue;
    }
    flush();
    const name = word(field.key);
    const part = {id: prefix + name, name, from: field.from, to: field.to};
    if (tokens <= PARAMETERS.chunk_max_tokens) {
      parts.push(part);
      continue;
    }
    // The field's own lines, without a leading "{" that belongs to the enclosing object.
    const own = field.from === from ? from + 1 : field.from;
    const closes = field.to === to ? to - 1 : field.to;
    const inner = lines[own].text.trimEnd().endsWith("{") && /^\s*}/.test(lines[closes - 1].text) ? objectParts(lines, own, closes, `${part.id}.`) : null;
    if (inner) {
      inner[0].from = field.from;
      inner.at(-1)!.to = field.to;
      parts.push(...inner.flatMap((each) => bounded(lines, each)));
    } else {
      parts.push(...bounded(lines, part));
    }
  }
  flush();
  return parts;
}

/** The JSON objects of the lines: a line "{" at the start of a line, through the first "}" line after it, that
 * parses as a JSON object. */
function jsonBlocks(lines: Line[]): [number, number][] {
  const found: [number, number][] = [];
  for (let i = 0; i < lines.length; i++) {
    if (lines[i].text.trimEnd() !== "{") continue;
    for (let j = i + 1; j < lines.length; j++) {
      if (lines[j].text.trimEnd() !== "}") continue;
      try {
        JSON.parse(lines.slice(i, j + 1).map((line) => line.text).join("\n"));
        found.push([i, j + 1]);
        i = j;
      } catch {
        // Not one object: try the next "{" line.
      }
      break;
    }
  }
  return found;
}

const MAIL_FIELD = /^(?:From|To|Cc|Bcc|Reply-To|Date|Sent|Subject):\s/;
// Lines that introduce a quote: "On ... wrote:" above > lines, and an Outlook-style quote's first line, after which
// the rest of the message is the quote.
const WROTE = /^On .+ wrote:\s*$/;
const ORIGINAL = /^(?:-{2,}\s*Original Message\s*-{2,}|_{10,})\s*$/;

/** An email thread's messages and quoted blocks. A message starts at a header block (two or more consecutive header
 * lines, one of them From:) not right after an Outlook-style quote's first line (that is the quote's own header);
 * what comes before the first message is "pre". Within a message, a quote is a run of > lines with the "On ...
 * wrote:" line above it, or everything from an Outlook-style quote's first line on; blank lines go with the part
 * before them. */
function emailParts(lines: Line[]): Part[] | null {
  const starts: number[] = [];
  for (let i = 0; i < lines.length; i++) {
    if (!MAIL_FIELD.test(lines[i].text) || (i > 0 && MAIL_FIELD.test(lines[i - 1].text))) continue;
    let j = i;
    while (j < lines.length && MAIL_FIELD.test(lines[j].text)) j++;
    const block = lines.slice(i, j).map((line) => line.text);
    if (j - i >= 2 && block.some((text) => text.startsWith("From:")) && !(i > 0 && ORIGINAL.test(lines[i - 1].text))) starts.push(i);
  }
  if (!starts.length) return null;
  const parts: Part[] = starts[0] > 0 ? [{id: "pre", name: "", from: 0, to: starts[0]}] : [];
  const quote = (i: number) => lines[i].text.trimStart().startsWith(">");
  const opens = (i: number, end: number) => quote(i) || ORIGINAL.test(lines[i].text) || (WROTE.test(lines[i].text) && i + 1 < end && quote(i + 1));
  starts.forEach((start, m) => {
    const end = m + 1 < starts.length ? starts[m + 1] : lines.length;
    let quotes = 0;
    let pieces = 0;
    for (let i = start; i < end; ) {
      const quoted = opens(i, end);
      let j = i + 1;
      if (ORIGINAL.test(lines[i].text)) j = end;
      else if (quoted) while (j < end && quote(j)) j++;
      else while (j < end && !opens(j, end)) j++;
      if (!quoted && blank(lines, i, j) && parts.length) parts.at(-1)!.to = j;
      else if (quoted) parts.push({id: `m${m + 1}.q${++quotes}`, name: "", from: i, to: j});
      else parts.push({id: ++pieces > 1 ? `m${m + 1}.${pieces}` : `m${m + 1}`, name: "", from: i, to: j});
      i = j;
    }
  });
  return parts;
}

const CODE = /[;{}]\s*$|^\s*(?:def|class|import|from|function|const|let|var|return|if|elif|else|for|while|try|except|public|private|#include)\b/;

/** Prose or Markdown: few code-like lines, and lines of several words on average. */
function prose(lines: Line[]): boolean {
  const filled = lines.filter((line) => line.text.trim());
  if (!filled.length) return false;
  const code = filled.filter((line) => CODE.test(line.text) || (/^\s{2,}\S/.test(line.text) && !/^\s*(?:[-*+]|\d+\.)\s/.test(line.text))).length;
  const words = filled.reduce((total, line) => total + line.text.trim().split(/\s+/).length, 0);
  return code / filled.length < 0.2 && words / filled.length >= 5;
}

/** Markdown sections (a heading through the line before the next), or prose paragraphs (blank lines going with
 * the paragraph before them). */
function textParts(lines: Line[]): Part[] | null {
  if (!prose(lines)) return null;
  const headings = lines.flatMap((line, index) => (/^#{1,6}\s+\S/.test(line.text) ? [index] : []));
  const parts: Part[] = [];
  if (headings.length) {
    if (headings[0] > 0) parts.push({id: "intro", name: "intro", from: 0, to: headings[0]});
    headings.forEach((at, index) => {
      const name = slug(lines[at].text.replace(/^#+\s*/, ""));
      parts.push({id: name, name, from: at, to: index + 1 < headings.length ? headings[index + 1] : lines.length});
    });
    return parts;
  }
  for (let i = 0; i < lines.length; ) {
    let j = i;
    while (j < lines.length && lines[j].text.trim()) j++;
    while (j < lines.length && !lines[j].text.trim()) j++;
    if (blank(lines, i, j) && parts.length) parts.at(-1)!.to = j;
    else parts.push({id: `p${parts.length + 1}`, name: "", from: i, to: j});
    i = j;
  }
  return parts.length >= 2 ? parts : null;
}

/** A tool result's display lines as parts, by its own structure where it is detected (JSON objects, a transcript,
 * an email thread, Markdown, prose), else as content-defined chunks numbered 1, 2, ...; a structured part over
 * chunk_max_tokens goes on as content-defined chunks <id>.1, <id>.2, ... Ids are unique within the result. */
export function structure(lines: Line[], isTranscript: boolean): Part[] {
  let parts: Part[];
  const blocks = jsonBlocks(lines);
  if (isTranscript) {
    parts = lines.map((_, index) => ({id: `t${index + 1}`, name: "", from: index, to: index + 1}));
  } else if (blocks.length) {
    // Segments: the JSON objects and the text between them; blank text goes with the segment before it.
    const segments: {from: number; to: number; end: number; json: boolean}[] = [];
    let at = 0;
    for (const [from, to] of [...blocks, [lines.length, lines.length]]) {
      if (from > at) {
        if (blank(lines, at, from) && segments.length) segments.at(-1)!.to = from;
        else segments.push({from: at, to: from, end: from, json: false});
      }
      if (to > from) segments.push({from, to, end: to, json: true});
      at = to;
    }
    const several = segments.length > 1;
    parts = segments.flatMap((segment, index) => {
      const prefix = several ? `${index + 1}.` : "";
      if (segment.json) {
        const found = objectParts(lines, segment.from, segment.end, prefix);
        if (found) {
          found.at(-1)!.to = segment.to;
          return found;
        }
      }
      const chunks = cdc(lines, segment.from, segment.to);
      return chunks.map(([from, to], k) => ({id: several ? (chunks.length > 1 ? `${index + 1}.${k + 1}` : `${index + 1}`) : `${k + 1}`, name: "", from, to}));
    });
  } else {
    parts = emailParts(lines) ?? textParts(lines) ?? cdc(lines, 0, lines.length).map(([from, to], k) => ({id: `${k + 1}`, name: "", from, to}));
  }
  parts = parts.flatMap((part) => bounded(lines, part));
  const seen = new Map<string, number>();
  for (const part of parts) {
    const count = (seen.get(part.id) ?? 0) + 1;
    seen.set(part.id, count);
    if (count > 1) part.id = `${part.id}_${count}`;
  }
  return parts;
}
