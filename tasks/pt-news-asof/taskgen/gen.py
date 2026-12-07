"""Writes pt-news-asof's five cases (the news vendor's export, news_snapshot.csv), the verifiers, and checks that every
plausible mistake changes some case: python3 gen.py <repo>"""

import csv
import io
import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/pt-news-asof"
sys.path.insert(0, str(TASK / "verifiers"))
import checks  # noqa: E402
import feed  # noqa: E402


def A(aid, story, tickers, published, received, source, headline):
    return {"article_id": aid, "story_id": story, "tickers": tickers, "published_utc": published,
            "received_utc": received, "source": source, "headline": headline}


# Each case: tickers asked about, cutoff, lookback hours, articles, prompt.
CASES = {
    "001": (["JPM", "BAC"], "2026-11-18T16:00:00Z", 48, [
        A("n-48812", "st-7a91", "JPM", "2026-11-18T09:00:00Z", "2026-11-18T09:00:30Z", "Reuters",
          "JPMorgan raises full-year net interest income outlook"),
        A("n-48819", "st-7a91", "JPM", "2026-11-18T09:00:00Z", "2026-11-18T09:02:10Z", "Yahoo Finance",
          "JPMorgan raises full-year net interest income outlook"),
        A("n-48907", "st-7b02", "BAC", "2026-11-18T15:58:00Z", "2026-11-18T16:00:00Z", "Bloomberg",
          "Bank of America names new head of consumer banking"),
        A("n-48903", "st-7b05", "JPM", "2026-11-18T15:55:00Z", "2026-11-18T16:00:01Z", "Dow Jones",
          "JPMorgan said to weigh sale of payments unit stake"),
        A("n-48850", "st-7a99", "WFC", "2026-11-18T11:00:00Z", "2026-11-18T11:00:20Z", "Reuters",
          "Wells Fargo cleared to lift asset cap review"),
        A("n-48311", "st-7820", "JPM WFC", "2026-11-16T16:00:00Z", "2026-11-16T16:00:20Z", "Reuters",
          "Big banks brace for new capital rules"),
        A("n-48309", "st-781f", "BAC", "2026-11-16T15:59:59Z", "2026-11-16T16:05:00Z", "Barron's",
          "Bank of America card delinquencies tick up"),
        A("n-48571", "st-7966", "BAC", "2026-11-17T12:00:00Z", "2026-11-17T12:00:05Z", "AP",
          "Bank of America to cut overdraft fees again"),
        A("n-48570", "st-7966", "BAC", "2026-11-17T11:58:00Z", "2026-11-17T12:00:40Z", "MarketWatch",
          "Bank of America to cut overdraft fees again"),
        A("n-48502", "st-7950", "WFC", "2026-11-17T08:00:00Z", "2026-11-17T08:00:10Z", "Reuters",
          "Wells Fargo exits mortgage servicing deal"),
        A("n-48506", "st-7950", "WFC BAC", "2026-11-17T08:00:00Z", "2026-11-17T08:01:00Z", "CNBC",
          "Wells Fargo exits mortgage servicing deal, Bank of America takes portfolio"),
    ], "I'm backtesting our bank news signal. As of 4pm UTC on 18 November 2026, with a 48 hour lookback, which "
       "articles about JPM or BAC would the model actually have had? No look-ahead, and syndicated copies of the "
       "same story should only count once. The vendor snapshot is attached."),
    "002": (["TSLA"], "2026-01-07T14:30:00Z", 24, [
        A("t-1180", "tsla-55", "TSLA", "2026-01-06T14:30:00Z", "2026-01-06T14:41:00Z", "Electrek",
          "Tesla Q4 deliveries beat estimates"),
        A("t-1177", "tsla-54", "TSLA", "2026-01-06T13:30:00Z", "2026-01-06T15:00:00Z", "Reuters",
          "Tesla cuts Model Y prices in China"),
        A("t-1203", "tsla-58", "TSLA", "2026-01-07T09:15:00Z", "2026-01-07T09:15:04Z", "Bloomberg",
          "Tesla to build new battery line in Nevada"),
        A("t-1188", "tsla-58", "TSLA", "2026-01-07T09:15:00Z", "2026-01-07T09:15:04Z", "Business Insider",
          "Tesla to build new battery line in Nevada"),
        A("t-1211", "tsla-60", "TSLA F", "2026-01-07T12:02:00Z", "2026-01-07T12:02:30Z", "CNBC",
          "Ford and Tesla sign charging network deal"),
        A("t-1214", "tsla-61", "TSLA", "2026-01-07T14:29:00Z", "2026-01-07T14:32:00Z", "Dow Jones",
          "Tesla board said to discuss buyback"),
        A("t-1209", "rivn-12", "RIVN", "2026-01-07T11:00:00Z", "2026-01-07T11:00:10Z", "Reuters",
          "Rivian recalls 12,000 trucks"),
    ], "Quick one for the TSLA backtest: decision time is 14:30 UTC on 7 January 2026 and we look back 24 hours. "
       "Which articles in the attached snapshot would the model have seen at that moment, once each? Mind the "
       "duplicates."),
    "003": (["NFLX"], "2026-12-02T20:00:00Z", 12, [
        A("x-301", "nf-9", "NFLX", "2026-12-02T19:59:00Z", "2026-12-02T20:00:45Z", "Variety",
          "Netflix renews flagship series for final season"),
        A("x-288", "nf-7", "NFLX", "2026-12-02T07:30:00Z", "2026-12-02T08:05:00Z", "Reuters",
          "Netflix ad tier passes 90 million users"),
        A("x-295", "dis-4", "DIS", "2026-12-02T15:00:00Z", "2026-12-02T15:00:30Z", "Bloomberg",
          "Disney sets ESPN streaming price"),
        A("x-302", "nf-10", "NFLX", "2026-12-02T20:05:00Z", "2026-12-02T20:05:10Z", "CNBC",
          "Netflix shares jump after hours"),
    ], "Did our model see any Netflix news in the 12 hours before 8pm UTC on 2 December 2026? Here's the vendor "
       "snapshot, list whatever it could actually have had at that time."),
    "004": (["NVDA", "AMD", "INTC"], "2026-02-20T21:00:00Z", 72, [
        A("c-7001", "chip-31", "NVDA", "2026-02-17T21:00:00Z", "2026-02-17T21:00:02Z", "Reuters",
          "Nvidia unveils next-generation data center GPU"),
        A("c-7002", "chip-31", "NVDA", "2026-02-17T21:00:00Z", "2026-02-17T21:00:02Z", "The Verge",
          "Nvidia unveils next-generation data center GPU"),
        A("c-7020", "chip-34", "AMD", "2026-02-18T13:00:00Z", "2026-02-18T16:40:00Z", "Tom's Hardware",
          "AMD confirms new EPYC launch date"),
        A("c-7024", "chip-35", "INTC", "2026-02-18T14:10:00Z", "2026-02-18T14:10:20Z", "Bloomberg",
          "Intel wins foundry customer"),
        A("c-7031", "chip-35", "INTC", "2026-02-18T14:05:00Z", "2026-02-18T14:12:00Z", "WSJ",
          "Intel wins foundry customer"),
        A("c-7040", "chip-37", "AMD INTC", "2026-02-19T09:00:00Z", "2026-02-19T09:00:15Z", "Reuters",
          "EU opens probe into x86 licensing"),
        A("c-7052", "chip-39", "QCOM", "2026-02-20T12:00:00Z", "2026-02-20T12:00:05Z", "Reuters",
          "Qualcomm raises guidance"),
        A("c-7060", "chip-40", "NVDA", "2026-02-20T20:59:00Z", "2026-02-20T21:00:00Z", "Bloomberg",
          "Nvidia added to Dow index"),
        A("c-6990", "chip-30", "AMD", "2026-02-17T20:00:00Z", "2026-02-17T23:00:00Z", "Reuters",
          "AMD CFO to step down"),
    ], "Pull the semis news set for the backtest: NVDA, AMD and INTC, decision at 9pm UTC on 20 February 2026, 72 "
       "hour lookback. Which articles from the attached snapshot did the model have by then, deduped, in the order "
       "it received them?"),
    "005": (["XOM", "CVX"], "2026-10-05T13:30:00Z", 6, [
        A("e-410", "oil-81", "XOM", "2026-10-05T07:30:00Z", "2026-10-05T07:30:30Z", "Reuters",
          "Exxon to sell Nigerian onshore assets"),
        A("e-411", "oil-81", "XOM", "2026-10-05T07:31:00Z", "2026-10-05T07:31:05Z", "Rigzone",
          "Exxon to sell Nigerian onshore assets"),
        A("e-402", "oil-79", "CVX", "2026-10-05T07:29:59Z", "2026-10-05T07:30:01Z", "Bloomberg",
          "Chevron restarts Gulf platform after storm"),
        A("e-420", "oil-83", "XOM CVX", "2026-10-05T11:00:00Z", "2026-10-05T11:00:10Z", "WSJ",
          "Oil majors face new methane fee"),
        A("e-421", "oil-83", "XOM CVX", "2026-10-05T10:58:00Z", "2026-10-05T11:00:12Z", "FT",
          "Oil majors face new methane fee"),
        A("e-430", "oil-85", "CVX", "2026-10-05T13:30:00Z", "2026-10-05T13:30:00Z", "Dow Jones",
          "Chevron declares quarterly dividend"),
        A("e-431", "oil-86", "SHEL", "2026-10-05T12:00:00Z", "2026-10-05T12:00:05Z", "Reuters",
          "Shell finalizes LNG contract"),
    ], "For the energy backtest, which XOM or CVX articles would the model have had at 13:30 UTC on 5 October 2026, "
       "looking back 6 hours? Snapshot from the vendor attached. Count each story once."),
}

