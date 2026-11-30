import { h } from "./kit/components.js";
export default { CalculateGrowthOutput: (value) => h("p", { class: "growth", text: value.status === "calculated" ? `${value.growth_percent}% (${value.earlier_source_id} → ${value.later_source_id})` : value.status }) };
