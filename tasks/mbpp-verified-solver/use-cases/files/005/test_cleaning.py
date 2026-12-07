from cleaning import remove_dirty_chars


def test_remove_dirty_chars():
    assert remove_dirty_chars("probasscurve", "pros") == 'bacuve'
    assert remove_dirty_chars("digitalindia", "talent") == 'digiidi'
    assert remove_dirty_chars("exoticmiles", "toxic") == 'emles'


if __name__ == "__main__":
    test_remove_dirty_chars()
    print("all tests passed")
