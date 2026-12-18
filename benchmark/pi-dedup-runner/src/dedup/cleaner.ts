import type {AgentMessage, AgentTool} from "@earendil-works/pi-agent-core";
import type {ImageContent, TextContent, ToolResultMessage} from "@earendil-works/pi-ai";
import {appendFileSync, writeFileSync} from "node:fs";
import {join} from "node:path";
import {type Mode, PARAMETERS} from "./config.js";
import {escapeTags, type Tags, verify, verifyTagged} from "./decode.js";
import {diff, type Op, wordDiff, wordJaccard} from "./diff.js";
import {type Documents, documents} from "./documents.js";
import {terminal, transcript} from "./filler.js";
import {structure} from "./structure.js";
import {est, indentation, type Line, murmur3, position, range, rawLines, trivial, type Unit, units, words} from "./text.js";

/** Text the model has seen that a later tool result can point to: an earlier result (#N), the user's message, a
 * text the model sent as a tool call's argument, or the earlier lines of the result being cleaned ("" name). */
export interface Source {
  order: number;
  name: string;
  suffix: string;
  units: Unit[];
  // Each unit's index by its position as written ("line 5 sentence 2"), made when the decoder first needs it.
  positions?: Map<string, number>;
}

interface Chunk {
  source: Source;
  start: number;
  end: number;
  shingles: Set<string>;
}

/** Where R2 finds earlier chunks that a new chunk may nearly repeat. MinHash/LSH is the one now; a source matching
 * by meaning can be added beside it. A candidate only chooses what to diff against: the diff is exact. */
interface CandidateSource {
  add(chunk: Chunk): void;
  candidates(chunk: Chunk): Chunk[];
}

class MinHashLsh implements CandidateSource {
  private buckets = new Map<string, Chunk[]>();

  add(chunk: Chunk): void {
    for (const key of this.keys(chunk)) {
      const bucket = this.buckets.get(key);
      if (bucket) bucket.push(chunk);
      else this.buckets.set(key, [chunk]);
    }
  }

  /** The indexed chunks sharing a band with `chunk`, in the order they were indexed. */
  candidates(chunk: Chunk): Chunk[] {
    const found = new Set<Chunk>();
    for (const key of this.keys(chunk)) for (const other of this.buckets.get(key) ?? []) found.add(other);
    return [...found].sort((a, b) => a.source.order - b.source.order || a.start - b.start);
  }

  private keys(chunk: Chunk): string[] {
    if (!chunk.shingles.size) return [];
    const signature = new Array<number>(PARAMETERS.num_perm).fill(0xffffffff);
    for (const shingle of chunk.shingles) {
      const bytes = Buffer.from(shingle, "utf8");
      for (let p = 0; p < PARAMETERS.num_perm; p++) signature[p] = Math.min(signature[p], murmur3(bytes, p + 1));
    }
    return Array.from({length: PARAMETERS.bands}, (_, band) => `${band}:${signature.slice(band * PARAMETERS.rows, (band + 1) * PARAMETERS.rows).join(",")}`);
  }
}

/** A piece of a cleaned result: units shown as they are, or a reference block standing for `covered` (an exact
 * reference is a block listing no difference). */
type Piece = {verbatim: Unit[]} | {near: Near; covered: Unit[]};

interface Near {
  source: Source;
  start: number;
  end: number;
  except: string[];
  jaccard: number;
}

/** A chunk the tagged mode wrote out, which later <same> and <like> point to: its units numbered by its own lines. */
interface Tag {
  id: string;
  name: string;
  result: number;
  units: Unit[];
  keys: string[];
  shingles: Set<string>;
}

interface Stats {
  ref: string;
  tool_call_id: string;
  tool: string;
  eligible: boolean;
  raw_chars: number;
  raw_est: number;
  shown_est: number;
  filler_removed_est: number;
  exact_runs: number;
  exact_lines: number;
  near_blocks: number;
  near_lines: number;
  near_jaccard: number[];
  rle_lines: number;
  ms: number;
  // Tagged mode only: the estimated tokens of its <result> and <chunk> tags.
  tag_est?: number;
}

const TOTALS = ["raw_chars", "raw_est", "shown_est", "filler_removed_est", "exact_runs", "exact_lines", "near_blocks", "near_lines", "rle_lines"] as const;

function joined(covered: Unit[]): string {
  return covered.map((unit) => unit.text).join("\n");
}

function windowKey(list: Unit[], at: number): string {
  return list.slice(at, at + PARAMETERS.k).map((unit) => unit.key).join("\n");
}

function shingles(list: Unit[]): Set<string> {
  const found = words(joined(list));
  const size = found.length < PARAMETERS.shingle_k ? 1 : PARAMETERS.shingle_k;
  const set = new Set<string>();
  for (let i = 0; i + size <= found.length; i++) set.add(found.slice(i, i + size).join(" "));
  return set;
}

function jaccard(a: Set<string>, b: Set<string>): number {
  let shared = 0;
  for (const item of a) if (b.has(item)) shared++;
  return shared / (a.size + b.size - shared || 1);
}

/** Content-defined chunks of list[start, end): a chunk ends after a line whose key hash is 0 mod M once it has
 * chunk_min_lines, or at chunk_max_lines or chunk_max_tokens, so an edit moves boundaries only near it. */
