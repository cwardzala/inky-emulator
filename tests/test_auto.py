import sys

import pytest

from inky_emulator import InkyImpression, InkyPHAT, InkyWHAT
from inky_emulator.auto import auto


def test_auto_arg_phat() -> None:
    assert isinstance(auto("phat:red"), InkyPHAT)
    assert auto("phat:red").colour == "red"


def test_auto_arg_what() -> None:
    assert isinstance(auto("what:yellow"), InkyWHAT)
    assert auto("what:yellow").colour == "yellow"


def test_auto_arg_impression() -> None:
    assert isinstance(auto("impression:7.3"), InkyImpression)
    assert auto("impression:7.3").width == 800


def test_auto_arg_defaults() -> None:
    assert auto("phat").colour == "black"
    assert auto("what").colour == "black"
    assert auto("impression").width == 800


def test_auto_env_var(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INKY_DISPLAY", "phat:red")
    assert isinstance(auto(), InkyPHAT)


def test_auto_env_var_overridden_by_arg(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INKY_DISPLAY", "phat:red")
    result = auto("what:black")
    assert isinstance(result, InkyWHAT)


def test_auto_case_insensitive() -> None:
    assert isinstance(auto("PHAT:RED"), InkyPHAT)
    assert auto("PHAT:RED").colour == "red"


def test_auto_invalid_type() -> None:
    with pytest.raises(ValueError, match="Unknown display type"):
        auto("giant:red")


def test_auto_no_display_no_inky(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("INKY_DISPLAY", raising=False)
    monkeypatch.setitem(sys.modules, "inky", None)
    monkeypatch.setitem(sys.modules, "inky.auto", None)
    with pytest.raises((RuntimeError, ImportError)):
        auto()
