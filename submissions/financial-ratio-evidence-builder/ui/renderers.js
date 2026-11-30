import { h } from "./kit/components.js";
export default { CalculateRatioOutput: (value) => h("p", { class: "ratio", text: value.status === "calculated" ? value.ratio_value : value.status }) };