function chunks(list: Unit[], start: number, end: number): [number, number][] {
  const found: [number, number][] = [];
  let from = start;
  let tokens = 0;
  for (let i = start; i < end; i++) {
    tokens += est(list[i].text);
    const length = i - from + 1;
    if ((length >= PARAMETERS.chunk_min_lines && murmur3(list[i].key, 0) % PARAMETERS.M === 0) || length >= PARAMETERS.chunk_max_lines || tokens >= PARAMETERS.chunk_max_tokens) {
      found.push([from, i + 1]);
      from = i + 1;
      tokens = 0;
    }
  }
  if (from < end) found.push([from, end]);
  return found;
}

function reference(source: Source, first: number, last: number): string {
  return `${source.name ? `${source.name} ` : ""}${range(source.units[first], source.units[last])}${source.suffix}`;
}

function clip(text: string, length: number): string {
  return text.length > length ? `${text.slice(0, length - 3)}...` : text;
}

/** A command's parts split at && and ; outside quotes. */
function chain(text: string): string[] {
  const parts: string[] = [];
  let quote = "";
  let from = 0;
  for (let i = 0; i < text.length; i++) {
    const char = text[i];
    if (quote) {
      if (char === quote) quote = "";
    } else if (char === '"' || char === "'") {
      quote = char;
    } else if (char === ";" || (char === "&" && text[i + 1] === "&")) {
      parts.push(text.slice(from, i));
      from = i + (char === ";" ? 1 : 2);
      i = from - 1;
    }
  }
  parts.push(text.slice(from));
  return parts;
}

/** A path as its file name. */
function fileName(path: string): string {
  return path.slice(path.lastIndexOf("/") + 1);
}

/** What a bash call did: the last command of its first line's && or ; chain, after dropping cd steps and leading
 * variable assignments, with file paths as their names, no quote marks, and no interpreter before a script. */