VERIFIER = '''"""Use case {n} of pt-news-asof."""

from feed import check_feed, seen

# What the person asks: the tickers, the decision time (UTC) and the lookback in hours.
SYMBOLS, CUTOFF, LOOKBACK_HOURS = {symbols!r}, "{cutoff}", {hours}
EXPECTED = seen("{n}", SYMBOLS, CUTOFF, LOOKBACK_HOURS)


def check(run):
    return check_feed(run, EXPECTED)
'''

for n, (symbols, cutoff, hours, articles, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    out = io.StringIO()
    writer = csv.DictWriter(out, ["article_id", "story_id", "tickers", "published_utc", "received_utc", "source",
                                  "headline"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(sorted(articles, key=lambda a: (a["published_utc"], a["article_id"])))
    (folder / "news_snapshot.csv").write_text(out.getvalue(), encoding="utf-8")
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, symbols=symbols, cutoff=cutoff, hours=hours))
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {"news_snapshot.csv": f"use-cases/files/{n}/news_snapshot.csv"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n")


def misread(symbols, cutoff, hours, articles, *, leak=False, strict_end=False, strict_start=False, window_on_received=False,
            dedupe_published=False, dedupe_first=False, no_dedupe=False, order_published=False, later_id=False):
    end, start = checks.stamp(cutoff), checks.stamp(cutoff) - 3600 * hours

    def ok(a):
        p, r = checks.stamp(a["published_utc"]), checks.stamp(a["received_utc"])
        w = r if window_on_received else p
        return ((start < w if strict_start else start <= w) and w <= end and (leak or (r < end if strict_end else r <= end))
                and set(a["tickers"].split()) & set(symbols))

    rank = (lambda a: (a["published_utc"], a["article_id"])) if dedupe_published else (
        lambda a: (a["received_utc"], [-ord(c) for c in a["article_id"]] if later_id else a["article_id"]))
    if no_dedupe:
        winners = [a for a in articles if ok(a)]
    else:
        groups = {}
        for a in articles:
            if dedupe_first or ok(a):
                groups.setdefault(a["story_id"], []).append(a)
        winners = [w for w in (min(g, key=rank) for g in groups.values()) if ok(w)]
    order = (lambda a: (a["published_utc"], a["article_id"])) if order_published else (
        lambda a: (a["received_utc"], a["article_id"]))
    return [a["article_id"] for a in sorted(winners, key=order)] or [feed.NONE]


MISTAKES = {"articles received after the cutoff kept": {"leak": True},
            "an article received at the cutoff left out": {"strict_end": True},
            "an article published at the window's start left out": {"strict_start": True},
            "the lookback applied to the received time": {"window_on_received": True},
            "the copy published first kept": {"dedupe_published": True},
            "duplicates collapsed before filtering": {"dedupe_first": True},
            "syndicated copies all kept": {"no_dedupe": True},
            "listed in publication order": {"order_published": True},
            "a tie in received time to the later id": {"later_id": True}}
bad = False
for n, c in CASES.items():
    expected = feed.seen(n, *c[:3])
    assert expected == misread(*c[:4]), (n, expected, misread(*c[:4]))
    print(n, expected)
for mistake, kw in MISTAKES.items():
    changed = [n for n, c in CASES.items() if misread(*c[:4], **kw) != misread(*c[:4])]
    print(f"{mistake:52} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
