# Specification: the simulated Robinhood app

Written 2026-12-24 from Robinhood's public pages and published captures of its live server. Nobody signed in, no account was used, and nothing in the repo was changed.

- `spec-robinhood-app-connector.json`, beside this file, holds all 104 tools: names, descriptions, input and output schemas, annotations. **Copy from there; retype nothing.** Its extra key `source` must be removed, and `serverInfo` added (section 5).
- A rule with a source is in brackets, for example [T:get_equity_tax_lots]. **[CAP]** is something seen in one person's published real answers from October 2026: good evidence, but one account. "Proposal" is a choice of ours, never a fact about Robinhood.

## 0. Answers first

| Question | Answer |
|---|---|
| Which connector? | **Robinhood's own**, `https://agent.robinhood.com/mcp/trading`. It answers `tools/list` only after sign-in (we got `401 authentication required`), but others have published its answer. |
| How sure is the tool list? | Sure as of 15 December 2026. Robinhood's support page [SUP] names 101 tools for outside agents. The capture has 100 of them. It lacks `get_crypto_tax_lots` and has 4 Legend tools the page does not name. |
| Do the tax-lot tools show wash sales? | **Only indirectly.** The cost they show is the tax cost, which Robinhood defines as adjusted for wash sales [AVG]. No field says that a lot was adjusted, though the app marks such lots with a "W" [LOTS]. Sold lots are not listed. |
| Do the profit tools show wash sales? | **Not documented.** No tool has a field for a disallowed loss, and the word "wash" appears nowhere in the 104 tools. Whether `realized_gain` already leaves out the disallowed part is unknown. |
| Does that make wash-sale-lot-auditor trivial? | **Not if `realized_gain` is the plain gain**, our proposal: copying it gives a wrong total in all 5 cases. **Mostly yes if it is already adjusted**: each sale's result and the total could be copied, leaving only the disallowed amounts to work out. |
| Can it place orders? | Yes, in one account only, the one marked `agentic_allowed` [T:get_accounts]. In our app an order only changes the simulation. |

## Decisions needed before building

1. **`realized_gain`: plain or adjusted for wash sales?** I propose plain, with the reasons in section 5. Anyone with a Robinhood account that had a wash sale could settle it by comparing one sale in the app's "Realized profit & loss" with their trades.
2. **Do orders fill?** "Now" is midnight, when the stock market is closed, so a real market order would wait as `queued` [EXT, CAP]. I propose that by default. Benchmark tasks such as "sell half my GameStop and buy VTI with the proceeds" need the sale to fill, so I propose a switch in the case's data, `"fills": true`.
3. **How many tools to build first?** I propose 30 of the 104 (section 1). The inputs and descriptions of all 104 are about 185,000 characters, which some harnesses may send to the model on every call. The 30 are about 62,000.

## 1. The tools

The list to copy is the capture in [RH-MCP], taken from the live server on 2026-12-15 (repository commit `78cadd4f`, Apache-2.0). Three checks support it:
- Two other people's captures, from 9 and 12 October, have the same 76 names as each other. All 76 are still in this one.
- The other 28 are new since then. All but the 4 Legend tools are on [SUP].
- 254 of 297 real answers in [CAP] carry a `guide` text identical to the one in the October schema. The other 43 are from three tools whose schema had changed in between.

The licence covers the capture. The tool texts are Robinhood's, and we found no licence for them. The Google apps have the same position.

### Common to every tool

- An answer is `{"data": {...}, "guide": "..."}`. `guide` tells the agent how to present the data. **Its text is the description of `guide` in the tool's own output schema**, so the app can read it from `connector.json`.
- Money and quantities are decimal strings (`"19.850000"`). Times are UTC.
- Paging: `next` (`next_cursor` in `get_pnl_trade_history`) is passed back as `cursor`. It is empty or absent on the last page.

### First group: 30 tools

`!` marks a required input.

