import pytest


@pytest.fixture
def broken():
    raise RuntimeError("setup breaks")


def test_pass():
    assert True


def test_fail():
    assert len("ab") == 3


def test_error(broken):
    assert broken


@pytest.mark.skip(reason="not now")
def test_skip():
    assert False


@pytest.mark.xfail(reason="known")
def test_xfail():
    assert False


@pytest.mark.xfail(reason="known")
def test_xpass():
    assert True


@pytest.mark.parametrize("value", [1, 2])
def test_param(value):
    assert value == 1


class TestGroup:
    def test_method(self):
        assert True
