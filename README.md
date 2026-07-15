# Bowling Scorer

A small, production-style Python library that validates and scores a
complete ten-frame bowling game.

## Input format

This project uses **Option B: a flat list of rolls in order**.

```python
from bowling import score_game

scores = score_game([
    "8", "/", "5", "4", "9", "0", "X", "X", "5", "/",
    "5", "3", "6", "3", "9", "/", "9", "/", "X",
])

print(scores)
# [15, 24, 33, 58, 78, 93, 101, 110, 129, 149]
```

Valid roll tokens are:

- `"X"` or `"x"` for a strike
- `"/"` for a spare
- `"0"` through `"9"` for ordinary pinfall

The function returns the cumulative score after each frame, so the
result always contains exactly ten integers.

## Assumptions

- Only complete games are supported. Incomplete games raise
  `ValueError`; partial-frame scoring is intentionally out of scope.
- Roll values are string tokens. Integers are rejected to keep the
  public input contract unambiguous.
- A spare must be represented with `"/"`. A numeric pair such as
  `"5", "5"` is rejected instead of being silently interpreted as a
  spare.
- Surrounding whitespace is ignored, and lowercase `"x"` is normalized
  to `"X"`.
- After a strike in the tenth frame, notation such as `"X", "7", "/"`
  is valid. If the second bonus roll is not a strike, the third bonus
  roll must respect the pins remaining on that rack.

## Validation

Invalid games raise `ValueError` with a frame-specific explanation.
Validation includes:

- spare as the first roll of a frame
- invalid symbols
- frame totals greater than ten without a spare
- numeric pairs totaling ten instead of using `"/"`
- invalid strike/spare placement
- unearned tenth-frame bonus rolls
- missing rolls in an incomplete game
- extra rolls after game completion

Passing a non-sequence or a single string in place of the roll
collection raises `TypeError`.

## Requirements

- Python 3.11 or newer
- `pytest` for running the test suite

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Run the tests

```bash
pytest
```

## Design notes

The implementation separates the work into three steps:

1. Normalize the input tokens.
2. Parse and validate all ten frames, including tenth-frame bonus rules.
3. Calculate frame bonuses and cumulative scores from validated numeric
   pinfall values.

Keeping validation separate from scoring makes the scoring loop small
and predictable while preserving clear error messages for malformed
games.

## Project structure

```text
bowling-scorer/
├── bowling/
│   ├── __init__.py
│   └── scorer.py
├── tests/
│   └── test_scorer.py
├── .gitignore
├── LICENSE
├── pyproject.toml
└── README.md
```

## License

Released under the [MIT License](LICENSE).
