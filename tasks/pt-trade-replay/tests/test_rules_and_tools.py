import pytest

from contract import Case, ReplayInput, Status
from plugin import IMPLEMENTATIONS, rules
from plugin.data import CASES, trade
from plugin.tools import get_trades, pin_replay


def test_main_matches_the_hand_computed_replay() -> None:
    # Start 20000. t1 buy AAA 100@50+1 -> 14999 | t2 buy BBB 50@100+1 -> 9998 | t3 buy AAA 100@60+1 -> 3997
    # t4 sell AAA 150@70-1 -> +10499 = 14496, FIFO profit 100*(70-50) + 50*(70-60) = 2500
    # t5 sells 60 BBB but 50 are held: rejected | t6 buys for 200005: rejected
    # t7 buy DDD 10@300+2 -> 11494 | t8 sell BBB 50@95-1 -> +4749 = 16243, profit 50*(95-100) = -250
    # t9 buy AAA 20@65+1 -> 14942. AAA = 50 + 20 = 70, DDD = 10, BBB closed.
    got = rules.replay(CASES["main"])
    assert got["status"] == "ok" and got["positions"] == {"AAA": 70, "DDD": 10}
    assert got["rejected_trade_ids"] == ["t5", "t6"]
    assert got["cash"] == pytest.approx(14942.0) and got["realized_pnl"] == pytest.approx(2250.0)
    assert got["total_fees"] == pytest.approx(8.0)
    assert got["turnover"] == pytest.approx(35550.0 / 20000.0)  # 1.7775
    assert got["hhi"] == pytest.approx((5040**2 + 3100**2) / (5040 + 3100) ** 2)  # values at final prices 72 and 310
    assert got["cash_exposure"] == pytest.approx(14942.0 / (14942.0 + 8140.0))


def test_all_rejected_has_no_positions_and_a_null_hhi() -> None:
    got = rules.replay(CASES["all-rejected"])
    assert got["positions"] == {} and got["hhi"] is None
    assert got["cash"] == 1000.0 and got["cash_exposure"] == 1.0 and got["rejected_trade_ids"] == ["t1", "t2"]


def test_same_day_trades_are_processed_by_id() -> None:
    # t1 buy 10@10 -> 900, t2 sell 10@11 -> 1010 (profit 10), t3 buy 5@20 -> 910
    got = rules.replay(CASES["same-day"])
    assert got["rejected_trade_ids"] == [] and got["positions"] == {"AAA": 5}
    assert got["realized_pnl"] == pytest.approx(10.0) and got["cash"] == pytest.approx(910.0)
    assert got["hhi"] == 1.0 and got["turnover"] == pytest.approx(0.31)


def test_malformed_rows_are_rejected_not_fatal() -> None:
    got = rules.replay(CASES["bad-rows"])
    assert got["status"] == "ok" and got["rejected_trade_ids"] == ["t10", "t11", "t5", "t6"]
    assert got["cash"] == pytest.approx(14942.0)


def test_duplicate_ids_make_the_log_invalid() -> None:
    got = rules.replay(CASES["duplicate-ids"])
    assert got["status"] == "invalid-input" and got["cash"] is None and got["positions"] == {}


def test_a_buy_that_spends_exactly_all_the_cash_is_executed() -> None:
    case = {"initial_cash": 1000.0, "final_prices": {"AAA": 10.0}, "trades": [trade(1, "2025-01-02", "AAA", "buy", 99, 10.0, 10.0)]}
    got = rules.replay(case)
    assert got["rejected_trade_ids"] == [] and abs(got["cash"]) < 1e-9 and got["hhi"] == 1.0


def test_lifo_would_give_a_different_profit() -> None:
    case = {"initial_cash": 10000.0, "final_prices": {"AAA": 1.0}, "trades": [
        trade(1, "2025-01-02", "AAA", "buy", 10, 10.0, 0.0), trade(2, "2025-01-03", "AAA", "buy", 10, 20.0, 0.0),
        trade(3, "2025-01-04", "AAA", "sell", 10, 30.0, 0.0)]}
    assert rules.replay(case)["realized_pnl"] == pytest.approx(200.0)  # FIFO sells the 10@10 lot; LIFO would give 100


@pytest.mark.parametrize("initial", [0.0, -5.0])
def test_non_positive_initial_cash_is_invalid(initial: float) -> None:
    case = {"initial_cash": initial, "final_prices": {"AAA": 1.0}, "trades": []}
    assert rules.is_valid(case) is False


def test_a_traded_ticker_without_a_final_price_is_invalid() -> None:
    case = {"initial_cash": 100.0, "final_prices": {}, "trades": [trade(1, "2025-01-02", "AAA", "buy", 1, 1.0, 0.0)]}
    assert rules.is_valid(case) is False


def test_tools() -> None:
    assert len(IMPLEMENTATIONS) == 2
    out = get_trades(ReplayInput(case=Case.MAIN), None)
    assert [t.id for t in out.trades][:3] == ["t9", "t3", "t1"]  # file order, not date order
    assert out.initial_cash == 20000.0 and out.final_prices["DDD"] == 310.0
    pin = pin_replay(ReplayInput(case=Case.MAIN), None).expected
    assert pin.status == Status.OK and pin.positions == {"AAA": 70, "DDD": 10}
    assert pin_replay(ReplayInput(case=Case.DUPLICATE_IDS), None).expected.status == Status.INVALID_INPUT