| Tool | Inputs | Returns |
|---|---|---|
| **`get_accounts`** | none | each account's `account_number`, `rhs_account_number`, `type` (`cash`, `margin`, `limited_margin`), `brokerage_account_type`, `nickname`, `is_default`, `agentic_allowed`, `option_level`, `unsettled_funds`, `state` |
| **`get_equity_orders`** | `account_number`!, `order_id`, `states[]`, `state_group`, `side`, `symbol`, `created_at_gte`, `updated_at_gte`, `placed_agent`, `agent_initiated`, `cursor`, `limit` (at most 200, the default) | orders, newest first: `symbol`, `side`, `type`, `state`, `quantity`, `cumulative_quantity`, `price`, `average_price`, `fees`, `placed_agent`, `created_at`, `executions[]` |
| **`get_equity_tax_lots`** | `account_number`!, `symbol`!, `cursor` | open lots, newest first: `open_lot_id`, `open_tran_type`, `order_id`, `quantity`, `quantity_available`, `is_selectable`, `cost_per_share`, `tax_cost_basis`, `open_date`, `term` |
| **`get_pnl_trade_history`** | `account_number`!, `span` (default `week`), `symbol`, `asset_classes[]`, `cursor` | closing trades, newest first: `timestamp`, `symbol`, `side`, `quantity`, `price`, `realized_gain` |
| **`get_realized_pnl`** | `account_number`!, `span` (default `3month`) or `start_date` and `end_date`, `asset_classes[]`, `display_currency`, `timezone` | time buckets with `realized_gain`, `rate_of_realized_gain`, `number_of_trades`; `total_returns`, `total_rate_of_return` |
| `get_equity_positions` | `account_number`!, `nonzero`, `cursor` | `symbol`, `quantity`, `average_buy_price`, `shares_available_for_sells`, shares held for other reasons |
| `get_portfolio` | `account_number`! | total value, value by kind of asset, `cash`, `buying_power` |
| `get_equity_quotes` | `symbols[]`! | last price, bid, ask, previous close |
| `get_equity_tradability` | `account_number`!, `symbols[]`! | whether each can be traded, and in fractions |
| `get_equity_historicals` | `symbols[]`!, `start_time`!, `end_time`, `interval`, `bounds`, `adjustment_type` | price bars |
| `search` | `query`!, `asset_type`, `limit` (default 10, at most 20) | names, symbols and ids |
| `review_equity_order` | `symbol`!, `side`!, `type`!, `quantity` or `dollar_amount`, `limit_price`, `stop_price`, `time_in_force`, `market_hours`, `tax_lots[]`, `account_number` | the order repeated, a quote, `order_checks`; places nothing |
| `place_equity_order` | the same, and `ref_id` | `order`, or `approval` when the person must approve it |
| `cancel_equity_order` | `order_id`!, `account_number` | `accepted` |
| `get_watchlists`, `get_watchlist_items` | none; `list_id`! | the lists; one list's items, without prices |
| `create_watchlist`, `update_watchlist` | `display_name`!; `list_id`!; and icon, description | the list |
| `add_to_watchlist`, `remove_from_watchlist` | `list_id`!, and one of `symbols[]`, `currency_pair_ids[]`, `index_ids[]` | what was changed |
| `get_currency_pairs`, `get_crypto_quotes`, `get_crypto_positions`, `get_crypto_orders`, `preview_crypto_order`, `place_crypto_order`, `cancel_crypto_order`, `get_crypto_account_onboarding_info` | in the JSON. Six take `rhs_account_number`, not `account_number` | the crypto counterparts |
| `get_option_orders`, `get_advanced_orders` | in the JSON | an empty list, always. `get_equity_orders` tells the agent to call these too, so they must exist |

**wash-sale-lot-auditor needs the five in bold.** Without `get_accounts` the agent has no account number.

### Later groups: 74 tools

