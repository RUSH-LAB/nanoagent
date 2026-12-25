# Specification: the simulated Tushare app

Written 25 December 2026. Nobody signed in, nothing from a cloned repository was run. Built on branch `app-money`, `apps/tushare/`. Read-only: no tool changes anything.

## Connector

Tushare has none of its own that we found. Candidates:

| Connector | Commit | Licence | Note |
| --- | --- | --- | --- |
| **zhewenzhang/tushare_MCP** | `7376464e` | MIT | 47 stars, the one MCP-Persona names: chosen |
| guangxiangdebizi/FinanceMCP | `6a59328b` | MIT | 886 stars, mixes Tushare with many other sources |
| buuzzy/tushare_MCP | `5ff3b882` | MIT | 51 stars |

Names, arguments and Chinese descriptions are copied; LICENSE is kept. The server states no version: `1.0.0` is ours.

## Tools: 8 of about 65

`search_stocks`, `get_stock_basic_info`, `get_stock_daily`, `get_index_daily`, `get_etf_daily`, `get_daily_basic`, `get_income_statement`, `get_fina_indicator`.

Left out: scans, rankings and alpha (ready-made advice), live and minute quotes, sectors, futures, currencies, margin trading, holders, block trades.

## Rules and sources (tushare.pro/document/2, read 2026-12-25)

- doc_id 27, 127, 95: a day's quotes come after the close, so none is dated the run's day; none for a suspended stock. Prices are unadjusted; `pre_close` is ex-rights and the change is against it. Volume in lots (手), turnover in thousands of yuan.
- 32: market value and share counts in ten thousands; the PE of a loss is empty.
- 33: the 12 report types; start_date and end_date are announcement dates. 79: they are report periods.
- From the server: newest 20 quotes, 30 indicator days, 10 periods; trade_date goes before a range.

## Data a case supplies

```json
{"stocks": [{"ts_code": "600519.SH", "name": "贵州茅台", "list_status": "L", "list_date": "20010827", "industry": "白酒"}],
 "daily": {"600519.SH": [{"trade_date": "20260210", "open": 1500.0, "high": 1520.0, "low": 1490.0, "close": 1510.0, "pre_close": 1498.0, "vol": 25000, "amount": 3770000.0}]},
 "daily_basic": {"600519.SH": [{"trade_date": "20260210", "close": 1510.0, "pe": 21.9, "pb": 7.8}]},
 "income": [{"ts_code": "600519.SH", "ann_date": "20251030", "end_date": "20250930", "report_type": "1", "total_revenue": 130000000000, "n_income": 66000000000}]}
```

The numbers above only show the form. Also `index_daily`, `etf_daily` (as `daily`) and `fina_indicator` (as `income`, without report_type). Only `stocks` is required.

The check refuses quotes on a weekend or not before the run's date, a close outside low to high, a `daily_basic` close that is not the daily one, a market value that is not close x shares, a report announced after the run's date, and the same row twice. It cannot know China's holidays.

## Our choices

- The server prints the change against the row before as both 同比 and 环比, which is wrong. Here 同比 is against the same period a year earlier, or absent; 环比 is left out.
- report_type and period are honoured; the server labels one and loses the other.
- search_stocks takes any word, best first, also from the full, English and pinyin names in the data; delisted stocks are found and marked. It says that indexes and ETFs are not searched.
- ETF prices have 3 decimals. 昨收 is shown in every quote.
- Nothing found is an ordinary answer, as in the server; a wrong date, report type or missing argument is an error.
