// How this plugin's page draws its tasks' outputs: a saved label (LabelOutput) as a Nutrition Facts
// panel: serving size, calories, and each nutrient with its declared amount and % Daily Value. Other
// outputs are drawn from their JSON Schema.
import { dataTable, h } from "./kit/components.js";

const NAMES = {
  total_fat_g: "Total fat",
  saturated_fat_g: "Saturated fat",
  trans_fat_g: "Trans fat",
  cholesterol_mg: "Cholesterol",
  sodium_mg: "Sodium",
  total_carbohydrate_g: "Total carbohydrate",
  dietary_fiber_g: "Dietary fiber",
  total_sugars_g: "Total sugars",
  added_sugars_g: "Added sugars",
  protein_g: "Protein",
};
const INDENTED = new Set(["saturated_fat_g", "trans_fat_g", "dietary_fiber_g", "total_sugars_g", "added_sugars_g"]);

/** "total_fat_g" -> "g". */
const unitOf = (nutrient) => nutrient.slice(nutrient.lastIndexOf("_") + 1);

/** A declared amount as a label prints it: "2.5 g", "less than 1 g". */
const amountText = ({ nutrient, amount, less_than }) => `${less_than ? "less than " : ""}${amount} ${unitOf(nutrient)}`;

function panel({ name, servings, serving_size_g, calories, rows, path }) {
  return h(
    "div",
    { class: "facts" },
    h("h4", { class: "facts-title", text: "Nutrition Facts" }),
    h("p", { class: "facts-recipe", text: name }),
    h("p", { class: "facts-serving", text: `${servings} servings per recipe · serving size ${serving_size_g} g` }),
    h("p", { class: "facts-calories" }, h("span", { text: "Calories" }), h("strong", { text: String(calories) })),
    dataTable({
      columns: [
        { key: "nutrient", label: "Nutrient", sortable: false },
        { key: "amount", label: "Amount", numeric: true, sortable: false },
        { key: "dv", label: "% DV", numeric: true, sortable: false },
      ],
      rows: rows.map((row) => ({
        nutrient: `${INDENTED.has(row.nutrient) ? " " : ""}${NAMES[row.nutrient] ?? row.nutrient}`,
        amount: amountText(row),
        dv: row.dv === null ? "" : `${row.dv}%`,
      })),
    }),
    h("p", { class: "facts-path muted" }, h("code", { text: path })),
  );
}

export default {
  LabelOutput: (label) => panel(label),
};
