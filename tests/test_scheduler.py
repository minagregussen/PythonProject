import pandas as pd
import pytest

from scheduler import find_cheapest_block


def make_day(prices):
    """A fake day: one row per hour, starting at 00:00."""
    return pd.DataFrame({
        "time_start": [f"2024-01-15T{hour:02d}:00:00+01:00" for hour in range(len(prices))],
        "NOK_per_kWh": prices,
    })


def test_finds_cheapest_block():
    day = make_day([5, 5, 1, 1, 5, 5])
    block = find_cheapest_block(day, 2)
    assert list(block["NOK_per_kWh"]) == [1, 1]
    assert block["time_start"].iloc[0] == "2024-01-15T02:00:00+01:00"


def test_block_is_consecutive():
    # The two cheapest single hours (1 and 1) are far apart,
    # so the best block of 2 in a row is 2 + 2 in the middle.
    day = make_day([1, 9, 2, 2, 9, 1])
    block = find_cheapest_block(day, 2)
    assert list(block["NOK_per_kWh"]) == [2, 2]


def test_too_many_hours_gives_error():
    day = make_day([1, 2, 3])
    with pytest.raises(ValueError):
        find_cheapest_block(day, 4)
