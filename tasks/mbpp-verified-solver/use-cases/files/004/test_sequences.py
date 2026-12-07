from sequences import sequence


def test_sequence():
    assert sequence(10) == 6
    assert sequence(2) == 1
    assert sequence(3) == 2
    assert sequence(1) == 1
    assert sequence(5) == 3


if __name__ == "__main__":
    test_sequence()
    print("all tests passed")
