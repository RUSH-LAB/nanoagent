/** The context cleaner's parameters. They are part of the runner's source, so changing one changes the harness's
 * version (build.mjs) and its runs start afresh; dedup.summary.json records them with each run. */
export const PARAMETERS = {
  // Tool results smaller than this (estimated tokens) are indexed but sent as they are.
  min_result_tokens: 100,
  // Lines per exact-match window (R1).
  k: 3,
  // The smallest stretch worth replacing with a reference (R1, R2).
  min_run_tokens: 60,
  // Two blocks on one source merge into one across at most this many lines shown as they are, and of the source's.
  merge_gap_lines: 3,
  // Content-defined chunking (R2): a chunk ends after a line whose key hash is 0 mod M once it has
  // chunk_min_lines, or at chunk_max_lines, or at chunk_max_tokens.
  chunk_min_lines: 4,
  chunk_max_lines: 32,
  M: 8,
  chunk_max_tokens: 600,
  // MinHash over shingle_k-word shingles, num_perm = bands * rows.
  shingle_k: 3,
  num_perm: 128,
  bands: 32,
  rows: 4,
  // A near-duplicate candidate's exact shingle Jaccard must reach this.
  jaccard_min: 0.5,
  // A near-duplicate's encoding must be at most this share of the text it replaces.
  max_encoded_ratio: 0.6,
  // The smallest run of identical consecutive lines to collapse (R3).
  rle_min_tokens: 20,
  // Transcript times after filler removal: "turn" (each speaker turn's first), "none" or "all".
  transcript_timestamps: "turn" as "turn" | "none" | "all",
  // In repetition modes, start every cleaned-eligible result with [#N].
  label_results: true,
  // Lines longer than this are matched sentence by sentence.
  long_line_chars: 400,
  // Tagged mode: consecutive top-level JSON fields under this many tokens are one part.
  tag_small_field_tokens: 30,
  // The option dedup_xdoc: inside one tool output, a reference to another document (documents.ts) needs a repeated
  // span of at least this many tokens, unless what it replaces is quoted history (line references and tags alike).
  cross_doc_min_tokens: 150,
};

/** The option dedup_note: appended to the system prompt, after a blank line, in the references' wording (line
 * references or tags), its last sentence only when the recall tool is there. */
export function note(tagged: boolean, recall: boolean): string {
  const example = tagged
    ? "A note like <same as=\"7.room\"/> means that text is an exact copy of a tagged chunk that is still visible earlier in this conversation: read it there."
    : "A note like [identical to lines 53-70 above] means that text is an exact copy of text that is still visible earlier in this conversation: read it there.";
  return `Some tool results are shortened by context deduplication. ${example}${recall ? " Use recall only if you cannot find the referenced text." : ""}`;
}

export type Mode = "off" | "repeats" | "filler" | "both" | "both-tagged";
export const MODES = new Set<Mode>(["off", "repeats", "filler", "both", "both-tagged"]);
