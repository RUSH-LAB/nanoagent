import { h } from "./kit/components.js";
import presets from "./presets.js";

const time = minute => {
  const hour = Math.floor(minute / 60);
  return `${hour % 12 || 12}:${String(minute % 60).padStart(2, "0")} ${hour < 12 ? "a.m." : "p.m."}`;
};

function select(label, entries) {
  const control = h("select", { class: "input" },
    entries.map(([value, text]) => h("option", { value, text })));
  return { control, field: h("label", { class: "stack" }, label, control) };
}

export function setup(send) {
  const choices = values => Object.entries(values).map(([id, item]) => [id, item.label]);
  const menu = select("Menu", choices(presets.menus));
  const kitchen = select("Kitchen", choices(presets.kitchens));
  const serving = select("Serving time", [1080, 1140].map(minute => [minute, time(minute)]));
  const preview = h("div", { class: "dinner-preview" });
  const draw = () => {
    const { recipes } = presets.menus[menu.control.value];
    const { ovens, burners } = presets.kitchens[kitchen.control.value];
    const labels = Object.fromEntries(recipes.flatMap(recipe => recipe.steps.map(step => [step.id, step.label])));
    preview.replaceChildren(
      ...recipes.map(recipe => h("section", { class: "dinner-card" },
        h("h3", { text: recipe.name }),
        h("p", { text: `Finish ${recipe.min_hold}–${recipe.max_hold} min before serving.` }),
        h("ul", {}, recipe.steps.map(step => {
          const resources = [step.hands_on && "cook", step.equipment,
            step.temperature && `${step.temperature}°F`].filter(Boolean).join(", ");
          const after = step.after.map(id => labels[id]).join(", ");
          return h("li", { text: `${step.label} · ${step.duration} min · ${resources}${after ? ` · after ${after}` : ""}` });
        })))),
      h("section", { class: "dinner-card" },
        h("h3", { text: "Kitchen equipment" }),
        h("p", { text: `One cook · ${burners.length} burners · ${ovens.map((oven, i) => `oven ${i + 1} at ${oven.initial_temperature}°F`).join(" · ")}` }),
        h("p", { text: `Planning opens at ${time(Number(serving.control.value) - presets.window_minutes)}.` }),
        h("details", {}, h("summary", { text: "Oven changes" }),
          h("ul", {}, presets.transitions.map(item => h("li", {
            text: `${item.before}°F → ${item.after}°F · ${item.duration} min`,
          }))))),
    );
  };
  for (const { control } of [menu, kitchen, serving]) control.addEventListener("change", draw);
  draw();
  return h("section", { class: "dinner-setup stack", "aria-label": "Dinner setup" },
    h("h2", { text: "Plan dinner" }),
    h("div", { class: "row" }, menu.field, kitchen.field, serving.field),
    preview,
    h("div", {}, h("button", { type: "button", class: "button primary", text: "Plan dinner", onclick: () => {
      const args = { menu_id: menu.control.value, kitchen_id: kitchen.control.value, serving_minute: Number(serving.control.value) };
      send(`Run plan-dinner with these exact arguments: ${JSON.stringify(args)}`);
    } })),
  );
}

function timeline(_value, { verdict }) {
  const { activities, lanes, finishes, serving_minute, submitted_start, optimal_start, minutes_lost } = verdict.details;
  const heading = h("p", { text: verdict.message });
  const serving = serving_minute === undefined ? null : h("p", { text: `Serve at ${time(serving_minute)}` });
  if (!activities) return h("section", {}, heading, serving);
  const minutes = serving_minute - submitted_start;
  return h("section", { class: "dinner-result stack" },
    heading, serving,
    h("p", { text: `Start at ${time(submitted_start)}${minutes_lost ? ` · You could start ${minutes_lost} min later at ${time(optimal_start)}` : ""}` }),
    lanes.map(lane => {
      const entries = activities.filter(activity => activity.resources.includes(lane));
      return h("section", { class: "dinner-lane" },
        h("h4", { text: lane === "cook" ? "Cook" : lane.replace("-", " ").replace(/^./, c => c.toUpperCase()) }),
        h("div", { class: "dinner-track", style: `grid-template-columns:repeat(${minutes}, minmax(0, 1fr))`, "aria-hidden": "true" },
          entries.map(({ start, end, kind }) => h("span", {
            class: `dinner-bar ${kind}`, style: `grid-column:${start - submitted_start + 1} / ${end - submitted_start + 1}`,
          }))),
        entries.length ? h("ul", {}, entries.map(({ start, end, label }) =>
          h("li", { text: `${time(start)}–${time(end)} · ${label}` }))) : h("p", { text: "Unused" }),
      );
    }),
    h("h4", { text: "Dish finish times" }),
    h("ul", {}, Object.entries(finishes).map(([dish, finish]) => h("li", { text: `${dish} · ${time(finish)}` }))),
  );
}

export default { DinnerOutput: timeline };
