"""Generate companion tables, per-task macros, and paired efficiency plot from outputs/ for reports/rl165/.

    uv run --with matplotlib reports/rl165/make_analysis.py
"""

from __future__ import annotations

import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
from slimconfig import load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))
sys.path.insert(0, str(HERE))

import make_numbers as mn  # noqa: E402

OWNERS = {
    "arena-elo-board": "rl165 (kept + 006--010)",
    "bpe-tokenize": "rl165 (kept + 006--010)",
    "hidden-unicode-scan": "rl165 (kept + 006--010)",
    "kv-cache-planner": "rl165 (kept + 006--010)",
    "model-swap-audit": "rl165 (kept + 006--010)",
    "cipher-crack": "yw251 (kept + 006--010)",
    "path-probe": "yw251 (kept + 006--010)",
    "yw251-sla-credit-audit": "yw251 (new 001--010)",
    "yw251-cron-window-audit": "yw251 (new 001--010)",
    "yw251-rate-limit-replay": "yw251 (new 001--010)",
}


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def macro(*parts: str) -> str:
    return mn.macro(*parts)


def right(r: dict) -> bool:
    return r["result"]["error"] is None and r["result"]["check"]["correct"]


def is_error(r: dict) -> bool:
    return r["result"]["error"] is not None


def build_pilot_table(config: mn.ReportConfig, grouped: dict) -> tuple[str, list[str]]:
    model = config.models[0]
    rows = []
    macros = []
    all_tools = []
    total_ok = 0
    total_n = 0
    for task in config.tasks:
        rs = grouped[task, "codex", model]
        ok = sum(map(right, rs))
        total_ok += ok
        total_n += len(rs)
        avg_t = statistics.mean(r["efficiency"]["tool_calls"] for r in rs)
        avg_c = statistics.mean(r["efficiency"]["model_calls"] for r in rs)
        all_tools.append(avg_t)
        tier = "Hard" if avg_t > 4.0 else ("Medium" if avg_t > 2.0 else "Easy")
        rows.append(f"{tex(task)} & {OWNERS[task]} & {ok}/{len(rs)} & {avg_t:.2f} & {avg_c:.2f} & {tier} \\\\")
        m = macro("Pilot", task)
        macros.append(f"\\newcommand{{\\{m}Tools}}{{{avg_t:.2f}}}")
        macros.append(f"\\newcommand{{\\{m}Right}}{{{ok}}}")
    macros.append(f"\\newcommand{{\\PilotMinTools}}{{{min(all_tools):.2f}}}")
    macros.append(f"\\newcommand{{\\PilotMaxTools}}{{{max(all_tools):.2f}}}")
    macros.append(f"\\newcommand{{\\PilotTotalRight}}{{{total_ok}}}")
    macros.append(f"\\newcommand{{\\PilotTotalN}}{{{total_n}}}")
    table = "\n".join([
        "\\begin{center}\\small",
        "\\begin{tabular}{llcccl}\\toprule",
        "Task & Provenance & Codex Right & Avg Tools & Avg Calls & Difficulty \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
    ])
    return table + "\n", macros


