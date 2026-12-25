# Specification: the simulated Yahoo Finance app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-yahoo-finance`, `apps/yahoo-finance/`.

## Connector

**Alex2Yang97/yahoo-finance-mcp**, https://github.com/Alex2Yang97/yahoo-finance-mcp at `b9c17654`, version 0.1.1 (MIT, LICENSE kept). Yahoo has no connector of its own.

| Candidate | Licence | Why not |
|---|---|---|
| narumiruna/yfinance-mcp `c5615eb4` | MIT | 214 stars against 378; also has search, screeners and charts |
| DTap's finance server `09416d38` | Apache-2.0 | web pages and a trading account, not Yahoo's data; trading is Robinhood's app |

It is the one Toolathlon uses (its fork of it). `connector.json` comes from its names, signatures and descriptions, listed by its locked mcp 2.1.0.

## Tools: 9 of 9

`get_historical_stock_prices, get_stock_info, get_yahoo_finance_news, get_stock_actions, get_financial_statement, get_holder_info, get_option_expiration_dates, get_option_chain, get_recommendations`

Refused by name: intraday intervals and `5d`. The connector has no search by company name and no start and end dates.

## Rules and sources

yfinance = https://github.com/ranaroussi/yfinance 1.6.0 (`93eb4c23`), which the connector locks.

| Rule | Source |
|---|---|
| Close is adjusted for splits, Adj Close for splits and dividends | notes under the table of finance.yahoo.com/quote/AAPL/history |
| A dividend multiplies earlier closes by 1 - dividend / the close before its ex-date | help.yahoo.com/kb/SLN28256.html |
| Bars hold only days of the period. Weeks from Monday (ytd: from 1 January), whole months only, quarters of those months from the current month (ytd: January) | Yahoo's public chart, `query1.finance.yahoo.com/v8/finance/chart`, observed 2026-12-25 for AAPL, MSFT, 0700.HK, VOD.L, BTC-USD |
| New York's trading days | nyse.com/trade/hours-calendars; other closings since 2000 from Yahoo's AAPL prices |
| 50- and 200-day averages, 10-day and 3-month volumes, 52-week range, market cap | yfinance, `quote.py`, `FastInfo` |
| GBp, ZAc and ILA prices are hundredths of the currency | yfinance, `_CURRENCY_CONVERSIONS` |
| BRK.B is BRK-B; newest rating per firm; strike window and fields | the connector's `server.py` |
| Fields, their order and the form of times | yfinance's scrapers; pandas 3.0.5, run |

## Data a case supplies

The numbers Yahoo shows on the run's date. The docstring of `app.py` tells every field. Adjusted closes, changes, averages, 52-week range, market cap, P/E, yields and option symbols are worked out, never given.

```json
{"tickers": {"AAPL": {
   "name": "Apple Inc.", "type": "EQUITY", "currency": "USD", "exchange": "NMS", "timezone": "America/New_York",
   "last_trade_at": "2026-02-27T16:00:00", "prices": {"file": "001/AAPL.csv"}, "prices_since": "2025-01-01",
   "dividends": [{"date": "2026-02-09", "amount": 0.26}], "splits": [{"date": "2020-08-31", "numerator": 4, "denominator": 1}],
   "info": {"mostRecentQuarter": "2025-12-31", "sector": "Technology", "sharesOutstanding": 14700000000, "trailingEps": 7.9, "dividendRate": 1.04},
   "statements": {"income_stmt": [{"date": "2025-09-30", "Total Revenue": 416161000000}]},
   "holders": {"institutional_holders": [{"Date Reported": "2025-12-31", "Holder": "Vanguard Group Inc", "pctHeld": 0.095, "Shares": 1400000000, "Value": 370000000000}]},
   "options": {"2026-03-20": {"calls": [{"strike": 260, "lastTradeDate": "2026-02-27T15:59:00", "lastPrice": 5.1, "bid": 5.0, "ask": 5.2, "change": 0.3, "volume": 100, "openInterest": 2000, "impliedVolatility": 0.24}], "puts": []}},
   "recommendations": [{"period": "0m", "strongBuy": 6, "buy": 20, "hold": 14, "sell": 1, "strongSell": 1}],
   "upgrades_downgrades": [{"GradeDate": "2026-01-30T14:10:00", "Firm": "Wedbush", "ToGrade": "Outperform", "FromGrade": "Outperform", "Action": "main"}]}},
 "news": [{"tickers": ["AAPL"], "title": "...", "summary": "...", "url": "https://finance.yahoo.com/news/...", "published": "2026-02-26T14:05:00"}]}
```

`AAPL.csv` has the header `Date,Open,High,Low,Close,Volume` and a line for each trading day up to the run's date.

The check refuses: trading days without a price (other exchanges than New York list their holidays in `closed`), prices on closed days, prices not adjusted for a split, holders' percentages that contradict their shares or the total, more float than shares, fractions above 1, revenue or EPS that contradict the statements, option prices that allow a plain riskless gain, two strikes with one symbol.

## Not documented, and our choice

- The history shows `Close` and `Adj Close`, as the tool's description promises. The real server gives one `Close`, the adjusted one, and does not say so.
- Times are UTC as the real server gives them, so a Hong Kong trading day shows as 16:00 UTC of the day before. `get_stock_info` gives the time zone.
- Now is midnight at each exchange: the last price is the last trading day's close.
- Periods start on the same day of the month so many months earlier. `1d` and `5d` with months are refused.
- Not followed in Yahoo's chart for stocks: ytd months without January, weekly bars that start a day before the daily ones, and ytd weeks that take a dividend off Adj Close twice.
- A date decides a case only when that is the case's intended trap.
- For a price in pence, `lastDividendValue` is in pounds, as the rates beside it are.
- An unknown symbol, and a period that starts before the data's prices, are errors. The real server answers with an empty or shorter list.
- A strike window of 0 or less and `months_back` below 1 are refused; the real server ignores them. An empty window or an unknown field gives the whole chain, as its description or code says.
- `dividendYield` is a percentage, `trailingAnnualDividendYield` a fraction, as Yahoo gives them.
- News has no dates, as in the real server. An ETF's capital gains are not shown.
