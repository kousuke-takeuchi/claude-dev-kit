"""Tests for the pure functions of manual_shots.py (no browser needed)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import manual_shots as ms  # noqa: E402

VIEWPORT = {"width": 1000, "height": 800}


def test_example_shot_list_loads():
    settings, shots = ms.load_shots(Path(__file__).resolve().parent.parent / "example" / "shots.yaml")
    assert [s.id for s in shots] == ["example-form", "example-saved"]
    assert shots[1].viewport == {"width": 390, "height": 844}
    assert settings.needs_login("none") is False
    assert settings.needs_login("phone") is False


def test_role_that_logs_in_needs_login_settings(tmp_path):
    path = tmp_path / "shots.yaml"
    path.write_text("shots:\n  - {id: a, role: owner, url: /, marks: [{text: x, n: 1}]}\n", encoding="utf-8")
    with pytest.raises(ms.ShotFormatError, match="settings.login is missing"):
        ms.load_shots(path)


@pytest.mark.parametrize(
    "raw, message",
    [
        ({"role": "button"}, "role without a name"),
        ({"name": "x"}, "needs exactly one"),
        ({"text": "x", "label": "y"}, "needs exactly one"),
        ({"text": "x", "nth": "1"}, "non-integer nth"),
        ({"text": "x", "bogus": 1}, "unknown key"),
    ],
)
def test_bad_locators_are_refused(raw, message):
    with pytest.raises(ms.ShotFormatError, match=message):
        ms.validate_locator(raw, "s", "a mark")


def test_marks_are_sorted_and_numbers_used_once():
    marks = ms.validate_marks([{"text": "b", "n": 2}, {"text": "a", "n": 1}], "s")
    assert [m.n for m in marks] == [1, 2]
    with pytest.raises(ms.ShotFormatError):
        ms.validate_marks([{"text": "a", "n": 1}, {"text": "b", "n": 1}], "s")
    with pytest.raises(ms.ShotFormatError):
        ms.validate_marks([{"text": "a", "n": 0}], "s")


def test_steps_check_values_and_goto_paths():
    steps = ms.validate_steps([{"fill": {"label": "x"}, "value": 5}, {"goto": "/next"}], "s")
    assert steps[0].value == "5" and steps[1].value == "/next"
    for bad in ([{"fill": {"label": "x"}}], [{"goto": "next"}], [{"click": {"text": "x"}, "value": 1}]):
        with pytest.raises(ms.ShotFormatError):
            ms.validate_steps(bad, "s")


def test_badge_sits_outside_top_left_when_there_is_room():
    rect = {"left": 100, "top": 100, "width": 50, "height": 20}
    assert ms.badge_position(rect, VIEWPORT) == {"left": 100 - 6 - 26, "top": 100 - 6 - 26}


def test_badge_falls_back_and_stays_inside_the_viewport():
    rect = {"left": 0, "top": 0, "width": 50, "height": 20}
    pos = ms.badge_position(rect, VIEWPORT)
    assert pos == {"left": 0, "top": 26}
    corner = {"left": 990, "top": 790, "width": 50, "height": 50}
    pos = ms.badge_position(corner, VIEWPORT)
    assert 0 <= pos["left"] <= 1000 - 26 and 0 <= pos["top"] <= 800 - 26


def test_badge_place_right_is_centred_on_the_height():
    rect = {"left": 100, "top": 100, "width": 50, "height": 40}
    assert ms.badge_position(rect, VIEWPORT, "right") == {"left": 156, "top": 107}


def test_intersects_viewport():
    assert ms.intersects_viewport({"left": 10, "top": 10, "width": 5, "height": 5}, VIEWPORT)
    assert not ms.intersects_viewport({"left": 1000, "top": 10, "width": 5, "height": 5}, VIEWPORT)
    assert not ms.intersects_viewport({"left": 10, "top": 10, "width": 0, "height": 5}, VIEWPORT)


def test_clock_needs_an_offset():
    assert ms.parse_clock("2026-01-15T10:00:00+09:00").utcoffset().total_seconds() == 9 * 3600
    with pytest.raises(ValueError):
        ms.parse_clock("2026-01-15T10:00:00")


def test_login_failed_never_names_the_account():
    assert "secret" not in str(ms.LoginFailed("owner"))


def test_run_all_keeps_going_after_a_failure(capsys):
    shots = [ms.Shot("a", "none", "/", VIEWPORT), ms.Shot("b", "none", "/", VIEWPORT)]
    taken = []

    def take(shot):
        if shot.id == "a":
            raise ms.MarkNotFound("a", 1)
        taken.append(shot.id)

    assert ms.run_all(shots, take) == 1
    assert taken == ["b"]
    assert "a: mark 1 not found" in capsys.readouterr().err