def build_ref_macros(config: mn.ReportConfig, grouped: dict) -> list[str]:
    macros = []
    for m_idx, model in enumerate(config.models):
        m_tag = "Deepseek" if m_idx == 0 else "Qwen"
        for harness in config.harnesses:
            rs = [r for task in config.tasks for r in grouped[task, harness, model]]
            ok = sum(map(right, rs))
            errs = sum(map(is_error, rs))
            wrongs = len(rs) - ok - errs
            avg_in = statistics.mean(r["efficiency"]["tokens"]["input"] for r in rs)
            avg_cac = statistics.mean(r["efficiency"]["tokens"]["cached_input"] for r in rs)
            avg_out = statistics.mean(r["efficiency"]["tokens"]["output"] for r in rs)
            avg_sec = statistics.mean(r["efficiency"]["seconds"]["total"] for r in rs)
            tot_cost = sum(r["efficiency"]["cost_usd"] for r in rs)
            tag = macro("Ref", m_tag, harness)
            macros += [
                f"\\newcommand{{\\{tag}Runs}}{{{len(rs)}}}",
                f"\\newcommand{{\\{tag}Right}}{{{ok}}}",
                f"\\newcommand{{\\{tag}Acc}}{{{100 * ok / len(rs):.1f}\\%}}",
                f"\\newcommand{{\\{tag}Errors}}{{{errs}}}",
                f"\\newcommand{{\\{tag}Wrongs}}{{{wrongs}}}",
                f"\\newcommand{{\\{tag}In}}{{{avg_in:,.0f}}}",
                f"\\newcommand{{\\{tag}Cached}}{{{avg_cac:,.0f}}}",
                f"\\newcommand{{\\{tag}Out}}{{{avg_out:,.0f}}}",
                f"\\newcommand{{\\{tag}Sec}}{{{avg_sec:.2f}}}",
                f"\\newcommand{{\\{tag}Cost}}{{{tot_cost:.3f}}}",
            ]
    return macros


