from pathlib import Path
import importlib
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifiers"))
import weekly_drop as w  # noqa: E402

for n in "12345":
    case = f"00{n}"
    v = importlib.import_module(f"verifier_{case}")
    data = w.load(case, v.NOTICES)
    days = [d for d, _, _ in data["sessions"]]
    for f in v.NOTICES:
        if f["kind"] == "rename":
            old = [t for t, _ in data["trades"].get(f["symbol"], []) if t.date().isoformat() >= f["date"]]
            new = [t for t, _ in data["trades"].get(f["new"], []) if t.date().isoformat() < f["date"]]
            assert not old and not new and data["trades"].get(f["new"]), (case, f)
        if f["kind"] == "split":
            ex = w.ex_date(data, f)
            i = days.index(ex)
            # find the stock's current symbol: follow renames from the notice's symbol
            sym = f["symbol"]
            for first, old, new in w.renames(data):
                if old == sym:
                    sym = new
            before = w.session_close(data, sym, i - 1)
            try:
                after = w.session_close(data, sym, i)
            except Exception:
                continue
            if data["sessions"][i][2] > w.stamp(max(t for ts in data["trades"].values() for t, _ in ts).strftime("%Y-%m-%d %H:%M:%S")):
                continue
            new, old = w.ratio(f)
            jump = float(after / before) / (old / new)
            assert 0.9 < jump < 1.1, (case, f, float(after), float(before), jump)
    print(case, "consistent")
