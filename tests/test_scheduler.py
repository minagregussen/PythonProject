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
def test_production_start_constraints():
    day = make_day([1, 1, 5, 5, 3, 3])

    block = find_cheapest_block(
        day, 2,
        earliest_start=2,
        latest_start=4
    )

    assert list(block["NOK_per_kWh"]) == [3, 3]


def test_start_interval():
    day = make_day([9, 1, 1, 9, 3, 3])

    block = find_cheapest_block(
        day, 2,
        earliest_start=0,
        latest_start=4,
        start_interval=2
    )

    assert list(block["NOK_per_kWh"]) == [3, 3]
    assert block["time_start"].iloc[0] == "2024-01-15T04:00:00+01:00"


def test_irregular_intervals():
    day = make_day([1, 2, 3])

    day.loc[2, "time_start"] = "2024-01-15T04:00:00+01:00"

    with pytest.raises(ValueError):
        find_cheapest_block(day, 2)


@pytest.mark.parametrize("hours", [0, -1, 25, 1.5])
def test_invalid_production_hours(hours):
    day = make_day([1, 2, 3])

    with pytest.raises(ValueError):
        find_cheapest_block(day, hours)


def test_no_feasible_shift():
    day = make_day([1, 2, 3])

    with pytest.raises(ValueError):
        find_cheapest_block(
            day, 2,
            earliest_start=2,
            latest_start=2
        )