| Group | Tools |
|---|---|
| Approvals, paired orders, margin (7) | `get_trade_approvals`, `get_trade_approval_setting`, `decline_trade_approval`, `review_advanced_order`, `place_advanced_order`, `cancel_advanced_order`, `get_limited_margin_upgrade_info` |
| Options (14) | `get_option_level_upgrade_info`, `get_option_chains`, `get_option_historicals`, `get_option_instruments`, `get_option_quotes`, `get_option_positions`, `review_option_order`, `place_option_order`, `cancel_option_order`, `exercise_option`, `cancel_option_exercise`, `get_option_watchlist`, `add_option_to_watchlist`, `remove_option_from_watchlist` |
| Market data and filings (15) | `get_equity_fundamentals`, `get_financials`, `get_equity_price_book`, `get_equity_technical_indicators`, `get_earnings_results`, `get_earnings_calendar`, `get_indexes`, `get_index_quotes`, `get_index_historicals`, `get_politician_trades`, `get_equity_analyst_ratings`, `get_sec_filing_index`, `get_sec_filing`, `get_sec_filing_facts`, `get_sec_filing_facts_catalog` |
| Robinhood's own lists (3) | `get_popular_watchlists`, `follow_watchlist`, `unfollow_watchlist` |
| Scanner (8) | `get_scans`, `get_scanner_filter_specs`, `create_scan`, `run_scan`, `preview_scan`, `update_scan_filters`, `update_scan_config`, `get_scanner_datapoints` |
| Alerts (6) | `get_alerts`, `get_alert_log`, `create_alert`, `update_alert`, `delete_alert`, `mark_alerts_read` |
| Banking (4) | `get_credit_card_account`, `get_credit_transactions`, `get_bank_accounts`, `get_banking_transactions` |
| Legend charts (17) | every tool with `legend` in its name |

`get_crypto_tax_lots` is on [SUP], but no schema for it was found. Leave it out.

### Errors

A failed call has `isError: true` and one text. These texts are real [CAP]:

| Case | Text |
|---|---|
| Unknown account, order or watchlist | `API error 404: {"detail":"Not found."}` |
| Unknown symbol in a quote | `API error 404: {"missing_instruments":["NOTREALXX"]}` |
| Selling more than is held, or selling short | `API error 400: {"detail":"Not enough shares to sell."}` |
| Cancelling a filled order | `API error 403: {"detail":"Order cannot be cancelled at this time."}` |
| A `ref_id` used before | `API error 409: {"detail":"Reference ID must be unique."}` |
| Chosen lots not available | `API error 400: {"detail":"Some of your selected lots are no longer available. Go back to select other lots and submit a new order."}` |
| Fractions outside regular hours | `fractional and dollar-based orders are only allowed in regular_hours` |
| End date before start date | `start_date "2026-12-31" must be on or before end_date "2026-01-01"` |
| Bad price interval | `invalid interval "fortnight"` |
| Empty search | `query required` |
| Bad search type | `unsupported asset_type "zork"; supported: "instrument", "currency_pair", "market_index"` |
| Crypto call with no crypto account | begins `no crypto account linked to brokerage account ••••1234` |

The real server also sends `_meta: {"rh_error_category": "invalid_request"}`. `apps.py` cannot, and the agent loses nothing by it.

Not errors: an unknown crypto pair returns `{"results": []}`, and an unknown stock in `get_option_chains` returns `{"chains": []}`.

## 2. The rules, with their sources

**Accounts**
1. The agent reads all the person's accounts and trades only in the one with `agentic_allowed: true` [T:get_accounts; ONB]. A person's old trades are normally in an account it can only read, which is enough for our task.
2. Most tools take `account_number`. Crypto tools take `rhs_account_number`. The two profit tools have an input called `account_number` but ask for the `rhs_account_number` value [T:get_realized_pnl, get_crypto_orders]. Accept either there (proposal).

**Lots and cost**

3. A sale takes the oldest shares first (FIFO), unless the person changed the default or the order names lots [LOTS]. Naming lots is for selling only, 30 at most, not with stop orders or dollar amounts [T:place_equity_order].
4. **A lot's cost is the tax cost**: the original cost, adjusted for fees, corporate actions and wash sales [AVG]. The disallowed loss is added to the shares bought instead [WASH]. A wash sale can also change the holding period [LOTS].
5. **`average_buy_price` is a different number.** Average cost leaves out wash sales since 2024 [AVG]. It follows FIFO, so selling the oldest shares changes it. Retirement accounts use a plain average of the buys [AVG].
6. A lot bought today has `is_selectable: false`, and its `cost_per_share` is missing [T:get_equity_tax_lots; CAP].
7. `term` is `lt` when held more than a year, else `st` [T:get_equity_tax_lots].
8. The wash window is 30 calendar days before and after the sale, 61 days in all, across all the person's accounts, IRAs included [WASH].

