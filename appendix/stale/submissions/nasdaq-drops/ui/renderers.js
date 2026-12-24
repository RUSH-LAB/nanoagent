// How this plugin's page draws its tasks' outputs: the drops as the kit's table, largest first.
import { dataTable, h } from "./kit/components.js";

const money = (value) => `$${value.toFixed(2)}`;

export default {
  DropsOutput: (output) =>
    h(
      "div",
      {},
      h("p", { text: `${output.drops.length} Nasdaq-100 stocks fell ${output.min_drop_percent}% or more over the ${output.days} trading days to ${output.as_of}.` }),
      dataTable({
        columns: [
          { key: "symbol", label: "Symbol", primary: true },
          { key: "name", label: "Company" },
          { key: "start_date", label: "From" },
          { key: "start_close", label: "Close then", numeric: true, render: (drop) => money(drop.start_close) },
          { key: "end_close", label: `Close ${output.as_of}`, numeric: true, render: (drop) => money(drop.end_close) },
          { key: "change_percent", label: "Change", numeric: true, render: (drop) => h("span", { class: "down", text: `${drop.change_percent.toFixed(2)}%` }) },
        ],
        rows: output.drops,
        sort: { key: "change_percent" },
        empty: "No stock fell that far.",
      }).element,
    ),
};