def build_comparison(config: mn.ReportConfig, grouped: dict) -> tuple[str, list[str]]:
    sections = []
    macros = []
    for m_idx, model in enumerate(config.models):
        m_tag = "Deepseek" if m_idx == 0 else "Qwen"
        rows = []
        all_f, all_c = [], []
        tasks_lower_input = 0
        cases_lower_input = 0
        cases_lower_sec = 0
        cases_compared = 0
        all_cvs_f, all_cvs_c = [], []
        all_sec_cvs_f, all_sec_cvs_c = [], []
        for task in config.tasks:
            rf = grouped[task, "comp580-full", model]
            rc = grouped[task, "comp580-compact", model]
            all_f += rf
            all_c += rc
            okf, okc = sum(map(right, rf)), sum(map(right, rc))
            errf, errc = sum(map(is_error, rf)), sum(map(is_error, rc))
            inf_vals = [r["efficiency"]["tokens"]["input"] for r in rf]
            inc_vals = [r["efficiency"]["tokens"]["input"] for r in rc]
            cacf_vals = [r["efficiency"]["tokens"]["cached_input"] for r in rf]
            cacc_vals = [r["efficiency"]["tokens"]["cached_input"] for r in rc]
            outf_vals = [r["efficiency"]["tokens"]["output"] for r in rf]
            outc_vals = [r["efficiency"]["tokens"]["output"] for r in rc]
            sf_vals = [r["efficiency"]["seconds"]["total"] for r in rf]
            sc_vals = [r["efficiency"]["seconds"]["total"] for r in rc]
            inf, inc = statistics.mean(inf_vals), statistics.mean(inc_vals)
            cacf, cacc = statistics.mean(cacf_vals), statistics.mean(cacc_vals)
            outf, outc = statistics.mean(outf_vals), statistics.mean(outc_vals)
            sf, sc = statistics.mean(sf_vals), statistics.mean(sc_vals)
            cf = sum(r["efficiency"]["cost_usd"] for r in rf)
            cc = sum(r["efficiency"]["cost_usd"] for r in rc)
            pct = 100.0 * (inc - inf) / inf if inf else 0.0
            spct = 100.0 * (sc - sf) / sf if sf else 0.0
            if inc < inf:
                tasks_lower_input += 1

            by_cf_in: dict[str, list[float]] = defaultdict(list)
            by_cc_in: dict[str, list[float]] = defaultdict(list)
            by_cf_s: dict[str, list[float]] = defaultdict(list)
            by_cc_s: dict[str, list[float]] = defaultdict(list)
            for r in rf:
                by_cf_in[r["run"]["case"]].append(r["efficiency"]["tokens"]["input"])
                by_cf_s[r["run"]["case"]].append(r["efficiency"]["seconds"]["total"])
            for r in rc:
                by_cc_in[r["run"]["case"]].append(r["efficiency"]["tokens"]["input"])
                by_cc_s[r["run"]["case"]].append(r["efficiency"]["seconds"]["total"])
            for cid in sorted(by_cf_in):
                cases_compared += 1
                if statistics.mean(by_cc_in[cid]) < statistics.mean(by_cf_in[cid]):
                    cases_lower_input += 1
                if statistics.mean(by_cc_s[cid]) < statistics.mean(by_cf_s[cid]):
                    cases_lower_sec += 1

            cvs_f = [statistics.stdev(v) / statistics.mean(v) * 100 for v in by_cf_in.values() if len(v) > 1 and statistics.mean(v) > 0]
            cvs_c = [statistics.stdev(v) / statistics.mean(v) * 100 for v in by_cc_in.values() if len(v) > 1 and statistics.mean(v) > 0]
            sec_cvs_f = [statistics.stdev(v) / statistics.mean(v) * 100 for v in by_cf_s.values() if len(v) > 1 and statistics.mean(v) > 0]
            sec_cvs_c = [statistics.stdev(v) / statistics.mean(v) * 100 for v in by_cc_s.values() if len(v) > 1 and statistics.mean(v) > 0]
            all_cvs_f.extend(cvs_f)
            all_cvs_c.extend(cvs_c)
            all_sec_cvs_f.extend(sec_cvs_f)
            all_sec_cvs_c.extend(sec_cvs_c)

            t_macro = macro(m_tag, task)
            macros += [
                f"\\newcommand{{\\{t_macro}FullRight}}{{{okf}}}",
                f"\\newcommand{{\\{t_macro}FullN}}{{{len(rf)}}}",
                f"\\newcommand{{\\{t_macro}FullErr}}{{{errf}}}",
                f"\\newcommand{{\\{t_macro}CmpRight}}{{{okc}}}",
                f"\\newcommand{{\\{t_macro}CmpN}}{{{len(rc)}}}",
                f"\\newcommand{{\\{t_macro}CmpErr}}{{{errc}}}",
                f"\\newcommand{{\\{t_macro}FullIn}}{{{inf:,.0f}}}",
                f"\\newcommand{{\\{t_macro}CmpIn}}{{{inc:,.0f}}}",
                f"\\newcommand{{\\{t_macro}FullCached}}{{{cacf:,.0f}}}",
                f"\\newcommand{{\\{t_macro}CmpCached}}{{{cacc:,.0f}}}",
                f"\\newcommand{{\\{t_macro}FullOut}}{{{outf:,.0f}}}",
                f"\\newcommand{{\\{t_macro}CmpOut}}{{{outc:,.0f}}}",
                f"\\newcommand{{\\{t_macro}InPct}}{{\\mbox{{{pct:+.1f}\\%}}}}",
                f"\\newcommand{{\\{t_macro}FullSec}}{{{sf:.2f}}}",
                f"\\newcommand{{\\{t_macro}CmpSec}}{{{sc:.2f}}}",
                f"\\newcommand{{\\{t_macro}SecPct}}{{\\mbox{{{spct:+.1f}\\%}}}}",
                f"\\newcommand{{\\{t_macro}FullCost}}{{{cf:.3f}}}",
                f"\\newcommand{{\\{t_macro}CmpCost}}{{{cc:.3f}}}",
                f"\\newcommand{{\\{t_macro}FullCalls}}{{{statistics.mean(r['efficiency']['model_calls'] for r in rf):.2f}}}",
                f"\\newcommand{{\\{t_macro}CmpCalls}}{{{statistics.mean(r['efficiency']['model_calls'] for r in rc):.2f}}}",
                f"\\newcommand{{\\{t_macro}FullTools}}{{{statistics.mean(r['efficiency']['tool_calls'] for r in rf):.2f}}}",
                f"\\newcommand{{\\{t_macro}CmpTools}}{{{statistics.mean(r['efficiency']['tool_calls'] for r in rc):.2f}}}",
            ]
            if cvs_f:
                macros.append(f"\\newcommand{{\\{t_macro}FullCV}}{{{statistics.mean(cvs_f):.1f}\\%}}")
                macros.append(f"\\newcommand{{\\{t_macro}CmpCV}}{{{statistics.mean(cvs_c):.1f}\\%}}")

            sign = "+" if pct >= 0 else ""
            rows.append(
                f"{tex(task)} & {okf}/{len(rf)} & {okc}/{len(rc)} & {inf:,.0f} & {inc:,.0f} & {sign}{pct:.1f}\\% & {sf:.2f} & {sc:.2f} & \\${cf:.3f} & \\${cc:.3f} \\\\"
            )

        tot_okf, tot_okc = sum(map(right, all_f)), sum(map(right, all_c))
        tot_errf, tot_errc = sum(map(is_error, all_f)), sum(map(is_error, all_c))
        tot_inf = statistics.mean(r["efficiency"]["tokens"]["input"] for r in all_f)
        tot_inc = statistics.mean(r["efficiency"]["tokens"]["input"] for r in all_c)
        med_inf = statistics.median(r["efficiency"]["tokens"]["input"] for r in all_f)
        med_inc = statistics.median(r["efficiency"]["tokens"]["input"] for r in all_c)
        med_pct = 100.0 * (med_inc - med_inf) / med_inf if med_inf else 0.0
        tot_pct = 100.0 * (tot_inc - tot_inf) / tot_inf if tot_inf else 0.0
        tot_sf = statistics.mean(r["efficiency"]["seconds"]["total"] for r in all_f)
        tot_sc = statistics.mean(r["efficiency"]["seconds"]["total"] for r in all_c)
        med_sf = statistics.median(r["efficiency"]["seconds"]["total"] for r in all_f)
        med_sc = statistics.median(r["efficiency"]["seconds"]["total"] for r in all_c)
        med_spct = 100.0 * (med_sc - med_sf) / med_sf if med_sf else 0.0
        tot_spct = 100.0 * (tot_sc - tot_sf) / tot_sf if tot_sf else 0.0
        tot_cf = sum(r["efficiency"]["cost_usd"] for r in all_f)
        tot_cc = sum(r["efficiency"]["cost_usd"] for r in all_c)
        tot_cacf = statistics.mean(r["efficiency"]["tokens"]["cached_input"] for r in all_f)
        tot_cacc = statistics.mean(r["efficiency"]["tokens"]["cached_input"] for r in all_c)
        tot_outf = statistics.mean(r["efficiency"]["tokens"]["output"] for r in all_f)
        tot_outc = statistics.mean(r["efficiency"]["tokens"]["output"] for r in all_c)
        tot_callsf = statistics.mean(r["efficiency"]["model_calls"] for r in all_f)
        tot_callsc = statistics.mean(r["efficiency"]["model_calls"] for r in all_c)
        tot_toolsf = statistics.mean(r["efficiency"]["tool_calls"] for r in all_f)
        tot_toolsc = statistics.mean(r["efficiency"]["tool_calls"] for r in all_c)

        max_in_c = max(all_c, key=lambda r: r["efficiency"]["tokens"]["input"])
        max_sec_c = max(all_c, key=lambda r: r["efficiency"]["seconds"]["total"])
        max_sec_f = max(all_f, key=lambda r: r["efficiency"]["seconds"]["total"])
        macros += [
            f"\\newcommand{{\\{m_tag}MaxCmpIn}}{{{max_in_c['efficiency']['tokens']['input']:,}}}",
            f"\\newcommand{{\\{m_tag}MaxCmpInCalls}}{{{max_in_c['efficiency']['model_calls']}}}",
            f"\\newcommand{{\\{m_tag}MaxCmpSec}}{{{max_sec_c['efficiency']['seconds']['total']:.1f}}}",
            f"\\newcommand{{\\{m_tag}MaxFullSec}}{{{max_sec_f['efficiency']['seconds']['total']:.1f}}}",
            f"\\newcommand{{\\{m_tag}AllFullRight}}{{{tot_okf}}}",
            f"\\newcommand{{\\{m_tag}AllFullN}}{{{len(all_f)}}}",
            f"\\newcommand{{\\{m_tag}AllFullErr}}{{{tot_errf}}}",
            f"\\newcommand{{\\{m_tag}AllFullAcc}}{{{100 * tot_okf / len(all_f):.1f}\\%}}",
            f"\\newcommand{{\\{m_tag}AllCmpRight}}{{{tot_okc}}}",
            f"\\newcommand{{\\{m_tag}AllCmpN}}{{{len(all_c)}}}",
            f"\\newcommand{{\\{m_tag}AllCmpErr}}{{{tot_errc}}}",
            f"\\newcommand{{\\{m_tag}AllCmpAcc}}{{{100 * tot_okc / len(all_c):.1f}\\%}}",
            f"\\newcommand{{\\{m_tag}AllFullIn}}{{{tot_inf:,.0f}}}",
            f"\\newcommand{{\\{m_tag}AllCmpIn}}{{{tot_inc:,.0f}}}",
            f"\\newcommand{{\\{m_tag}AllInPct}}{{\\mbox{{{tot_pct:+.1f}\\%}}}}",
            f"\\newcommand{{\\{m_tag}MedFullIn}}{{{med_inf:,.0f}}}",
            f"\\newcommand{{\\{m_tag}MedCmpIn}}{{{med_inc:,.0f}}}",
            f"\\newcommand{{\\{m_tag}MedInPct}}{{\\mbox{{{med_pct:+.1f}\\%}}}}",
            f"\\newcommand{{\\{m_tag}AllFullCached}}{{{tot_cacf:,.0f}}}",
            f"\\newcommand{{\\{m_tag}AllCmpCached}}{{{tot_cacc:,.0f}}}",
            f"\\newcommand{{\\{m_tag}AllFullOut}}{{{tot_outf:,.0f}}}",
            f"\\newcommand{{\\{m_tag}AllCmpOut}}{{{tot_outc:,.0f}}}",
            f"\\newcommand{{\\{m_tag}AllFullSec}}{{{tot_sf:.2f}}}",
            f"\\newcommand{{\\{m_tag}AllCmpSec}}{{{tot_sc:.2f}}}",
            f"\\newcommand{{\\{m_tag}AllSecPct}}{{\\mbox{{{tot_spct:+.1f}\\%}}}}",
            f"\\newcommand{{\\{m_tag}MedFullSec}}{{{med_sf:.2f}}}",
            f"\\newcommand{{\\{m_tag}MedCmpSec}}{{{med_sc:.2f}}}",
            f"\\newcommand{{\\{m_tag}MedSecPct}}{{\\mbox{{{med_spct:+.1f}\\%}}}}",
            f"\\newcommand{{\\{m_tag}AllFullCost}}{{{tot_cf:.3f}}}",
            f"\\newcommand{{\\{m_tag}AllCmpCost}}{{{tot_cc:.3f}}}",
            f"\\newcommand{{\\{m_tag}AllFullCalls}}{{{tot_callsf:.2f}}}",
            f"\\newcommand{{\\{m_tag}AllCmpCalls}}{{{tot_callsc:.2f}}}",
            f"\\newcommand{{\\{m_tag}AllFullTools}}{{{tot_toolsf:.2f}}}",
            f"\\newcommand{{\\{m_tag}AllCmpTools}}{{{tot_toolsc:.2f}}}",
            f"\\newcommand{{\\{m_tag}TasksLowerIn}}{{{tasks_lower_input}}}",
            f"\\newcommand{{\\{m_tag}CasesLowerIn}}{{{cases_lower_input}}}",
            f"\\newcommand{{\\{m_tag}CasesLowerSec}}{{{cases_lower_sec}}}",
            f"\\newcommand{{\\{m_tag}CasesCompared}}{{{cases_compared}}}",
        ]
        if all_cvs_f:
            macros.append(f"\\newcommand{{\\{m_tag}MeanFullCV}}{{{statistics.mean(all_cvs_f):.1f}\\%}}")
            macros.append(f"\\newcommand{{\\{m_tag}MeanCmpCV}}{{{statistics.mean(all_cvs_c):.1f}\\%}}")
            macros.append(f"\\newcommand{{\\{m_tag}MeanFullSecCV}}{{{statistics.mean(all_sec_cvs_f):.1f}\\%}}")
            macros.append(f"\\newcommand{{\\{m_tag}MeanCmpSecCV}}{{{statistics.mean(all_sec_cvs_c):.1f}\\%}}")

        sign = "+" if tot_pct >= 0 else ""
        n_rep = len(all_f) // (len(config.tasks) * 10)
        sections.append("\n".join([
            "\\par\\medskip\\noindent\\begin{minipage}{\\linewidth}",
            f"\\noindent\\textbf{{Model: \\texttt{{{tex(model)}}} ({n_rep} repeat{'s' if n_rep != 1 else ''}/case; {len(all_f)} full vs {len(all_c)} compact runs).}}",
            "\\begin{center}\\scriptsize\\setlength{\\tabcolsep}{3.5pt}",
            "\\begin{tabular}{lccrrrrrrr}\\toprule",
            "Task & Full ok & Cmp ok & Full in & Cmp in & $\\Delta$ in & Full s & Cmp s & Full \\$ & Cmp \\$ \\\\\\midrule",
            *rows,
            "\\midrule",
            f"\\textbf{{Overall}} & \\textbf{{{tot_okf}/{len(all_f)}}} & \\textbf{{{tot_okc}/{len(all_c)}}} & \\textbf{{{tot_inf:,.0f}}} & \\textbf{{{tot_inc:,.0f}}} & \\textbf{{{sign}{tot_pct:.1f}\\%}} & \\textbf{{{tot_sf:.2f}}} & \\textbf{{{tot_sc:.2f}}} & \\textbf{{\\${tot_cf:.3f}}} & \\textbf{{\\${tot_cc:.3f}}} \\\\",
            "\\bottomrule\\end{tabular}\\end{center}",
            "\\end{minipage}\\par\\medskip",
        ]))
        print(
            f"[{m_tag}] full={tot_okf}/{len(all_f)} (err={tot_errf}) in={tot_inf:,.1f} (med={med_inf:,.0f}) s={tot_sf:.2f} (med={med_sf:.2f}) ${tot_cf:.3f} | "
            f"compact={tot_okc}/{len(all_c)} (err={tot_errc}) in={tot_inc:,.1f} ({tot_pct:+.1f}%, med={med_inc:,.0f} {med_pct:+.1f}%) "
            f"s={tot_sc:.2f} ({tot_spct:+.1f}%, med={med_sc:.2f} {med_spct:+.1f}%) ${tot_cc:.3f} | "
            f"tasks_lower_in={tasks_lower_input}/10 cases_lower_in={cases_lower_input}/{cases_compared}"
        )
    return "\n\n".join(sections) + "\n", macros


