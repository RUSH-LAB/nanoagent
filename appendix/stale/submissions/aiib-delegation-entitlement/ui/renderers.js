// How this plugin's page draws its task's output: DelegationOutput as a stack of approval slips, one per
// traveler, built only from the kit's components. Every other output is drawn from its JSON Schema.
import { h, statusPill } from "./kit/components.js";

const CABIN_LABEL = { economy: "Economy", business: "Business" };

function money(cents) {
  // Integer cents as a plain amount with two decimals; the fixtures carry no currency, so none is shown.
  const whole = Math.trunc(cents / 100);
  const part = String(Math.abs(cents) % 100).padStart(2, "0");
  return `${whole}.${part}`;
}

function slip(entry) {
  const upgrade = entry.upgrade_levels > 0;
  return h(
    "article",
    { class: "slip card" },
    h(
      "header",
      { class: "slip-head row" },
      h("span", { class: "slip-id numeric", text: entry.traveler_id }),
      h("span", { class: `slip-cabin cabin-${entry.entitled_cabin}`, text: CABIN_LABEL[entry.entitled_cabin] ?? entry.entitled_cabin }),
      upgrade
        ? statusPill(`Upgrade +${entry.upgrade_levels}`, "warn", { icon: true })
        : statusPill("Request within entitlement", "ok", { icon: true }),
    ),
    h(
      "dl",
      { class: "slip-grid" },
      h("dt", { text: "Trip approver (TAA)" }),
      h("dd", { class: "numeric", text: entry.pre_trip_approver_id }),
      h("dt", { text: "Budget Holder" }),
      h("dd", { class: "numeric", text: entry.budget_holder_approver_id ?? "not needed" }),
      upgrade ? [h("dt", { text: "Upgrade sign-off" }), h("dd", { text: "TAA with the unit head" })] : null,
      upgrade
        ? [
            h("dt", { text: "Cost differential" }),
            h("dd", {
              class: "numeric",
              text: entry.cost_differential_cents == null ? "paid by the traveler" : `${money(entry.cost_differential_cents)} paid by the traveler`,
            }),
          ]
        : null,
    ),
  );
}

export default {
  DelegationOutput: (output) =>
    h(
      "section",
      { class: "slips stack" },
      h("p", { class: "muted small-text", text: `${output.travelers.length} travelers, one approval slip each` }),
      output.travelers.map(slip),
    ),
};
