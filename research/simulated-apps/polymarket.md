# Specification: the simulated Polymarket app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-money`, `apps/polymarket/`.

## Connector

**caiovicentino/polymarket-mcp-server** at `c81ac999`, version 0.3.0, MIT (LICENSE kept), 786 stars: the most used one. Polymarket has none of its own. `connector.json` was read out of its source without running it.

| Candidate | Licence | Why not |
|---|---|---|
| agent-next/polymarket-paper-trader | MIT | a game with paper money, and says so to the agent |
| berlinbra/polymarket-mcp | MIT | read-only |

## Tools: 21 of 45, and 2 of our own

Markets: `search_markets, get_trending_markets, filter_markets_by_category, get_event_markets, get_closing_soon_markets, get_market_details, get_current_price, get_orderbook`
Orders: `create_limit_order, create_market_order, get_open_orders, get_order_history, cancel_order, cancel_market_orders, cancel_all_orders, rebalance_position` (closes a position)
Portfolio: `get_all_positions, get_position_details, get_portfolio_value, get_pnl_summary, get_trade_history`
Ours, by the manager's decision: `get_watchlist, update_watchlist`. MyPCBench's OddsMarket needs a watchlist and no connector has one.

Left out: tools without data in the real server (price history, holders), advice, subscriptions, activity log, batch and smart orders, and duplicates (featured, sports, crypto, spread, volume, liquidity, one order's status). No connector tool redeems a resolved position, so none does here.

## Rules and sources (docs.polymarket.com, read 25 December 2026)

| Rule | Source |
|---|---|
| A winning share pays $1, a losing one 0, $0.50 each when neither applies | concepts/resolution |
| Shown price: midpoint; last trade when the spread is above $0.10 | concepts/prices-orderbook |
| Yes at p matches No at 1 - p: one book seen from two sides | concepts/prices-orderbook, Price Discovery |
| GTC, GTD (3 minutes ahead at least), FOK, FAK; tick; 2 decimals of shares; least size | trading/place-orders |
| Fills at the resting price; open orders reserve money and shares | concepts/order-lifecycle |
| Taker fee = shares x rate x p x (1 - p), 5 decimals; resting orders free | trading/fees |

## Data a case supplies

Positions are never given: they follow from `trades`. The docstring tells every field.

```json
{"user": {"name": "...", "email": "..."}, "cash": 1000.25, "watchlist": [],
 "events": [{"id": "10", "slug": "fed-2026", "title": "Fed decisions 2026", "markets": [{"id": "500001", "conditionId": "0xaa01", "slug": "fed-march",
   "question": "Will the Fed cut rates in March 2026?", "description": "...", "endDate": "2026-03-18T00:00:00Z", "outcomes": ["Yes", "No"], "clobTokenIds": ["1111", "1222"],
   "tags": ["Economics"], "volume": 9000.5, "volume24hr": 101, "volume1wk": 500, "volume1mo": 900, "closed": false, "lastTradePrice": 0.4,
   "orderPriceMinTickSize": 0.01, "orderMinSize": 5, "feeRate": 0.01, "bids": [[0.40, 500], [0.39, 1000]], "asks": [[0.42, 100], [0.43, 300]]}]}],
 "trades": [{"id": "t1", "market": "0xaa01", "outcome": "Yes", "side": "BUY", "price": 0.5, "size": 200, "fee": 0.5, "timestamp": "2026-01-02T10:00:00Z"}],
 "orders": [{"id": "o1", "market": "0xaa01", "outcome": "Yes", "side": "BUY", "price": 0.38, "original_size": 100, "size_matched": 0, "status": "LIVE", "order_type": "GTC", "created_at": "2026-02-08T00:00:00Z"}]}
```

## Not documented, and our choice

- A position's average price is that of all shares bought since it was last empty; realized profit is worked out against it. Fees are shown apart.
- An order's `size` is in USD, as in the server; the answer always gives the shares too. Closing a position sells every share.
- An order above $500 needs `confirm=true`, as in the server; `confirm_above` sets another value. Its other limits are not applied.
- Matching stops at one's own open order: fills stay, the rest is cancelled and the answer says so (concepts/order-lifecycle; the manager's decision). When nothing fills before it, that is an error.
- Profit on a resolved position still held stays unrealized, since no tool redeems it; the P&L summary counts these apart.
- Nobody else trades during a run.
- The cash balance includes what open orders reserve; the server adds that a second time.
- Positions below `min_value` ($1 unless given) are hidden as in the server, but counted in a line.
