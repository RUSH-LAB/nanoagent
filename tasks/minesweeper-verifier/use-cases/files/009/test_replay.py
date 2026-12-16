from sweeper.replay import replay


def test_bot_game_from_issue_42():
    mines = [(0, 4), (1, 3), (3, 0), (4, 2)]
    first_click = (4, 4)
    order = [21, 16, 0, 6, 3, 10, 20, 9, 2, 11, 5, 7, 12, 22, 4, 1, 17, 15, 8]

    reveals, result, safe_open = replay(mines, first_click, order)

    # TODO fill these in once someone has worked the game out by hand
    assert reveals == ...
    assert result == ...
    assert safe_open == ...
