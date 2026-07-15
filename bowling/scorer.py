"""Bowling game scoring and validation.

The public ``score_game`` function accepts a complete game as a flat
sequence of string roll tokens and returns the cumulative score after
each of the ten frames.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


STRIKE = "X"
SPARE = "/"
VALID_DIGITS = frozenset("0123456789")


@dataclass(frozen=True, slots=True)
class _Frame:
    """A validated frame represented by numeric pinfall values."""

    rolls: tuple[int, ...]
    is_strike: bool = False
    is_spare: bool = False


def score_game(rolls: Sequence[str]) -> list[int]:
    """Score a complete ten-frame bowling game.

    Args:
        rolls: A flat sequence of roll tokens. Valid tokens are
            ``"X"``/``"x"`` for a strike, ``"/"`` for a spare, and
            single-character strings ``"0"`` through ``"9"``.

    Returns:
        Ten cumulative scores, one for each frame.

    Raises:
        ValueError: If the game is incomplete or violates bowling rules.
        TypeError: If ``rolls`` is not a non-string sequence.
    """
    tokens = _normalize_rolls(rolls)
    frames = _parse_complete_game(tokens)
    return _cumulative_scores(frames)


def _normalize_rolls(rolls: Sequence[str]) -> list[str]:
    if isinstance(rolls, (str, bytes)) or not isinstance(rolls, Sequence):
        raise TypeError("rolls must be a sequence of string roll tokens")

    normalized: list[str] = []
    for index, token in enumerate(rolls, start=1):
        if not isinstance(token, str):
            raise ValueError(
                f"roll {index} must be a string token, got {type(token).__name__}"
            )

        value = token.strip()
        if value in {"x", "X"}:
            normalized.append(STRIKE)
        elif value == SPARE or value in VALID_DIGITS:
            normalized.append(value)
        else:
            raise ValueError(
                f"invalid roll token {token!r} at position {index}; "
                "expected X/x, /, or 0-9"
            )

    return normalized


def _parse_complete_game(tokens: list[str]) -> list[_Frame]:
    frames: list[_Frame] = []
    cursor = 0

    for frame_number in range(1, 10):
        frame, cursor = _parse_regular_frame(tokens, cursor, frame_number)
        frames.append(frame)

    tenth_frame, cursor = _parse_tenth_frame(tokens, cursor)
    frames.append(tenth_frame)

    if cursor != len(tokens):
        extra = tokens[cursor:]
        raise ValueError(
            f"extra rolls after the game was complete: {extra!r}"
        )

    return frames


def _parse_regular_frame(
    tokens: list[str], cursor: int, frame_number: int
) -> tuple[_Frame, int]:
    first = _token_at(tokens, cursor, frame_number, "first")

    if first == SPARE:
        raise ValueError(
            f"frame {frame_number}: spare cannot be the first roll"
        )

    if first == STRIKE:
        return _Frame((10,), is_strike=True), cursor + 1

    first_pins = int(first)
    second = _token_at(tokens, cursor + 1, frame_number, "second")

    if second == STRIKE:
        raise ValueError(
            f"frame {frame_number}: strike cannot be the second roll"
        )

    if second == SPARE:
        return (
            _Frame((first_pins, 10 - first_pins), is_spare=True),
            cursor + 2,
        )

    second_pins = int(second)
    total = first_pins + second_pins
    _validate_open_frame_total(total, frame_number)

    return _Frame((first_pins, second_pins)), cursor + 2


def _parse_tenth_frame(
    tokens: list[str], cursor: int
) -> tuple[_Frame, int]:
    frame_number = 10
    first = _token_at(tokens, cursor, frame_number, "first")

    if first == SPARE:
        raise ValueError("frame 10: spare cannot be the first roll")

    if first == STRIKE:
        second = _token_at(tokens, cursor + 1, frame_number, "second")
        third = _token_at(tokens, cursor + 2, frame_number, "third")

        if second == SPARE:
            raise ValueError(
                "frame 10: spare cannot immediately follow a first-roll strike"
            )

        if second == STRIKE:
            second_pins = 10
            if third == SPARE:
                raise ValueError(
                    "frame 10: spare cannot follow a strike bonus roll"
                )
            third_pins = 10 if third == STRIKE else int(third)
        else:
            second_pins = int(second)
            if third == STRIKE:
                raise ValueError(
                    "frame 10: a strike is not possible after a "
                    "non-strike second roll; use '/' for a spare"
                )
            if third == SPARE:
                third_pins = 10 - second_pins
            else:
                third_pins = int(third)
                bonus_pair_total = second_pins + third_pins
                if bonus_pair_total > 10:
                    raise ValueError(
                        "frame 10: second and third rolls exceed 10 pins "
                        "without a spare"
                    )
                if bonus_pair_total == 10:
                    raise ValueError(
                        "frame 10: use '/' when the second and third rolls "
                        "complete a spare"
                    )

        return (
            _Frame((10, second_pins, third_pins), is_strike=True),
            cursor + 3,
        )

    first_pins = int(first)
    second = _token_at(tokens, cursor + 1, frame_number, "second")

    if second == STRIKE:
        raise ValueError(
            "frame 10: strike cannot be the second roll after a non-strike"
        )

    if second == SPARE:
        third = _token_at(tokens, cursor + 2, frame_number, "bonus")
        if third == SPARE:
            raise ValueError(
                "frame 10: spare cannot be the first roll of the bonus rack"
            )
        third_pins = 10 if third == STRIKE else int(third)
        return (
            _Frame(
                (first_pins, 10 - first_pins, third_pins),
                is_spare=True,
            ),
            cursor + 3,
        )

    second_pins = int(second)
    total = first_pins + second_pins
    _validate_open_frame_total(total, frame_number)
    return _Frame((first_pins, second_pins)), cursor + 2


def _token_at(
    tokens: list[str],
    index: int,
    frame_number: int,
    roll_name: str,
) -> str:
    try:
        return tokens[index]
    except IndexError as exc:
        raise ValueError(
            f"incomplete game: frame {frame_number} is missing its "
            f"{roll_name} roll"
        ) from exc


def _validate_open_frame_total(total: int, frame_number: int) -> None:
    if total > 10:
        raise ValueError(
            f"frame {frame_number}: pin count exceeds 10 without a spare"
        )
    if total == 10:
        raise ValueError(
            f"frame {frame_number}: use '/' when two rolls total 10"
        )


def _cumulative_scores(frames: list[_Frame]) -> list[int]:
    flattened_rolls = [
        pinfall for frame in frames for pinfall in frame.rolls
    ]

    cumulative_scores: list[int] = []
    running_total = 0
    roll_index = 0

    for frame_number, frame in enumerate(frames, start=1):
        if frame_number == 10:
            frame_score = sum(frame.rolls)
        elif frame.is_strike:
            frame_score = (
                10
                + flattened_rolls[roll_index + 1]
                + flattened_rolls[roll_index + 2]
            )
        elif frame.is_spare:
            frame_score = 10 + flattened_rolls[roll_index + 2]
        else:
            frame_score = sum(frame.rolls)

        running_total += frame_score
        cumulative_scores.append(running_total)
        roll_index += len(frame.rolls)

    return cumulative_scores
