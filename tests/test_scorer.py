"""Tests for the bowling scorer."""

import pytest

from bowling import score_game


def test_provided_example_game() -> None:
    rolls = [
        "8", "/", "5", "4", "9", "0", "X", "X", "5", "/",
        "5", "3", "6", "3", "9", "/", "9", "/", "X",
    ]

    assert score_game(rolls) == [
        15, 24, 33, 58, 78, 93, 101, 110, 129, 149
    ]


def test_perfect_game() -> None:
    assert score_game(["X"] * 12) == [
        30, 60, 90, 120, 150, 180, 210, 240, 270, 300
    ]


def test_all_spares_with_five_bonus() -> None:
    rolls = ["5", "/"] * 10 + ["5"]

    assert score_game(rolls) == [
        15, 30, 45, 60, 75, 90, 105, 120, 135, 150
    ]


def test_all_open_frames() -> None:
    rolls = ["3", "4"] * 10

    assert score_game(rolls) == [
        7, 14, 21, 28, 35, 42, 49, 56, 63, 70
    ]


@pytest.mark.parametrize(
    ("tenth_frame", "expected_final_score"),
    [
        (["X", "7", "/"], 20),
        (["X", "X", "5"], 25),
        (["6", "/", "X"], 20),
        (["3", "4"], 7),
    ],
)
def test_tenth_frame_behaviors(
    tenth_frame: list[str], expected_final_score: int
) -> None:
    rolls = ["0", "0"] * 9 + tenth_frame

    scores = score_game(rolls)

    assert scores[:-1] == [0] * 9
    assert scores[-1] == expected_final_score


def test_lowercase_strikes_are_accepted() -> None:
    assert score_game(["x"] * 12)[-1] == 300


@pytest.mark.parametrize(
    ("rolls", "message"),
    [
        (
            ["/", "5"] + ["0", "0"] * 9,
            "spare cannot be the first roll",
        ),
        (
            ["0", "0"] * 9 + ["3", "?"],
            "invalid roll token",
        ),
        (
            ["8", "5"] + ["0", "0"] * 9,
            "pin count exceeds 10",
        ),
        (
            ["5", "5"] + ["0", "0"] * 9,
            "use '/'",
        ),
        (
            ["0", "X"] + ["0", "0"] * 9,
            "strike cannot be the second roll",
        ),
        (
            ["0", "0"] * 9 + ["3", "4", "2"],
            "extra rolls",
        ),
        (
            ["0", "0"] * 9 + ["X", "X", "X", "X"],
            "extra rolls",
        ),
        (
            ["0", "0"] * 9 + ["X", "7", "X"],
            "strike is not possible",
        ),
        (
            ["0", "0"] * 9 + ["X", "7", "5"],
            "exceed 10 pins",
        ),
        (
            ["0", "0"] * 9 + ["3", "/", "/"],
            "spare cannot be the first roll",
        ),
    ],
)
def test_invalid_games_raise_value_error(
    rolls: list[str], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        score_game(rolls)


def test_incomplete_game_is_rejected() -> None:
    with pytest.raises(ValueError, match="incomplete game"):
        score_game(["X"] * 10)


def test_non_string_roll_is_rejected() -> None:
    rolls = ["0", "0"] * 9 + ["3", 4]  # type: ignore[list-item]

    with pytest.raises(ValueError, match="must be a string token"):
        score_game(rolls)