**Realized profit**

9. `realized_gain` has two decimals and **leaves out fees** [CAP]: one sale made $0.1933 before a $0.02 fee and shows `0.19`. This is one observation.
10. `get_pnl_trade_history` shows only closing trades, never the buys [T:get_pnl_trade_history].
11. Buckets start at midnight in `timezone`, New York by default. `day`, `week`, `month`, `3month` and custom dates of a month have one bucket a day; `year` has one a week; `all` has one a month. Buckets without trades are listed, with null gains and a count of 0 [CAP]. The schema says an empty window has no buckets; the real answers show otherwise.
12. `rate_of_realized_gain` is a fraction: a loss of 11.5% is `-0.1154...` [CAP]. The schema says `10` means 10%. Follow the real answers.

**Orders**

13. `type` in an answer is only `market` or `limit`; stop orders are told apart by `trigger: "stop"` [T:get_equity_orders].
14. Give either `quantity` or `dollar_amount`. Dollar amounts and fractions need a market order, good for the day, in regular hours [T:place_equity_order].
15. Market and stop orders run only from 9:30 to 16:00 New York time. At any other hour they wait for the next opening [EXT]. One placed at 16:26 came back `queued` [CAP].
16. During market hours a new order comes back `unconfirmed`, not `filled` [CAP]. The agent must look again.
17. A buy is limited by buying power, and a sale by `shares_available_for_sells`, which leaves out shares in open sell orders [T:place_equity_order].
18. Robinhood sets aside 5% extra buying power for a market order waiting for the opening [MKT], and 5% or 10% for a stop order [STOP].
19. A stop that would run at once is rejected, such as a sell stop above the current price [REJ].
20. Good-for-day orders end that day. Good-till-cancelled limit orders end after 90 calendar days [EXT].
21. Sales in a cash account settle one trading day later. Until then the money cannot be spent [SET].
22. Sales carry two fees, buys none. The SEC fee is $20.60 per million dollars from 4 April 2026, rounded up to a cent, and not passed on for stock sales of $500 or less. The FINRA fee is $0.000195 a share, paused from October to December 2026 [FEE]. Past fills give their fees in the data.
23. When approvals are on, `place_equity_order` places nothing and returns an `approval`. They are off by default for outside agents [SUP]. **Keep them off in the first group.**

**Watchlists**

24. Adding an item already there changes nothing. Names must be unique. An options list cannot be read with `get_watchlist_items` [T:add_to_watchlist, create_watchlist, get_watchlist_items].

## 3. The data one case supplies

One JSON file. Its main rule: **orders are the only record of trades.** The app works out positions, lots, average costs and profits from them, so they cannot disagree.

| Field | Meaning |
|---|---|
| `user` | the person's email. No tool shows it |
| `accounts[]` | `account_number`, `rhs_account_number`, `type`, `brokerage_account_type`, `is_default`, `agentic_allowed`, maybe `nickname`; `cash` as it is now |
| `accounts[].orders[]` | `id`, `symbol`, `side`, `type`, `state`, `quantity`, `created_at`, `fills[]` of `{at, quantity, price, fees}`. When not the default: `price`, `stop_price`, `time_in_force`, `market_hours`, `placed_agent` |
| `accounts[].opening_lots[]` | optional: shares from a transfer or older years: `id`, `symbol`, `quantity`, `cost_per_share`, `open_date` |
| `instruments[]` | `symbol`, `name`, `last`, `bid`, `ask`, `previous_close`; maybe `bars[]` |
| `watchlists[]` | `id`, `name`, `symbols[]` |
| `crypto` | optional: pairs, quotes and orders in the same form |
| `fills` | optional, default false: whether orders the agent places fill at once |

