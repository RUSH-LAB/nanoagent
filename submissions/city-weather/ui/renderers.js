// How this plugin's page draws its tasks' outputs: the cities as the kit's table, most extreme first.
import { dataTable, h } from "./kit/components.js";

const UNITS = { temperature_max_c: "°C", temperature_min_c: "°C", precipitation_mm: "mm" };
const MEASURES = { temperature_max_c: "highest temperature", temperature_min_c: "lowest temperature", precipitation_mm: "precipitation" };

export default {
  ScreenOutput: (output) =>
    h(
      "div",
      {},
      h("p", {
        text: `${output.cities.length} cities had a ${MEASURES[output.measure]} ${output.comparison === "at_least" ? "of at least" : "of at most"} ${output.threshold} ${UNITS[output.measure]} on ${output.date}.`,
      }),
      dataTable({
        columns: [
          { key: "city", label: "City", primary: true },
          { key: "country", label: "Country" },
          { key: "value", label: UNITS[output.measure], numeric: true },
        ],
        rows: output.cities,
        empty: "No city met the threshold.",
      }).element,
    ),
};