def build_paired_plot(config: mn.ReportConfig, grouped: dict) -> None:
    model = config.models[0]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 4.2), sharey=True)
    ys = list(range(len(config.tasks)))
    labels = list(reversed(config.tasks))
    for idx, task in enumerate(labels):
        rf = grouped[task, "comp580-full", model]
        rc = grouped[task, "comp580-compact", model]
        by_cf_in: dict[str, list[float]] = defaultdict(list)
        by_cc_in: dict[str, list[float]] = defaultdict(list)
        by_cf_s: dict[str, list[float]] = defaultdict(list)
        by_cc_s: dict[str, list[float]] = defaultdict(list)
        for r in rf:
            by_cf_in[r["run"]["case"]].append(r["efficiency"]["tokens"]["input"])
            by_cf_s[r["run"]["case"]].append(r["efficiency"]["seconds"]["total"])
        for r in rc:
            by_cc_in[r["run"]["case"]].append(r["efficiency"]["tokens"]["input"])
            by_cc_s[r["run"]["case"]].append(r["efficiency"]["seconds"]["total"])
        in_ratios = [
            statistics.mean(by_cc_in[c]) / statistics.mean(by_cf_in[c])
            for c in sorted(by_cf_in)
            if statistics.mean(by_cf_in[c]) > 0
        ]
        s_ratios = [
            statistics.mean(by_cc_s[c]) / statistics.mean(by_cf_s[c])
            for c in sorted(by_cf_s)
            if statistics.mean(by_cf_s[c]) > 0
        ]
        ax1.plot([min(in_ratios), max(in_ratios)], [idx, idx], color="#5b8def", alpha=0.5, lw=1.6)
        ax1.scatter(in_ratios, [idx] * len(in_ratios), color="#2b59c3", s=16, zorder=3, label="Case ratio (3-repeat mean)" if idx == 0 else None)
        ax1.scatter([statistics.mean(in_ratios)], [idx], color="#d62828", marker="|", s=140, lw=2.2, zorder=4, label="Mean of 10 case ratios" if idx == 0 else None)

        ax2.plot([min(s_ratios), max(s_ratios)], [idx, idx], color="#e09f3e", alpha=0.5, lw=1.6)
        ax2.scatter(s_ratios, [idx] * len(s_ratios), color="#b5651d", s=16, zorder=3, label="Case ratio (3-repeat mean)" if idx == 0 else None)
        ax2.scatter([statistics.mean(s_ratios)], [idx], color="#d62828", marker="|", s=140, lw=2.2, zorder=4, label="Mean of 10 case ratios" if idx == 0 else None)

    for ax, title in ((ax1, "Input tokens ratio (compact / full)"), (ax2, "Latency ratio (compact / full)")):
        ax.axvline(1.0, color="#444", ls="--", lw=1.0)
        ax.set_xlabel("Ratio (< 1 favors compact)", fontsize=8.5)
        ax.set_title(title, fontsize=9)
        ax.grid(axis="x", alpha=0.25)
    ax1.set_yticks(ys, labels, fontsize=8)
    handles, leg_labels = ax1.get_legend_handles_labels()
    fig.suptitle(f"Per-case Compact / Full Ratios on {model} (10 cases/task, 3 repeats each)", fontsize=9.5, y=0.98)
    fig.legend(handles, leg_labels, loc="upper center", bbox_to_anchor=(0.5, 0.925), ncol=2, fontsize=7.8, frameon=True)
    fig.tight_layout(rect=(0, 0, 1, 0.87))
    fig.savefig(HERE / "paired_plot.pdf")


def main() -> None:
    config = load_config(mn.ReportConfig, [str(HERE / "report.yaml")])
    grouped = mn.runs(config)
    pilot_tex, pilot_macros = build_pilot_table(config, grouped)
    ref_macros = build_ref_macros(config, grouped)
    comp_tex, comp_macros = build_comparison(config, grouped)
    (HERE / "pilot.tex").write_text(pilot_tex, encoding="utf-8")
    (HERE / "comparison.tex").write_text(comp_tex, encoding="utf-8")
    (HERE / "extra_numbers.tex").write_text("\n".join(pilot_macros + ref_macros + comp_macros) + "\n", encoding="utf-8")
    build_paired_plot(config, grouped)
    print(f"wrote pilot.tex, comparison.tex, extra_numbers.tex and paired_plot.pdf in {HERE}")


if __name__ == "__main__":
    main()