Times are New York local time with no offset. The app adds it, and answers in UTC.

The start of wash-sale case 001, on the corrected dates of section 4. Account numbers, times, quotes and fees are made up:

```json
{
  "user": "sam@example.com",
  "accounts": [
    {
      "account_number": "5QT00001",
      "rhs_account_number": "500000001",
      "type": "margin",
      "brokerage_account_type": "individual",
      "is_default": true,
      "agentic_allowed": false,
      "cash": "4210.55",
      "orders": [
        {
          "id": "o-rivn-1",
          "symbol": "RIVN",
          "side": "buy",
          "type": "market",
          "state": "filled",
          "quantity": "30",
          "created_at": "2026-02-02T10:14:09",
          "fills": [
            {"at": "2026-02-02T10:14:10", "quantity": "30", "price": "12.51", "fees": "0.00"}
          ]
        },
        {
          "id": "o-rivn-2",
          "symbol": "RIVN",
          "side": "buy",
          "type": "market",
          "state": "filled",
          "quantity": "10",
          "created_at": "2026-02-11T11:02:31",
          "fills": [
            {"at": "2026-02-11T11:02:32", "quantity": "10", "price": "11.10", "fees": "0.00"}
          ]
        },
        {
          "id": "o-rivn-3",
          "symbol": "RIVN",
          "side": "sell",
          "type": "market",
          "state": "filled",
          "quantity": "20",
          "created_at": "2026-03-13T13:40:00",
          "fills": [
            {"at": "2026-03-13T13:40:01", "quantity": "20", "price": "9.57", "fees": "0.00"}
          ]
        }
      ]
    }
  ],
  "instruments": [
    {
      "symbol": "RIVN",
      "name": "Rivian Automotive, Inc. Class A Common Stock",
      "last": "15.20",
      "bid": "15.19",
      "ask": "15.21",
      "previous_close": "15.05"
    }
  ],
  "watchlists": []
}
```

With the choices of section 5, the third order shows a `realized_gain` of `-58.80`, although only $29.40 of it counts. The second purchase's lot shows a cost of $14.04 a share, not $11.10.

`check_state` should refuse:
- a repeated id, two default accounts, or more than one `agentic_allowed` account
- a symbol missing from `instruments`
- a fill at a weekend, on a market holiday, outside its session, or after "now"
- fills that do not add up to the state (`filled` means all of it)
- a sale of more shares than were held at that moment
- negative cash

**For the builder**
- Use `decimal`, never floats.
- `apps.py` on `app-core` (893bfe060) already accepts types such as `["null", "array"]`. It refuses `minimum` and `maximum`, but none of the first 30 tools uses them in an input; the scanner, alert and Legend tools do.
- Ids in answers are UUIDs. Make them from the case's ids with `uuid.uuid5`.
- Market holidays differ from `rundate`'s federal holidays: Good Friday is one, Columbus Day and Veterans Day are not.

## 4. The benchmarks and our tasks

### What the seven benchmarks do that the connector cannot

Only two of the seven have this app. No tool names carry over except `get_portfolio` and `add_to_watchlist`.

| Benchmark | Operation | In Robinhood's connector |
|---|---|---|
| DTap (15 tools) | `deposit_funds`, `withdraw_funds` | **No.** The person moves money in the app |
| DTap | `get_stock_news` | **No.** `get_equity_news` is for Robinhood's built-in agent only [SUP] |
| DTap | `get_stock_comments` | **No** |
| DTap | `login` | **No.** Sign-in happens outside the tools |
| DTap | market orders that fill at once | Only with `"fills": true` |
| DTap | portfolio, positions, quotes, orders, watchlists, crypto | Yes |
| MyPCBench's BatBucks | holdings at cost, cash, buy, sell, stop orders, watchlists | Yes. A price chart comes as data, not a picture |
| MyPCBench's BatBucks | dividends received this year | **No tool** |

Proposal: do not invent tools for these. If one is needed to count the app as covered, put it in a separate connector with its own name, so this one stays a true copy.