function command(text: string): string {
  const parts = chain(text.split("\n")[0]).map((part) => part.trim().replace(/^(?:[A-Za-z_]\w*=(?:"[^"]*"|'[^']*'|[^\s;&]*)\s+)+/, ""));
  const kept = parts.filter((part) => part && !/^cd(?:\s|$)/.test(part));
  return (kept.at(-1) ?? parts.at(-1) ?? "")
    .replace(/[^\s"']*\/[^\s"']*/g, fileName)
    .replace(/["']/g, "")
    .replace(/^(?:python3?|node|bash|sh)\s+(?=\S+\.\w+(?:\s|$))/, "");
}

/** A result's label: its tool and what it acted on. */
function label(tool: string, args: Record<string, unknown>): string {
  if (tool === "bash") return `bash: ${clip(command(String(args.command ?? "")), 50)}`;
  const what = ["read", "edit", "write"].includes(tool) ? fileName(String(args.path ?? "")) : JSON.stringify(args).slice(0, 60);
  return clip(`${tool}: ${what}`, 70);
}

/** The except lines for an edit script from `old` (a source's units) to `now`: each changed stretch as word diffs
 * (lines of one indentation and alike), missing lines and new lines, placed by the source's line positions;
 * `before` is the source unit before `old`'s first, null when there is none (new lines then go before line 1).
 * Lines are alike when their words mostly match or they start with the same word (a JSON key, a field name). */
function changes(old: Unit[], now: Unit[], ops: Op[], before: Unit | null): string[] {
  const except: string[] = [];
  for (let at = 0; at < ops.length; ) {
    const op = ops[at];
    if (op.kind === "same") {
      before = old[op.i];
      at++;
      continue;
    }
    const removed: Unit[] = [];
    const added: Unit[] = [];
    for (; at < ops.length && ops[at].kind !== "same"; at++) {
      const step = ops[at];
      if (step.kind === "del") removed.push(old[step.i]);
      else if (step.kind === "ins") added.push(now[step.j]);
    }
    removed.forEach((gone, index) => {
      const line = added[index];
      // A word diff only between lines of one indentation: a re-indented line is written out whole.
      const indent = indentation(gone.key);
      const alike = wordJaccard(gone.key.trimStart(), line?.key.trimStart() ?? "") >= 0.5 || gone.key.trimStart().split(" ")[0] === line?.key.trimStart().split(" ")[0];
      if (line && indent === indentation(line.key) && alike) {
        except.push(` ${position(gone)}: ${indent}${wordDiff(gone.key.trimStart(), line.key.trimStart())}`);
      } else {
        except.push(` ${position(gone)} missing here: ${gone.text}`);
        if (line) except.push(` after ${position(gone)}, new: ${line.text}`);
      }
    });
    const anchor = removed.at(-1) ?? before;
    for (const line of added.slice(removed.length)) except.push(anchor ? ` after ${position(anchor)}, new: ${line.text}` : ` before ${position(old[0])}, new: ${line.text}`);
  }
  return except;
}

/** The cross-document rule (the option dedup_xdoc): whether units of a result may point to its own units `source`:
 * both in one document, every replaced line quoted history (or blank), or a replaced span of cross_doc_min_tokens. */
function crossDocument(replaced: Unit[], source: Unit[], docs: Documents): boolean {
  const names = new Set([...replaced, ...source].map((unit) => docs.name[unit.line]));
  return names.size === 1 || replaced.every((unit) => docs.quoted[unit.line] || !unit.text.trim()) || est(joined(replaced)) >= PARAMETERS.cross_doc_min_tokens;
}

/** Whether units of a result may point to its own units `source` (a same-output rule); null allows every one. */
type SameOutput = ((replaced: Unit[], source: Unit[]) => boolean) | null;

/** A chunk's units numbered by the chunk's own lines (its first line is line 1). */
function renumber(list: Unit[], from: number): Unit[] {
  return list.map((unit) => ({...unit, a: unit.line - from + 1, b: unit.line - from + 1}));
}

/** The string arguments of a tool call long enough to be pointed to, each with the name of its nearest key. */
function argumentTexts(value: unknown, key: string, found: [string, string][] = []): [string, string][] {
  if (typeof value === "string" && est(value) >= PARAMETERS.min_run_tokens) found.push([key, value]);
  else if (Array.isArray(value)) value.forEach((item) => argumentTexts(item, key, found));
  else if (value && typeof value === "object") for (const [name, item] of Object.entries(value)) argumentTexts(item, name, found);
  return found;
}

function textOf(message: ToolResultMessage): string {
  return message.content.filter((part): part is TextContent => part.type === "text").map((part) => part.text).join("\n");
}

/** The cleaner's options beyond its mode: the same-output rules, cross-document (dedup_xdoc) or local
 * (dedup_same_output: local, with its minimum in tokens), and the recall tool (dedup_recall). */
export interface CleanerOptions {
  xdoc?: boolean;
  local?: number | null;
  recall?: boolean;
}

/** The context cleaner (README.md, "A run"; the handoff's sections 3-4): pi-agent-core's transformContext. Before
 * every model call it gives each tool result, once and only against what came before it, its cleaned text, kept by
 * tool call id and sent the same on every later call, so the request only grows at its end and the provider's prefix
 * cache keeps working. The agent's own messages stay raw: the runner reports raw results and recall returns them. */
export class Cleaner {
  failure: string | null = null;
  private readonly repeats: boolean;
  private readonly filler: boolean;
  private seen: {role: string; id?: string}[] = [];
  private shown = new Map<string, ToolResultMessage>();
  private originals = new Map<string, string>();
  private calls = new Map<string, {name: string; arguments: Record<string, unknown>}>();
  private results = 0;
  private sources: Source[] = [];
  private windows = new Map<string, {source: Source; at: number}[]>();
  private lsh: CandidateSource = new MinHashLsh();
  private totals: Record<string, number> = {results: 0, eligible: 0, recall_calls: 0};
  // The tagged mode's own state: the chunks written out (by id, by result in order, by match keys, by name, and in
  // MinHash bands) and every chunk's raw lines in its result, for recall.
  private readonly tagged: boolean;
  private tags = new Map<string, Tag>();
  private tagOrder = new Map<number, string[]>();
  private exactTags = new Map<string, string>();
  private tagsByName = new Map<string, Tag[]>();
  private tagLsh: CandidateSource = new MinHashLsh();
  private chunkLines = new Map<string, {ref: string; first: number; last: number}>();

  // The same-output rule, cross-document or local (a minimum in tokens), in exact() and tagReference(), and whether
  // the recall tool is there.
  private readonly xdoc: boolean;
  private readonly local: number | null;
  private readonly recall: boolean;

  constructor(private readonly mode: Exclude<Mode, "off">, private readonly raw: string, private readonly onFailure: () => void, {xdoc = false, local = null, recall = true}: CleanerOptions = {}) {
    this.xdoc = xdoc;
    this.local = local;
    this.recall = recall;
    this.repeats = mode === "repeats" || mode === "both";
    this.filler = mode === "filler" || mode === "both" || mode === "both-tagged";
    this.tagged = mode === "both-tagged";
    if ((xdoc || local !== null) && !this.repeats && !this.tagged) throw new Error(`a same-output rule needs a mode that removes repetition (repeats, both or both-tagged), not ${mode}`);
    if (xdoc && local !== null) throw new Error("the cross-document and local rules are one or the other");
    if (local !== null && !(Number.isInteger(local) && local > 0)) throw new Error(`the local rule's minimum must be a positive integer, not ${local}`);
    for (const name of TOTALS) this.totals[name] = 0;
    if (this.tagged) this.totals.tag_est = 0;
  }

  /** transformContext must not throw (pi-agent-core's contract), so a failure is kept, the run aborted, and the
   * runner fails it with dedup_error: the aborted call sends nothing, and no uncleaned text goes on. */
  transform = async (messages: AgentMessage[]): Promise<AgentMessage[]> => {
    if (this.failure) return messages;
    try {
      if (messages.length < this.seen.length || this.seen.some((seen, index) => {
        const message = messages[index] as {role: string; toolCallId?: string};
        return message.role !== seen.role || message.toolCallId !== seen.id;
      })) {
        throw new Error("the agent's messages changed before their end, which the cleaner never expects (it only appends)");
      }
      for (const message of messages.slice(this.seen.length)) {
        this.take(message);
        const {role, toolCallId} = message as {role: string; toolCallId?: string};
        this.seen.push({role, id: toolCallId});
      }
      return messages.map((message) => (message as {role: string}).role === "toolResult" ? this.shown.get((message as ToolResultMessage).toolCallId) ?? message : message);
    } catch (error) {
      this.failure = error instanceof Error ? error.stack ?? error.message : String(error);
      this.onFailure();
      return messages;
    }
  };

  private take(message: AgentMessage): void {
    const role = (message as {role: string}).role;
    if (role === "user") {
      const content = (message as {content: string | (TextContent | ImageContent)[]}).content;
      const text = typeof content === "string" ? content : content.filter((part): part is TextContent => part.type === "text").map((part) => part.text).join("\n");
      if (this.repeats) this.index("the user's message", "", units(rawLines(text)));
    } else if (role === "assistant") {
      for (const part of (message as {content: {type: string; id?: string; name?: string; arguments?: Record<string, unknown>}[]}).content) {
        if (part.type === "toolCall") this.calls.set(part.id!, {name: part.name!, arguments: part.arguments ?? {}});
      }
    } else if (role === "toolResult") {
      this.result(message as ToolResultMessage);
    }
  }

  private index(name: string, suffix: string, list: Unit[]): void {
    const source: Source = {order: this.sources.length, name, suffix, units: list};
    this.sources.push(source);
    for (let at = 0; at + PARAMETERS.k <= list.length; at++) {
      if (trivial(list[at])) continue;
      const key = windowKey(list, at);
      const entries = this.windows.get(key);
      if (entries) entries.push({source, at});
      else this.windows.set(key, [{source, at}]);
    }
    for (const [start, end] of chunks(list, 0, list.length)) this.lsh.add({source, start, end, shingles: shingles(list.slice(start, end))});
  }

  private result(message: ToolResultMessage): void {
    const started = performance.now();
    const ref = `#${++this.results}`;
    const raw = textOf(message);
    this.originals.set(ref, raw);
    const call = this.calls.get(message.toolCallId) ?? {name: message.toolName, arguments: {}};
    const recall = message.toolName === "recall";
    const eligible = !recall && est(raw) >= PARAMETERS.min_result_tokens;
    const stats: Stats = {
      ref, tool_call_id: message.toolCallId, tool: message.toolName, eligible, raw_chars: raw.length, raw_est: est(raw), shown_est: est(raw),
      filler_removed_est: 0, exact_runs: 0, exact_lines: 0, near_blocks: 0, near_lines: 0, near_jaccard: [], rle_lines: 0, ms: 0,
    };
    if (this.tagged) {
      stats.tag_est = 0;
      if (!recall) this.tagResult(message, raw, call, eligible, stats);
    } else if (this.repeats && !recall) {
      for (const [key, text] of argumentTexts(call.arguments, "content")) this.index(`the ${key} you sent in call ${ref}`, "", units(rawLines(text)));
    }
    if (eligible && !this.tagged) {
      const lines = this.filler ? transcript(terminal(raw)) ?? terminal(raw) : rawLines(raw);
      const found: Stats = {...stats, near_jaccard: []};
      if (this.filler) found.filler_removed_est = est(raw) - est(lines.map((line) => line.text).join("\n"));
      const list = units(lines);
      const body = this.render(this.repeats ? this.encode(list, found, this.sameOutput(lines)) : [{verbatim: list}], lines, found);
      if (this.repeats) verify(ref, body, list, this.sources);
      // Cleaning is sent only when it is shorter with its header; else the result goes as it is (its statistics
      // count nothing removed) and later references point to its raw lines.
      const shortened = `[${ref} shortened by context-dedup: references are exact copies, a like block lists every change${this.recall ? `; recall("${ref}") only if you need the literal text` : ""}]\n${body}`;
      const sent = body !== raw && est(shortened) < est(raw);
      if (sent) Object.assign(stats, found);
      const text = sent ? shortened : this.repeats && PARAMETERS.label_results ? `[${ref}]\n${raw}` : raw;
      if (text !== raw) {
        const images = message.content.filter((part): part is ImageContent => part.type === "image");
        this.shown.set(message.toolCallId, {...message, content: [{type: "text", text}, ...images]});
      }
      stats.shown_est = est(text);
      if (this.repeats) this.index(ref, ` (${label(call.name, call.arguments)})`, sent ? list : units(rawLines(raw)));
    } else if (this.repeats && !recall) {
      this.index(ref, ` (${label(call.name, call.arguments)})`, units(rawLines(raw)));
    }
    stats.ms = Math.round((performance.now() - started) * 10) / 10;
    this.totals.results++;
    if (eligible) this.totals.eligible++;
    if (recall) this.totals.recall_calls++;
    for (const name of TOTALS) this.totals[name] += stats[name];
    if (this.tagged) this.totals.tag_est += stats.tag_est!;
    appendFileSync(join(this.raw, "dedup.jsonl"), `${JSON.stringify(stats)}\n`);
  }

  /** The tagged mode (both-tagged): the result as <result id="N" cmd="..."> holding its parts (structure.ts), each
   * written out as <chunk id="N.part">, or, when that is short enough, <same as="..."/> for a chunk written before
   * (a run of one result's chunks as "first-last", part of one with lines="a-b") or <like as="..."> listing every
   * change; repeated lines keep their count note. A result under min_result_tokens is written out whole, its id
   * naming it. Filler removal comes first, as in both; references point only to chunks written out. */
  private tagResult(message: ToolResultMessage, raw: string, call: {name: string; arguments: Record<string, unknown>}, eligible: boolean, stats: Stats): void {
    const n = this.results;
    const ref = `#${n}`;
    const what = call.name === "bash" ? clip(command(String(call.arguments.command ?? "")), 50) : label(call.name, call.arguments).replace(": ", " ");
    const open = `<result id="${n}" cmd="${what.replace(/"/g, "'")}">`;
    const body: string[] = [];
    let tagChars = open.length + "</result>".length;
    let list: Unit[];
    if (!eligible) {
      list = units(rawLines(raw));
      body.push(escapeTags(raw));
      this.chunkLines.set(String(n), {ref, first: 1, last: list.at(-1)!.b});
      this.register({id: String(n), name: "", result: n, units: renumber(list, 0), keys: [], shingles: new Set()});
    } else {
      const cleaned = transcript(terminal(raw));
      const lines = cleaned ?? terminal(raw);
      stats.filler_removed_est = est(raw) - est(lines.map((line) => line.text).join("\n"));
      list = units(lines);
      type Choice = {same: Tag; text: string; lines: number} | {text: string; lines: number; jaccard?: number; rle?: number};
      const chosen: Choice[] = [];
      const rule = this.sameOutput(lines);
      let at = 0;
      for (const part of structure(lines, cleaned !== null)) {
        const own: Unit[] = [];
        for (; at < list.length && list[at].line < part.to; at++) own.push(list[at]);
        const id = `${n}.${part.id}`;
        this.chunkLines.set(id, {ref, first: own[0].a, last: own.at(-1)!.b});
        const scratch: Stats = {...stats, rle_lines: 0, near_jaccard: []};
        const literal = [`<chunk id="${id}">`, escapeTags(this.render([{verbatim: own}], lines, scratch)), "</chunk>"].join("\n");
        const numbered = renumber(own, part.from);
        const found = this.tagReference(numbered, part.name, est(literal) * PARAMETERS.max_encoded_ratio, (tag) => !rule || tag.result !== n || rule(numbered, tag.units));
        if (found) {
          chosen.push({...found, lines: part.to - part.from});
          continue;
        }
        chosen.push({text: literal, lines: part.to - part.from, rle: scratch.rle_lines});
        tagChars += `<chunk id="${id}">`.length + "</chunk>".length;
        this.register({id, name: part.name, result: n, units: numbered, keys: numbered.map((unit) => unit.key), shingles: shingles(numbered)});
      }
      // Consecutive references to consecutive chunks of one result become one span.
      for (let i = 0; i < chosen.length; i++) {
        const first = chosen[i];
        if (!("same" in first)) {
          body.push(first.text);
          if (first.text.startsWith("<like")) {
            stats.near_blocks++;
            stats.near_lines += first.lines;
            stats.near_jaccard.push(Math.round(first.jaccard! * 1000) / 1000);
          } else {
            stats.rle_lines += first.rle ?? 0;
          }
          continue;
        }
        const order = this.tagOrder.get(first.same.result)!;
        let last = i;
        let lines = first.lines;
        while (last + 1 < chosen.length) {
          const next = chosen[last + 1];
          const previous = chosen[last] as {same: Tag};
          if (!("same" in next) || next.same.result !== first.same.result || order.indexOf(next.same.id) !== order.indexOf(previous.same.id) + 1 || this.tags.has(`${first.same.id}-${next.same.id}`)) break;
          last++;
          lines += next.lines;
        }
        body.push(last > i ? `<same as="${first.same.id}-${(chosen[last] as {same: Tag}).same.id}"/>` : first.text);
        stats.exact_runs++;
        stats.exact_lines += lines;
        i = last;
      }
    }
    const text = [open, ...body, "</result>"].join("\n");
    const tags: Tags = {
      chunk: (id) => this.tags.get(id)?.units ?? null,
      span: (from, to) => {
        const a = this.tags.get(from);
        const b = this.tags.get(to);
        if (!a || !b || a.result !== b.result) return null;
        const order = this.tagOrder.get(a.result)!;
        const ids = order.slice(order.indexOf(from), order.indexOf(to) + 1);
        return ids.length > 1 ? ids.flatMap((id) => this.tags.get(id)!.units) : null;
      },
    };
    verifyTagged(ref, text, list, tags);
    const images = message.content.filter((part): part is ImageContent => part.type === "image");
    this.shown.set(message.toolCallId, {...message, content: [{type: "text", text}, ...images]});
    stats.shown_est = est(text);
    stats.tag_est = Math.ceil(tagChars / 4);
  }

  private register(tag: Tag): void {
    this.tags.set(tag.id, tag);
    if (!this.tagOrder.has(tag.result)) this.tagOrder.set(tag.result, []);
    this.tagOrder.get(tag.result)!.push(tag.id);
    if (!tag.keys.length) return;
    const keys = tag.keys.join("\n");
    if (!this.exactTags.has(keys)) this.exactTags.set(keys, tag.id);
    if (tag.name) this.tagsByName.set(tag.name, [...(this.tagsByName.get(tag.name) ?? []), tag]);
    this.tagLsh.add({source: {order: this.tags.size, name: tag.id, suffix: "", units: tag.units}, start: 0, end: tag.units.length, shingles: tag.shingles});
  }

  /** The shortest reference for a chunk, within `limit` tokens: <same> for a chunk written before with the same match
   * keys, or for lines of one; else <like> against a chunk of the same name or one MinHash finds alike; only to
   * chunks `allowed` (the cross-document rule). */
  private tagReference(numbered: Unit[], name: string, limit: number, allowed: (tag: Tag) => boolean): ({same: Tag; text: string} | {text: string; jaccard: number}) | null {
    const keys = numbered.map((unit) => unit.key);
    const exact = this.exactTags.get(keys.join("\n"));
    if (exact && allowed(this.tags.get(exact)!)) {
      const text = `<same as="${exact}"/>`;
      return est(text) <= limit ? {same: this.tags.get(exact)!, text} : null;
    }
    const own = shingles(numbered);
    const candidates = new Set<Tag>(name ? this.tagsByName.get(name) ?? [] : []);
    for (const chunk of this.tagLsh.candidates({source: {order: this.tags.size, name: "", suffix: "", units: numbered}, start: 0, end: numbered.length, shingles: own})) candidates.add(this.tags.get(chunk.source.name)!);
    let best: {text: string; jaccard: number} | null = null;
    const consider = (text: string, similarity: number) => {
      if (est(text) <= limit && (!best || est(text) < est(best.text))) best = {text, jaccard: similarity};
    };
    for (const tag of candidates) {
      if (!allowed(tag)) continue;
      if (tag.keys.length > keys.length && !numbered.some((unit) => unit.sub) && !tag.units.some((unit) => unit.sub)) {
        for (let offset = 0; offset + keys.length <= tag.keys.length; offset++) {
          if (keys.every((key, index) => tag.keys[offset + index] === key)) {
            consider(`<same as="${tag.id}" lines="${offset + 1}-${offset + keys.length}"/>`, 1);
            break;
          }
        }
      }
      const similarity = jaccard(own, tag.shingles);
      if (similarity < PARAMETERS.jaccard_min && !(name && tag.name === name)) continue;
      const except = changes(tag.units, numbered, diff(tag.keys, keys), null);
      if (except.length) consider([`<like as="${tag.id}">`, ...except, "</like>"].join("\n"), similarity);
    }
    return best;
  }

  /** The same-output rule for one result's lines: local (the replaced span's tokens alone), cross-document (with the
   * lines' documents), or none. */
  private sameOutput(lines: Line[]): SameOutput {
    const {local} = this;
    if (local !== null) return (replaced) => est(joined(replaced)) >= local;
    if (!this.xdoc) return null;
    const docs = documents(lines);
    return (replaced, source) => crossDocument(replaced, source, docs);
  }

  /** R1 then R2: the result's units, with stretches seen before replaced by references, its own earlier lines only
   * as the same-output rule allows. */
  private encode(list: Unit[], stats: Stats, rule: SameOutput): Piece[] {
    const self: Source = {order: this.sources.length, name: "", suffix: " above", units: list};
    const local = new Map<string, number[]>();
    const pieces: Piece[] = [];
    let pending: Unit[] = [];
    const flush = () => {
      if (pending.length) pieces.push(...this.near(pending));
      pending = [];
    };
    let indexed = 0;
    for (let i = 0; i < list.length; ) {
      // The result's own earlier lines, before i, can be pointed to too.
      for (; indexed + PARAMETERS.k <= i; indexed++) {
        if (trivial(list[indexed])) continue;
        const key = windowKey(list, indexed);
        const entries = local.get(key);
        if (entries) entries.push(indexed);
        else local.set(key, [indexed]);
      }
      // A line repeating the one before it is R3's, so no reference starts there and its run collapses whole.
      const run = i > 0 && list[i].text === list[i - 1].text ? null : this.exact(list, i, self, local, rule);
      if (!run) {
        pending.push(list[i++]);
        continue;
      }
      flush();
      pieces.push({near: {source: run.source, start: run.at, end: run.at + run.length - 1, except: [], jaccard: 1}, covered: list.slice(i, i + run.length)});
      i += run.length;
    }
    flush();
    const merged = this.merge(pieces);
    for (const piece of merged) {
      if (!("near" in piece)) continue;
      const lines = new Set(piece.covered.map((unit) => unit.line)).size;
      if (piece.near.except.length) {
        stats.near_blocks++;
        stats.near_lines += lines;
        stats.near_jaccard.push(Math.round(piece.near.jaccard * 1000) / 1000);
      } else {
        stats.exact_runs++;
        stats.exact_lines += lines;
      }
    }
    return merged;
  }

  /** Fewer, longer blocks: two blocks on one source, the second further on in it, separated by at most
   * merge_gap_lines lines shown as they are and skipping at most merge_gap_lines of the source's lines, become one
   * block listing those lines as changes. */
  private merge(pieces: Piece[]): Piece[] {
    const flat: Piece[] = [];
    for (const piece of pieces) {
      const last = flat.at(-1);
      if (last && "verbatim" in last && "verbatim" in piece) flat[flat.length - 1] = {verbatim: [...last.verbatim, ...piece.verbatim]};
      else flat.push(piece);
    }
    const out: Piece[] = [];
    for (let i = 0; i < flat.length; i++) {
      const piece = flat[i];
      const last = out.at(-1);
      const next = flat[i + 1];
      if (last && "near" in last) {
        if ("near" in piece) {
          const joined = this.join(last, [], piece);
          if (joined) {
            out[out.length - 1] = joined;
            continue;
          }
        } else if (next && "near" in next) {
          const joined = this.join(last, piece.verbatim, next);
          if (joined) {
            out[out.length - 1] = joined;
            i++;
            continue;
          }
        }
      }
      out.push(piece);
    }
    return out;
  }

  private join(first: {near: Near; covered: Unit[]}, gap: Unit[], second: {near: Near; covered: Unit[]}): {near: Near; covered: Unit[]} | null {
    const {source} = first.near;
    const skipped = second.near.start - first.near.end - 1;
    if (second.near.source !== source || skipped < 0 || skipped > PARAMETERS.merge_gap_lines) return null;
    if (new Set(gap.map((unit) => unit.line)).size > PARAMETERS.merge_gap_lines) return null;
    const old = source.units.slice(first.near.end + 1, second.near.start);
    const ops = diff(old.map((unit) => unit.key), gap.map((unit) => unit.key));
    const near: Near = {
      source, start: first.near.start, end: second.near.end, jaccard: Math.min(first.near.jaccard, second.near.jaccard),
      except: [...first.near.except, ...changes(old, gap, ops, source.units[first.near.end]), ...second.near.except],
    };
    return {near, covered: [...first.covered, ...gap, ...second.covered]};
  }

  /** R1: the longest run starting at i that some source holds exactly (by match keys), at least k lines and
   * min_run_tokens; on a tie the earliest source, then the earliest line. A run of the result's own earlier lines
   * counts only as the same-output rule allows. */
  private exact(list: Unit[], i: number, self: Source, local: Map<string, number[]>, rule: SameOutput): {source: Source; at: number; length: number} | null {
    if (i + PARAMETERS.k > list.length || trivial(list[i])) return null;
    const key = windowKey(list, i);
    const candidates = [...(this.windows.get(key) ?? []), ...(local.get(key) ?? []).map((at) => ({source: self, at}))];
    let best: {source: Source; at: number; length: number} | null = null;
    for (const {source, at} of candidates) {
      // The same result's lines are pointed to only up to the line before i.
      const limit = source === self ? i : source.units.length;
      let length = 0;
      while (i + length < list.length && at + length < limit && list[i + length].key === source.units[at + length].key) length++;
      if (rule && source === self && length >= PARAMETERS.k && !rule(list.slice(i, i + length), list.slice(at, at + length))) continue;
      if (length >= PARAMETERS.k && (!best || length > best.length)) best = {source, at, length};
    }
    return best && est(joined(list.slice(i, i + best.length))) >= PARAMETERS.min_run_tokens ? best : null;
  }

  /** R2: a stretch R1 left, chunk by chunk, each replaced by an earlier chunk it nearly repeats and the exact
   * differences, when that is short enough. */
  private near(stretch: Unit[]): Piece[] {
    if (est(joined(stretch)) < PARAMETERS.min_run_tokens) return [{verbatim: stretch}];
    const pieces: Piece[] = [];
    for (const [start, end] of chunks(stretch, 0, stretch.length)) {
      const part = stretch.slice(start, end);
      const chunk: Chunk = {source: {order: this.sources.length, name: "", suffix: "", units: part}, start: 0, end: part.length, shingles: shingles(part)};
      let best: {chunk: Chunk; jaccard: number} | null = null;
      for (const candidate of this.lsh.candidates(chunk)) {
        const similarity = jaccard(chunk.shingles, candidate.shingles);
        if (similarity >= PARAMETERS.jaccard_min && (!best || similarity > best.jaccard)) best = {chunk: candidate, jaccard: similarity};
      }
      pieces.push(...(best ? this.diffed(part, best.chunk, best.jaccard) : [{verbatim: part}]));
    }
    return pieces;
  }

  /** A chunk against the candidate's region (the candidate widened by the chunk's length each side, then trimmed
   * to its first and last matched lines): the matched part as a block listing every difference, the chunk's lines
   * before and after it as they are. A chunk not worth encoding comes back verbatim. */
  private diffed(part: Unit[], candidate: Chunk, similarity: number): Piece[] {
    const source = candidate.source.units;
    const low = Math.max(0, candidate.start - part.length);
    const high = Math.min(source.length, candidate.end + part.length);
    const ops = diff(source.slice(low, high).map((unit) => unit.key), part.map((unit) => unit.key));
    const first = ops.findIndex((op) => op.kind === "same");
    let last = ops.length - 1;
    while (last > first && ops[last].kind !== "same") last--;
    if (first < 0) return [{verbatim: part}];
    const region = source.slice(low, high);
    const except = changes(region, part, ops.slice(first, last + 1), region[(ops[first] as {i: number}).i]);
    const start = low + (ops[first] as {i: number}).i;
    const end = low + (ops[last] as {i: number}).i;
    const from = (ops[first] as {j: number}).j;
    const to = (ops[last] as {j: number}).j;
    const near: Near = {source: candidate.source, start, end, except, jaccard: similarity};
    const covered = part.slice(from, to + 1);
    const size = est(joined(covered));
    const encoded = est(this.nearBlock(near));
    if (encoded > PARAMETERS.max_encoded_ratio * size || size - encoded < PARAMETERS.min_run_tokens) return [{verbatim: part}];
    return [
      ...(from > 0 ? [{verbatim: part.slice(0, from)}] : []),
      {near, covered},
      ...(to + 1 < part.length ? [{verbatim: part.slice(to + 1)}] : []),
    ];
  }

  private nearBlock(near: Near): string {
    const where = reference(near.source, near.start, near.end);
    return near.except.length ? [`[like ${where}, except:`, ...near.except, "]"].join("\n") : `[identical to ${where}]`;
  }

  /** The pieces as text: verbatim lines as shown (a long line whole when all its sentences are verbatim), with R3
   * on them: a line repeated on the next r lines, the run at least rle_min_tokens, shown once and counted. */
  private render(pieces: Piece[], lines: Line[], stats: Stats): string {
    const out: string[] = [];
    for (const piece of pieces) {
      if ("near" in piece) {
        out.push(this.nearBlock(piece.near));
        continue;
      }
      const list = piece.verbatim;
      for (let i = 0; i < list.length; ) {
        const unit = list[i];
        if (unit.sub) {
          let j = i;
          while (j < list.length && list[j].line === unit.line) j++;
          out.push(j - i === unit.subs ? lines[unit.line].text : list.slice(i, j).map((each) => each.text).join(" "));
          i = j;
          continue;
        }
        let j = i + 1;
        if (this.repeats) while (j < list.length && !list[j].sub && list[j].text === unit.text) j++;
        const repeated = j - i - 1;
        out.push(unit.text);
        if (repeated && est(joined(list.slice(i, j))) >= PARAMETERS.rle_min_tokens) {
          out.push(`[previous line repeated ${repeated} more time${repeated === 1 ? "" : "s"}]`);
          stats.rle_lines += repeated;
          i = j;
        } else {
          i++;
        }
      }
    }
    return out.join("\n");
  }

  /** The cleaner's tools: recall, unless the option dedup_recall turned it off. */
  tools(): AgentTool[] {
    return this.recall ? [this.recallTool()] : [];
  }

  /** The recall tool: an earlier tool result's original text, or lines of it, exactly. */
  recallTool(): AgentTool {
    if (this.tagged) return this.tagRecallTool();
    return {
      name: "recall",
      label: "recall",
      description: "Return the original text of an earlier tool result, or a line range of it. A shortened result's references are exact: [identical to #4 lines 1-212] stands for an exact copy of those lines, and a [like ..., except: ...] block lists every change. Call this only when you need the literal text itself.",
      parameters: {
        type: "object",
        properties: {
          ref: {type: "string", description: "The tool result, as #N"},
          start_line: {type: "integer", minimum: 1, description: "The first line to return (1-based)"},
          end_line: {type: "integer", minimum: 1, description: "The last line to return (inclusive)"},
        },
        required: ["ref"],
        additionalProperties: false,
      },
      execute: async (_id, params) => {
        const {ref, start_line, end_line} = params as {ref: string; start_line?: number; end_line?: number};
        const original = this.originals.get(ref);
        if (original === undefined) throw new Error(`there is no tool result ${JSON.stringify(ref)}: the results so far are #1 to #${this.results}`);
        const lines = original.split("\n");
        const start = start_line ?? 1;
        const end = end_line ?? lines.length;
        if (!Number.isInteger(start) || !Number.isInteger(end) || start < 1 || end < start || end > lines.length) {
          throw new Error(`lines ${start}-${end} are not a range of ${ref}, which has lines 1-${lines.length}`);
        }
        return {content: [{type: "text", text: lines.slice(start - 1, end).join("\n")}], details: undefined};
      },
    } as AgentTool;
  }

  /** The tagged mode's recall: a result (N) or chunk (N.part) by id, or lines of it, exactly as the tool gave it. */
  private tagRecallTool(): AgentTool {
    return {
      name: "recall",
      label: "recall",
      description: "Return the original text of an earlier tool result or chunk, by its id: a result as N (from <result id=\"N\">), a chunk as N.part (from <chunk id=\"N.part\">), optionally only some of its lines. <same as=\"...\"/> stands for an exact copy of tagged text already in your context (a span \"first-last\" for those chunks in order, lines=\"a-b\" for lines of one), and <like as=\"...\"> is that chunk with every change listed, by its own line numbers. Call this only when you need the literal text itself.",
      parameters: {
        type: "object",
        properties: {
          ref: {type: "string", description: "The result or chunk id, as N or N.part"},
          start_line: {type: "integer", minimum: 1, description: "The first line to return (1-based)"},
          end_line: {type: "integer", minimum: 1, description: "The last line to return (inclusive)"},
        },
        required: ["ref"],
        additionalProperties: false,
      },
      execute: async (_id, params) => {
        const {ref, start_line, end_line} = params as {ref: string; start_line?: number; end_line?: number};
        const id = ref.replace(/^#/, "");
        const chunk = this.chunkLines.get(id);
        const whole = this.originals.get(`#${id}`);
        if (!chunk && whole === undefined) throw new Error(`there is no tool result or chunk ${JSON.stringify(ref)}: the results so far are 1 to ${this.results}, and a chunk's id is in its <chunk id="..."> tag`);
        const all = (chunk ? this.originals.get(chunk.ref)! : whole!).split("\n");
        const lines = chunk ? all.slice(chunk.first - 1, chunk.last) : all;
        const start = start_line ?? 1;
        const end = end_line ?? lines.length;
        if (!Number.isInteger(start) || !Number.isInteger(end) || start < 1 || end < start || end > lines.length) {
          throw new Error(`lines ${start}-${end} are not a range of ${id}, which has lines 1-${lines.length}`);
        }
        return {content: [{type: "text", text: lines.slice(start - 1, end).join("\n")}], details: undefined};
      },
    } as AgentTool;
  }

  /** dedup.summary.json: the mode, whether the cross-document rule is on, the local rule's minimum when it is, whether
   * the recall tool is there, the parameters and the run's totals. */
  summarize(): void {
    writeFileSync(join(this.raw, "dedup.summary.json"), JSON.stringify({mode: this.mode, cross_document_rule: this.xdoc, local_rule_min_tokens: this.local ?? undefined, recall_tool: this.recall, parameters: PARAMETERS, totals: this.totals, failure: this.failure}, null, 2));
  }
}
