import { dataTable, disclosure, h, statusPill } from "./kit/components.js";

export default {
  ArgumentOutput: (value, { verdict }) => {
    if (verdict?.valid === false) return h("section", { class: "argument" },
      statusPill("Verification failed", "bad"), h("p", { text: verdict.message }));
    const argument = value.argument;
    const inconsistent = !value.premises_consistent;
    const invalid = value.validity === "invalid";
    const title = inconsistent ? "Inconsistent premises — vacuously valid"
      : invalid ? "The conclusion does not follow" : "The conclusion follows";
    const witness = invalid ? value.counterexample : value.consistency_witness;
    const meanings = Object.fromEntries(argument.propositions.map((item) => [item.name, item.meaning]));
    return h("section", { class: "argument" },
      statusPill(title, inconsistent || invalid ? "warn" : "ok"),
      h("p", { text: inconsistent
        ? "No assignment makes all premises true together. Classical logic entails any conclusion from these contradictory assumptions."
        : invalid ? "This counterexample makes every premise true while making the conclusion false."
          : "Every assignment satisfying the premises also satisfies the conclusion." }),
      h("p", { class: "muted", text: "This checks the displayed logical formalization. It does not establish that the premises are factually true or that the chat interpreted the English correctly." }),
      witness.length ? dataTable({
        columns: [{ key: "name", label: "Proposition", primary: true }, { key: "meaning", label: "Meaning" }, { key: "truth", label: "Truth value" }],
        rows: witness.map((row) => ({ name: row.proposition, meaning: meanings[row.proposition], truth: row.value ? "True" : "False" })),
        caption: invalid ? "Counterexample" : "One consistent interpretation (an example, not a factual claim)",
      }).element : null,
      invalid && !witness.length ? h("p", { text: "There are no atomic propositions to assign; the empty interpretation is the counterexample." }) : null,
      disclosure({ summary: "Check the interpreted argument", open: true },
        argument.propositions.length ? dataTable({ columns: [
          { key: "name", label: "Identifier" }, { key: "meaning", label: "Meaning" },
        ], rows: argument.propositions, caption: "Atomic propositions" }).element : null,
        argument.premises.length ? dataTable({ columns: [
          { key: "text", label: "Assumed premise" }, { key: "formula", label: "Formalization" },
        ], rows: argument.premises, caption: "Premises" }).element : h("p", { text: "No premises: checking whether the conclusion is a tautology." }),
        h("p", { text: "Conclusion: " + argument.conclusion.text }),
        h("code", { text: argument.conclusion.formula }),
      ),
      h("p", { class: "muted", text: invalid
        ? "The verifier evaluated the counterexample directly against every formula."
        : "The verifier checked a complete refutation of premises AND NOT conclusion (" + value.validity_certificate.length + " proof nodes)." }),
    );
  },
};