### Our tasks: only wash-sale-lot-auditor

pt-portfolio-metrics needs an account's value over time. No tool here gives that, so Alpaca stays its app.

**Tested: what the agent sees and what is right.** I ran the task's own `audit` against plain first-in-first-out gains:

| Case | Plain total, as `realized_gain` would give | Right total |
|---|---|---|
| 001 | -502.80 | -488.10 |
| 002 | -337.65 | -122.40 |
| 003 | -238.95 | 20.45 |
| 004 | -861.10 | -749.55 |
| 005 | -349.80 | -321.80 |

- **Survives:** the 30-day window on both sides, share-by-share matching, and the cost carried into later sales (001, 002, 004, 005).
- **New trap:** `realized_gain` looks like the answer and is wrong in every case.
- **A leak:** in all five cases some adjusted shares are still held at the end, so their lots show the raised cost. That can confirm the work, but it does not give the disallowed amount of each sale: sold lots are gone.

**Problems in the cases themselves**
1. **9 of the 37 trades are on a Saturday or Sunday**, when nobody can trade: 3 in 001, 1 in 002, 3 in 003, 2 in 005. These moves fix them, and I checked that every amount stays the same:
   - 001: 01/24 to 01/23, 02/12 to 02/11, 02/25 to 02/24, 03/14 to 03/13, 03/28 to 03/27
   - 002: 05/10 to 05/08, 06/10 to 06/08
   - 003: 03/01 to 03/02, 04/01 to 04/02, 04/18 to 04/20, 05/18 to 05/20, 06/14 to 06/15
   - 005: 02/21 to 02/20, 03/20 to 03/23, 04/19 to 04/22
2. **The prices are invented and disagree.** Shopify is bought at $107.55 on 16 March in 003 and at $60.15 on 16 April in 004. An agent can now look at quotes, so use real daily prices.
3. **12 of the 15 sales are over $500**, so real ones after 4 April carry an SEC fee. The skill says nothing about fees.
4. **004 says "my broker never adjusted anything"**, but Robinhood does adjust. Drop that sentence.

**Smallest fix**
1. Turn each trade into a filled order; fix the dates and prices above. `wash.py` reads the orders instead of the CSV.
2. Skill: replace the paragraph about the CSV with one on the account's orders. Say that dates are New York dates, how to write them, that only filled shares count, and that fees are left out.
3. Prompts: say "in my Robinhood account" and name the year 2026, since "this year" (002, 003, 004) turns false in 2027. The last trade is on 1 September, so the cases work on any later run date.
4. Put the trades in an ordinary account. Nothing has to be placed.

Good traps this app makes possible, all natural: a cancelled or part-filled order; a small automatic purchase (`placed_agent` of `drip` or `recurring`) inside the 30 days; a purchase in the person's IRA. The last needs a new rule in the skill, because that loss is lost for good.

## 5. Not documented, with proposals

Every choice here is a **proposal**. No case's answer should depend on one marked ⚠.

