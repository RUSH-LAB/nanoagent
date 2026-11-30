// How this plugin's page draws a score-board result: one row per table with the North-South score
// and both sides' matchpoints, and a line naming the session, the board and the top. The top is read
// by its key as a string: the page's rules keep the bare name for the window's own.
import { dataTable, h, icon } from "./kit/components.js";

const COLUMNS = [
  { key: "table", label: "Table", numeric: true },
  { key: "ns_score", label: "N-S score", numeric: true },
  { key: "ns_mp", label: "N-S MP", numeric: true },
  { key: "ew_mp", label: "E-W MP", numeric: true },
];

export default {
  ScoresOutput: (scores) =>
    h(
      "div",
      { class: "scores" },
      h(
        "p",
        { class: "scores-note muted" },
        icon("check", { size: 16 }),
        `${scores.session}, board ${scores.board}: ${scores.rows.length} tables, top ${scores["top"]}`,
      ),
      dataTable({ columns: COLUMNS, rows: scores.rows, caption: `Board ${scores.board} scores` }).element,
    ),
};
