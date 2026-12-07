from text_tools import remove_Occ


def test_remove_occ():
    assert remove_Occ("hello","l") == "heo"
    assert remove_Occ("abcda","a") == "bcd"
    assert remove_Occ("PHP","P") == "H"
    assert remove_Occ("banana","a") == "bnan"


if __name__ == "__main__":
    test_remove_occ()
    print("all tests passed")
