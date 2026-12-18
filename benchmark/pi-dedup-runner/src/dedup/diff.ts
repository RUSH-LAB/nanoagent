/** One step of an edit script from `a` to `b`: a kept item (both indices), one only in a (deleted), one only in b
 * (inserted). */
export type Op = {kind: "same"; i: number; j: number} | {kind: "del"; i: number} | {kind: "ins"; j: number};

/** A minimal edit script from `a` to `b` by longest common subsequence. Ties keep the earlier items of `a`. The
 * inputs are small (a chunk against its region), so the quadratic table is cheap. */
export function diff(a: string[], b: string[]): Op[] {
  const n = a.length;
  const m = b.length;
  const table = Array.from({length: n + 1}, () => new Uint32Array(m + 1));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      table[i][j] = a[i] === b[j] ? table[i + 1][j + 1] + 1 : Math.max(table[i + 1][j], table[i][j + 1]);
    }
  }
  const ops: Op[] = [];
  let i = 0;
  let j = 0;
  while (i < n || j < m) {
    if (i < n && j < m && a[i] === b[j]) ops.push({kind: "same", i: i++, j: j++});
    else if (j >= m || (i < n && table[i + 1][j] >= table[i][j + 1])) ops.push({kind: "del", i: i++});
    else ops.push({kind: "ins", j: j++});
  }
  return ops;
}

/** The Jaccard similarity of two lines' sets of space-separated words. */
export function wordJaccard(a: string, b: string): number {
  const one = new Set(a.split(" "));
  const other = new Set(b.split(" "));
  let shared = 0;
  for (const word of one) if (other.has(word)) shared++;
  return shared / (one.size + other.size - shared || 1);
}

/** A changed line written as the new line with each change inline: [-old words-][+new words+]. */
export function wordDiff(before: string, after: string): string {
  const a = before.split(" ");
  const b = after.split(" ");
  const out: string[] = [];
  let removed: string[] = [];
  let added: string[] = [];
  const flush = () => {
    if (removed.length || added.length) out.push(`${removed.length ? `[-${removed.join(" ")}-]` : ""}${added.length ? `[+${added.join(" ")}+]` : ""}`);
    removed = [];
    added = [];
  };
  for (const op of diff(a, b)) {
    if (op.kind === "same") {
      flush();
      out.push(a[op.i]);
    } else if (op.kind === "del") {
      removed.push(a[op.i]);
    } else {
      added.push(b[op.j]);
    }
  }
  flush();
  return out.join(" ");
}
