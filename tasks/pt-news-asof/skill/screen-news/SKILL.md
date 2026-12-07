---
name: screen-news
description: Pick the news articles a trading model could actually have seen at a decision time, for a backtest without look-ahead, from a news vendor's snapshot, with syndicated copies of a story counted once.
---

# Screen the news a model saw at a decision time

Someone backtesting a trading model gives you their news vendor's snapshot (`news_snapshot.csv`), the tickers, the decision time and a lookback in hours. List the articles the model could have had at that moment.

## The snapshot

Each row is one article: `article_id`; `story_id`, shared by the syndicated copies of one story; `tickers`, the tickers it is tagged with, separated by spaces; `published_utc`, when it was published; `received_utc`, when the vendor's feed first delivered it to us; `source` and `headline`. Times are UTC (`2026-11-18T16:00:00Z`).

## Which articles count

1. **No look-ahead.** The model had an article only if it was **received** at or before the decision time: an article received even a second later was not there, whenever it was published.
2. **The lookback is on publication.** The article was **published** within the lookback: at or after the decision time minus the lookback hours, and at or before the decision time. Both ends count.
3. **The tickers.** It is tagged with at least one of the tickers asked about.
4. **Each story once.** Among the articles that pass 1 to 3, keep one per `story_id`: the one received first (on a tie, the smaller `article_id`, compared as text). A copy that fails 1 to 3 never stands in for, or knocks out, one that passes.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one `article_id` per line in the order the model received them (by `received_utc`, then `article_id`), then `</answer>` on a line of its own. If no article counts, put the single line `None` between `<answer>` and `</answer>` instead.
