import { h } from "./kit/components.js";
export default { AuditCashBridgeOutput: (value) => h("p", { class: "audit", text: `${value.status}: ${value.issues.length} issue(s), residual ${value.proposed_residual}` }) };
