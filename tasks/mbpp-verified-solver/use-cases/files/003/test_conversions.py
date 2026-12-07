from conversions import decimal_To_Binary


def test_decimal_to_binary():
    assert decimal_To_Binary(10) == 1010
    assert decimal_To_Binary(1) == 1
    assert decimal_To_Binary(20) == 10100


if __name__ == "__main__":
    test_decimal_to_binary()
    print("all tests passed")
