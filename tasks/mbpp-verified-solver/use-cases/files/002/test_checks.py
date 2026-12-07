from checks import is_Monotonic


def test_is_monotonic():
    assert is_Monotonic([6, 5, 4, 4]) is True
    assert is_Monotonic([1, 2, 2, 3]) is True
    assert is_Monotonic([1, 3, 2]) is False
    assert is_Monotonic([5, 4, 3, 4]) is False


if __name__ == "__main__":
    test_is_monotonic()
    print("all tests passed")