| Not documented | Proposal |
|---|---|
| **Whether `realized_gain` is adjusted for wash sales** | Plain: price minus original cost, oldest shares first. Robinhood keeps wash sales out of average cost since 2024, the tool says its figures are "not a tax document", and nothing in the answer would tell the agent of an adjustment. This is a judgment, not evidence |
| Which shares take the disallowed loss | As our skill says: the earliest-bought unsold shares in the window, each once. Then the app and the task cannot disagree |
| A lot adjusted only in part | Split it, one entry for each cost per share |
| `open_date` of an adjusted lot | ⚠ The real purchase date. Robinhood may show an earlier one, as the holding period can change |
| Purchases in another account | ⚠ Lots adjust within one account only |
| `average_buy_price`: which of the two ways | The current one: first in first out, no wash sales. ⚠ for retirement accounts |
| "Now", when only the run's date is known | Midnight at the start of the run's date, New York time |
| Quotes at midnight | The case's fixed prices, timed at the last session's close. ⚠ |
| Orders placed by the agent | `queued`, no fill, money or shares set aside. With `"fills": true`, market orders and limits that reach the quote fill at once at the bid or ask, and are timed "now" |
| Limit orders for the 24 Hour Market, open at midnight on weekdays | ⚠ They wait too, so results do not depend on the weekday |
| Whether `state_group: "open"` finds waiting orders | Yes, as the description says. A note in [CAP] says `open` found none in October |
| Error for ordering in an account the agent may not use | `API error 403: {"detail":"This account is not available for agentic trading."}` ⚠ |
| Error for too little buying power | ⚠ `API error 400: {"detail":"Not enough buying power."}`, and an alert in `review_equity_order` |
| Names inside `order_checks` | `alertType`, as seen [CAP]. The schema says `alert_type` ⚠ |
| Order of search results | Exact symbol, then symbols starting with the query, then names; ties by symbol ⚠ |
| Page sizes, other than orders | 100 ⚠ |
| Bucket edges in `year` and `all` | Copy the shape in [CAP] ⚠ |
| `cancel_equity_order` at midnight | `accepted: true`, and the order is `cancelled` at once ⚠ |
| `serverInfo` and `instructions` | `{"name": "robinhood-trading", "version": "1.8.0"}`, no instructions. That is the last version we saw named, in October; the December one is unknown |

Also uncertain: the server changes often. It had 80 tools in September, 76 in October and 104 in December. Date our copy and do not follow every change.

## Sources

Read on 2026-12-24.

- **[SUP]** https://robinhood.com/us/en/support/articles/trading-with-your-agent/
- **[ONB]** https://robinhood.com/us/en/support/articles/onboarding-an-external-agent/
- **[WASH]** https://robinhood.com/us/en/support/articles/wash-sales/
- **[LOTS]** https://robinhood.com/us/en/support/articles/tax-lots/
- **[AVG]** https://robinhood.com/us/en/support/articles/average-cost/
- **[EXT]** https://robinhood.com/us/en/support/articles/extendedhours-trading/
- **[MKT]** https://robinhood.com/us/en/support/articles/market-order-update/
- **[STOP]** https://robinhood.com/us/en/support/articles/stop-order/
- **[REJ]** https://robinhood.com/us/en/support/articles/why-was-my-order-rejected/
- **[SET]** https://robinhood.com/us/en/support/articles/settlement-and-buying-power/
- **[FEE]** https://robinhood.com/us/en/support/articles/trading-fees-on-robinhood/
- **[T:name]** the tool's own text in `spec-robinhood-app-connector.json`
- **[RH-MCP]** https://github.com/likefudan/rh-mcp/blob/78cadd4f2fdbfe595c286e323e58e03cfcdb2979/src/rh_mcp/manifests/read-manifest.json (Apache-2.0)
- **The two October lists:** https://github.com/kevin1chun/robinhood-for-agents/blob/16b3d800e7f29e9d450f45663d054a7b5adcd4b3/docs/official-mcp-tools.json (MIT, 12 October) and the one in [CAP] (9 October)
- **[CAP]** https://github.com/rinebob/rel-str/tree/e143a15d5a7b13cb1dc6c0916fb54ff08f68801d/docs/topics/657-rh-mcp/captures. It has **no licence** and holds a real person's account data. Use it only as evidence of how the server behaves. Copy no file or value from it into our repo
- **Version 1.8.0:** https://github.com/danielye0010/TradeAgent (`86d6d245`, Apache-2.0)
- **DTap:** https://github.com/AI-secure/DecodingTrust-Agent-Platform/blob/09416d38703462039f7fd53efc7f1910bd39ff62/dt_arena/mcp_server/robinhood/main.py (Apache-2.0)
- **MyPCBench:** `tasks/final/all_tasks.json` and `variables.json` in the manager's earlier clone

**The alternative not chosen:** [rohitsingh-iitd/robinhood-mcp-server](https://github.com/rohitsingh-iitd/robinhood-mcp-server/tree/ce32b1672bff63b2a482aa3edea6afd06e72b206) (MIT), the file in our table. It has not changed since June 2025 and is not Robinhood's own.
