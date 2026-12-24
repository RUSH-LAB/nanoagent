// How this plugin's page draws the reproduce-issue task's output, a ReproductionOutput: the issue and
// the agent's claim, then the verdict's own record (verdict.details): the twenty checks, each new test's
// outcome in every judged run, the test diff, and where the bug report and the fix came from.
import { dataTable, disclosure, h, icon, plural, statusPill } from "./kit/components.js";

const RUNS = [
  ["buggy_1", "Buggy"],
  ["buggy_2", "Buggy again"],
  ["fixed_1", "Fixed"],
  ["fixed_2", "Fixed again"],
  ["decoy", "Buggy + comments"],
  ["decoy_fixed", "Fixed + comments"],
];
const TONE = { passed: "ok", failed: "bad", error: "bad", missing: "neutral", mixed: "warn", skipped: "warn", xfailed: "warn", xpassed: "warn" };
const MAX_DIFF_LINES = 150;

/** The test's own name, without its file: "Class::test_name", wrapping only after a "::". */
function shortName(test) {
  const parts = String(test).split("::");
  const name = parts.length > 1 ? parts.slice(1) : parts;
  return name.map((part, index) => (index < name.length - 1 ? [`${part}::`, h("wbr")] : part));
}

/** A function's cases share an outcome, or some failed and the rest passed as controls ("1 of 4 failed"). */
const outcomePill = (outcome) => statusPill(outcome ?? "missing", TONE[outcome] ?? (/ of \d+ failed$/.test(String(outcome)) ? "bad" : "neutral"));

/** A check's expected or actual value as short text: lists joined, mappings as "key value" pairs. */
function valueText(value) {
  if (value === null || value === undefined) return "—";
  if (Array.isArray(value)) return value.length ? value.map(valueText).join(", ") : "none";
  if (typeof value === "object") {
    const pairs = Object.entries(value);
    return pairs.length ? pairs.map(([key, item]) => `${key} ${valueText(item)}`).join("; ") : "none";
  }
  return String(value);
}

const clipped = (text, most = 240) => (text.length > most ? `${text.slice(0, most - 1)}…` : text);
const MARK = { ok: ["check", "holds"], bad: ["error", "fails"], skip: ["minus", "not checked"] };

/** The verdict's checks, in order: ✓ holds; ✗ fails, with why and what was expected against what was
 *  found; – not checked, with the earlier check it needed. */
function checksList(verdict) {
  const constraints = Array.isArray(verdict?.details?.constraints) ? verdict.details.constraints : [];
  if (!constraints.length) return null;
  const failed = constraints.filter((entry) => entry.ok === false).length;
  const skipped = constraints.filter((entry) => entry.ok !== true && entry.ok !== false).length;
  const items = constraints.map((entry) => {
    const state = entry.ok === true ? "ok" : entry.ok === false ? "bad" : "skip";
    const [mark, word] = MARK[state];
    const values = entry.ok === false && entry.expected != null && entry.actual != null;
    return h(
      "li",
      { class: `check check-${state}` },
      h("div", { class: "check-head" }, icon(mark, { size: 14, label: word }), h("span", { text: entry.constraint }), h("code", { class: "check-id", text: entry.id })),
      entry.ok !== true && entry.message ? h("p", { class: "check-message small-text", text: entry.message }) : null,
      values
        ? h(
            "p",
            { class: "check-values small-text" },
            h("span", { class: "muted", text: "Expected: " }),
            clipped(valueText(entry.expected)),
            h("span", { class: "muted", text: " · Actual: " }),
            clipped(valueText(entry.actual)),
          )
        : null,
    );
  });
  const hint = [failed ? `${failed} failed` : "", skipped ? `${skipped} not checked` : ""].filter(Boolean).join(", ") || "all hold";
  return disclosure(
    { summary: `Checks: ${constraints.length - failed - skipped} of ${constraints.length} hold`, open: failed > 0, hint },
    h("ol", { class: "checks" }, items),
  );
}

function testsTable(tests) {
  return dataTable({
    caption: "New tests in every judged run",
    rows: tests,
    limit: 10,
    empty: "No new test was judged.",
    columns: [
      { key: "name", label: "Test", primary: true, value: (row) => row.name, render: (row) => h("span", { class: "repro-test", title: row.name }, shortName(row.name)) },
      ...RUNS.map(([key, label]) => ({ key, label, sortable: false, value: (row) => row[key], render: (row) => outcomePill(row[key]) })),
      { key: "crash", label: "Fails with", sortable: false, value: (row) => (row.crash ?? []).join(", "), render: (row) => h("span", { class: "small-text", text: (row.crash ?? []).join(", ") || "—" }) },
    ],
  }).element;
}

/** A unified diff, its added and removed lines marked. */
function diffView(text) {
  const lines = String(text).split("\n").slice(0, MAX_DIFF_LINES);
  return h(
    "pre",
    { class: "repro-diff" },
    lines.map((line) => h("span", { class: line.startsWith("+") && !line.startsWith("+++") ? "add" : line.startsWith("-") && !line.startsWith("---") ? "del" : "", text: `${line}\n` })),
  );
}

function provenance(details) {
  const source = details.provenance;
  if (!source) return null;
  const short = (value) => String(value ?? "").slice(0, 12);
  return h(
    "p",
    { class: "small-text muted repro-source" },
    `Bug report and fix from ${source.dataset} (revision ${short(source.revision)}), checked by sha256 (fix ${short(source.fix_sha256)}); buggy commit ${short(source.base_commit)}. `,
    source.pull_request ? h("a", { href: source.pull_request, target: "_blank", rel: "noopener noreferrer", text: "The upstream pull request" }) : null,
  );
}

function reproduction(output, { verdict } = {}) {
  const details = verdict?.details ?? {};
  const tests = details.tests ?? [];
  return h(
    "div",
    { class: "repro" },
    h(
      "div",
      { class: "repro-head" },
      icon("file", { size: 16 }),
      h("strong", { text: output.instance }),
      details.fit ? statusPill(details.fit === "hosted" ? "Fits a hosted run" : "Local runner", details.fit === "hosted" ? "ok" : "info") : null,
    ),
    h("p", { class: "repro-claim", text: output.claim }),
    h("p", { class: "small-text" }, `${plural(output.tests.length, "new test")} in ${output.files.join(", ") || "no file"}.`),
    checksList(verdict),
    tests.length ? testsTable(tests) : null,
    details.tests_diff ? disclosure({ summary: "The test as judged" }, diffView(details.tests_diff)) : null,
    provenance(details),
  );
}

export default { ReproductionOutput: reproduction };
