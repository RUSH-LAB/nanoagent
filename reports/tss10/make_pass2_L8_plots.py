"""Figures 7 and 8 of section 8, redrawn for the report (pass 2). A NEW script: make_comparison.py and make_numbers.py
are not touched. It reads only comparison_ecmp.json (DeepSeek V4.1 Flash, errored runs counted as failures), the same
numbers the per-task plots of make_comparison.py and make_numbers.py draw from, and writes

    pass2_L8_flag.pdf     (Figure 7, fig:cmp-ds)  flag off against flag on, per task and over all tasks
    pass2_L8_harness.pdf  (Figure 8, fig:main)    codex, pi and our two arms, per task and over all tasks

    uv run --with matplotlib make_pass2_L8_plots.py [comparison_ecmp.json] [output folder]

Tasks are in the order of Table 8 (tab:tasksum). Runs right count every errored run as a failure. The token means are
over the same runs, errored ones included, as in make_numbers.py's main_plot_errors.pdf (on DeepSeek only pi had
errored runs).
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HERE = Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("comparison_ecmp.json")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE

# Table 8's order, its short names (broken over two lines where a name is too wide for its group at 8 pt), and each task's macro stem in comparison_ecmp.json (the \T.. macros of report.tex).
TASKS = [
    ("alaska-\naam60", "AlaskaAamSixZeroFlightPolicy"),
    ("ipa", "IpaFlightPolicy"),
    ("black-\nbaud", "BlackbaudFlightPolicy"),
    ("tamucc", "TamuccFlightPolicy"),
    ("nebr-\naska", "NebraskaFlightPolicy"),
    ("ener-\ngy", "EnergyCorporateFlightBooking"),
    ("market-\ning", "MarketingFlightBooking"),
    ("ship-\nping", "ShippingCompanyFlightBooking"),
    ("tele-\ncom", "TelecommunicationsFlightBookingVOne"),
    ("pharma", "PharmaDistributorFlightBookingVOne"),
]
ALL = "all\ntasks"
LONG = 7  # Table 8 lists the seven long handbooks first, then the three short ones (shipping, telecom, pharma)

# One colour per harness, the same in both figures. Our arms in colour (flag on hatched, for grayscale print),
# the reference harnesses in grays.
STYLE = {
    "Codex": dict(label="codex", color="#4d4d4d"),
    "Pi": dict(label="pi", color="#b3b3b3"),
    "Nanoagent": dict(label="nanoagent (flag off)", color="#3b6ea8"),
    "NanoagentBloom": dict(label="nanoagent-bloom (flag on)", color="#e3a92b", hatch="////", edgecolor="#7a5a12"),
}

plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 8,
                     "ytick.labelsize": 8, "legend.fontsize": 8, "hatch.linewidth": 0.5,
                     "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})


def series(n: dict, arm: str) -> tuple[list[float], list[float]]:
    """Runs right (%) and mean input tokens per run, per task in Table 8's order, then over all tasks."""
    right = [100 * n[f"{t}{arm}Right"] / n[f"{t}{arm}Runs"] for _, t in TASKS] + [n[f"{arm}AccuracyCase"]]
    tokens = [n[f"{t}{arm}Input"] for _, t in TASKS] + [n[f"{arm}Input"]]
    return right, tokens


def draw(n: dict, arms: list[str], file: Path, log_tokens: bool) -> None:
    labels = [name for name, _ in TASKS] + [ALL]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(6.5, 3.3), sharex=True, gridspec_kw=dict(height_ratios=(1, 1), hspace=0.12))
    width = 0.84 / len(arms)
    xs_all = range(len(labels))
    for i, arm in enumerate(arms):
        style = dict(STYLE[arm])
        label = style.pop("label")
        style.setdefault("edgecolor", "white")
        style["linewidth"] = 0.4
        right, tokens = series(n, arm)
        xs = [x + (i - (len(arms) - 1) / 2) * width for x in xs_all]
        top.bar(xs, right, width, label=label, **style)
        low, high = n[f"{arm}AccuracyLow"], n[f"{arm}AccuracyHigh"]
        top.errorbar(xs[-1], right[-1], yerr=[[right[-1] - low], [high - right[-1]]], fmt="none", color="black", lw=0.7, capsize=2)
        bottom.bar(xs, [t / 1000 for t in tokens], width, **style)
    # the "all tasks" group is set apart from the tasks, and the three short handbooks from the seven long ones
    for ax in (top, bottom):
        ax.axvline(len(TASKS) - 0.5, color="black", lw=0.5, ls=":")
        ax.axvline(LONG - 0.5, color="#999999", lw=0.5, ls="--")
        ax.tick_params(axis="x", length=0)
        ax.grid(axis="y", color="#e6e6e6", lw=0.5)
        ax.set_axisbelow(True)
    top.set_ylim(0, 100)
    top.set_yticks([0, 25, 50, 75, 100])
    top.set_ylabel("Runs right (%)")
    top.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=len(arms), frameon=False, handlelength=1.6, columnspacing=1.4)
    if log_tokens:
        bottom.set_yscale("log")
        ticks = [10, 30, 100, 300, 1000]
        bottom.set_ylim(5, 1500)
        bottom.yaxis.set_major_locator(FixedLocator(ticks))
        bottom.yaxis.set_minor_locator(NullLocator())
        bottom.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        bottom.set_ylabel("Input tokens per run\n(thousands, log scale)")
    else:
        bottom.set_ylabel("Input tokens per run\n(thousands)")
    bottom.set_xticks(list(xs_all), labels)
    under = bottom.get_xaxis_transform()
    for lo, hi, text in ((0, LONG - 1, "seven long handbooks"), (LONG, len(TASKS) - 1, "three short handbooks")):
        bottom.annotate("", xy=(lo - 0.4, -0.36), xytext=(hi + 0.4, -0.36), xycoords=under, textcoords=under,
                        arrowprops=dict(arrowstyle="-", color="#666666", lw=0.6), annotation_clip=False)
        bottom.text((lo + hi) / 2, -0.40, text, transform=under, ha="center", va="top", fontsize=8, color="#444444")
    fig.align_ylabels((top, bottom))
    fig.savefig(file, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def main() -> None:
    n = json.loads(SOURCE.read_text(encoding="utf-8"))["numbers"]
    OUT.mkdir(parents=True, exist_ok=True)
    draw(n, ["Nanoagent", "NanoagentBloom"], OUT / "pass2_L8_flag.pdf", log_tokens=False)
    draw(n, ["Codex", "Pi", "Nanoagent", "NanoagentBloom"], OUT / "pass2_L8_harness.pdf", log_tokens=True)
    print(f"wrote pass2_L8_flag.pdf and pass2_L8_harness.pdf in {OUT}")


if __name__ == "__main__":
    main()
