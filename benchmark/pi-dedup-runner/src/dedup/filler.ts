import {PARAMETERS} from "./config.js";
import {type Line, stripAnsi} from "./text.js";

/** F1, terminal noise, for any tool result: ANSI codes, carriage-return redraws (only the text after a line's last
 * \r stays; a CRLF ending is just an ending), trailing whitespace, and 3 or more blank lines in a row as one. */
export function terminal(raw: string): Line[] {
  const lines: Line[] = [];
  raw.split("\n").forEach((line, index) => {
    let text = stripAnsi(line.endsWith("\r") ? line.slice(0, -1) : line);
    text = text.slice(text.lastIndexOf("\r") + 1).replace(/\s+$/, "");
    lines.push({text, a: index + 1, b: index + 1});
  });
  const kept: Line[] = [];
  for (let i = 0; i < lines.length; ) {
    let j = i;
    while (j < lines.length && lines[j].text === "") j++;
    if (j - i >= 3) {
      kept.push({text: "", a: lines[i].a, b: lines[j - 1].b});
      i = j;
    } else {
      kept.push(lines[i]);
      i++;
    }
  }
  return kept;
}

const TIMING = /^(\d{1,2}:\d{2}(?::\d{2})?[.,]\d{3})\s+-->\s+\d{1,2}:\d{2}(:\d{2})?[.,]\d{3}/;
const SPEAKER_LINE = /^(\[?(\d{1,2}:\d{2}(?::\d{2})?)\]?\s*)?([A-Z][\w .'-]{0,40}):\s/;
const FILLERS = new Set(["um", "umm", "uh", "uhh", "er", "erm", "ah", "hmm"]);

interface Cue {
  time: string;
  speaker: string;
  text: string;
  a: number;
  b: number;
}

type Item = {line: Line} | {cue: Cue};

/** One speaker's consecutive cues, each piece a cue's time and what it adds. */
interface Turn {
  speaker: string;
  pieces: {time: string; text: string}[];
  a: number;
  b: number;
}

/** A cue time as hh:mm:ss. */
function clock(time: string): string {
  const parts = time.split(/[.,]/)[0].split(":");
  while (parts.length < 3) parts.unshift("0");
  return parts.map((part) => part.padStart(2, "0")).join(":");
}

/** The kind of transcript the lines are, if any: WebVTT or SRT cues, or speaker lines. */
function detect(lines: Line[]): "cues" | "speakers" | null {
  const filled = lines.filter((line) => line.text.trim());
  if (filled.length && /^WEBVTT\b/.test(filled[0].text.trim())) return "cues";
  if (lines.filter((line) => TIMING.test(line.text.trim())).length >= 3) return "cues";
  let srt = 0;
  for (let i = 0; i + 1 < lines.length; i++) if (/^\d+$/.test(lines[i].text.trim()) && TIMING.test(lines[i + 1].text.trim())) srt++;
  if (srt >= 3) return "cues";
  if (filled.length && filled.filter((line) => SPEAKER_LINE.test(line.text)).length >= 0.6 * filled.length) return "speakers";
  return null;
}

/** A cue's text and speaker: from <v Name> or a leading "Name: ", with any other tag removed. */
function spoken(text: string): {speaker: string; text: string} {
  const voice = /<v(?:\.[\w.]+)?\s+([^>]+)>/.exec(text);
  if (voice) return {speaker: voice[1].trim(), text: text.replace(/<[^>]+>/g, "").trim()};
  const bare = text.replace(/<[^>]+>/g, "").trim();
  const named = /^([A-Z][\w .'-]{0,40}):\s(.*)$/.exec(bare);
  return named ? {speaker: named[1], text: named[2]} : {speaker: "", text: bare};
}

/** WebVTT or SRT: the header, NOTE, STYLE and REGION blocks and cue numbers dropped; a block that is no cue kept. */
function cues(lines: Line[]): Item[] {
  const items: Item[] = [];
  for (let i = 0; i < lines.length; ) {
    if (!lines[i].text.trim()) {
      items.push({line: lines[i]});
      i++;
      continue;
    }
    let j = i;
    while (j < lines.length && lines[j].text.trim()) j++;
    const block = lines.slice(i, j);
    const head = block[0].text.trim();
    const timing = block.findIndex((line) => TIMING.test(line.text.trim()));
    if (/^WEBVTT\b/.test(head) || /^(NOTE|STYLE|REGION)\b/.test(head)) {
      // Dropped: its raw lines are in no display line.
    } else if (timing === 0 || timing === 1) {
      const {speaker, text} = spoken(block.slice(timing + 1).map((line) => line.text.trim()).join(" "));
      items.push({cue: {time: clock(TIMING.exec(block[timing].text.trim())![1]), speaker, text, a: block[0].a, b: block[block.length - 1].b}});
    } else {
      items.push(...block.map((line) => ({line})));
    }
    i = j;
  }
  return items;
}

/** Speaker lines: each starts a cue, a following line that is no speaker line continues it. */
function speakers(lines: Line[]): Item[] {
  const items: Item[] = [];
  let last: Cue | null = null;
  for (const line of lines) {
    const match = SPEAKER_LINE.exec(line.text);
    if (match) {
      last = {time: match[2] ? clock(match[2]) : "", speaker: match[3], text: line.text.slice(match[0].length).trim(), a: line.a, b: line.b};
      items.push({cue: last});
    } else if (last && line.text.trim()) {
      last.text += ` ${line.text.trim()}`;
      last.b = line.b;
    } else {
      if (!line.text.trim()) last = null;
      items.push({line});
    }
  }
  return items;
}

/** Speech disfluencies (um, uh, ... with one adjacent comma; uh-huh and mm-hmm stay), a word repeated in a row
 * as one, and a partial-word restart ("w- we") dropped. Only characters are removed. */
export function fluent(text: string): string {
  const kept: string[] = [];
  for (const token of text.split(/\s+/).filter(Boolean)) {
    const filler = /^([A-Za-z]+)([,.!?;:]*)$/.exec(token);
    if (filler && FILLERS.has(filler[1].toLowerCase())) {
      const rest = filler[2].replace(/^,/, "");
      if (rest && kept.length) kept[kept.length - 1] += rest;
      continue;
    }
    if (kept.length && token.toLowerCase() === kept[kept.length - 1].toLowerCase()) continue;
    kept.push(token);
  }
  return kept.join(" ").replace(/\b(\w{1,3})-\s+(?=\1)/gi, "");
}

/** F2, for a result detected as a transcript (WebVTT, SRT or speaker lines): disfluencies and stutters gone, the
 * words a rolling caption repeats from the speaker's previous cue dropped, blank lines dropped, and consecutive cues
 * of one named speaker merged into one turn, written "[hh:mm:ss] Name: text" with its first cue's time
 * (transcript_timestamps). Null for any other text, which keeps every word and time. */
export function transcript(lines: Line[]): Line[] | null {
  const kind = detect(lines);
  if (!kind) return null;
  const turns: (Line | Turn)[] = [];
  let previous: Cue | null = null;
  for (const item of kind === "cues" ? cues(lines) : speakers(lines)) {
    if (!("cue" in item)) {
      if (item.line.text.trim()) {
        previous = null;
        turns.push(item.line);
      }
      continue;
    }
    const cue = item.cue;
    const said = fluent(cue.text);
    let tokens = said.split(" ").filter(Boolean);
    if (previous && previous.speaker === cue.speaker) {
      const before = fluent(previous.text).split(" ");
      for (let w = Math.min(before.length, tokens.length); w >= 3; w--) {
        if (before.slice(-w).join(" ").toLowerCase() === tokens.slice(0, w).join(" ").toLowerCase()) {
          tokens = tokens.slice(w);
          break;
        }
      }
    }
    previous = cue;
    const piece = {time: cue.time, text: tokens.join(" ")};
    const last = turns.at(-1);
    if (last && "pieces" in last && (!piece.text || (cue.speaker && last.speaker === cue.speaker))) {
      if (piece.text) last.pieces.push(piece);
      last.b = cue.b;
    } else if (piece.text) {
      turns.push({speaker: cue.speaker, pieces: [piece], a: cue.a, b: cue.b});
    } else if (last) {
      // A caption that only repeated the line before it: its raw lines go with that line.
      turns[turns.length - 1] = {...last, b: cue.b};
    }
  }
  return turns.map((turn) => {
    if (!("pieces" in turn)) return turn;
    const name = turn.speaker ? `${turn.speaker}: ` : "";
    const stamp = (time: string) => (time && PARAMETERS.transcript_timestamps !== "none" ? `[${time}] ` : "");
    const text = PARAMETERS.transcript_timestamps === "all"
      ? turn.pieces.map((piece, index) => `${stamp(piece.time)}${index ? "" : name}${piece.text}`).join(" ")
      : `${stamp(turn.pieces[0].time)}${name}${turn.pieces.map((piece) => piece.text).join(" ")}`;
    return {text, a: turn.a, b: turn.b};
  });
}
