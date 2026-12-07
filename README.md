# Electricity price zones NO1-NO5: cost comparison and shift scheduler
ITID4002 Programming for Managers, group portfolio

Case: a sawmill (based on public Moelven figures) that wants to know what its electricity costs in each Norwegian price zone, and when to run a 16-hour shift to pay as little as possible.

## Quick start
    pip install -r requirements.txt
    python main.py

The menu:

| Choice | What it does | User story |
|---|---|---|
| 1 | Compare the yearly spot-price cost in NO1-NO5 for a consumption you type in (GWh) | #4 Cost model |
| 2 | Find the cheapest block of hours in a row for a zone, date and job length, and the saving in % | #5 Scheduler |
| 3 | Check the data: zones, intervals, gaps, overlaps, duplicates | #6 Data validation |
| 0 | Quit | |

## Try this (examples for the examiner)
- **Choice 1**, type `2,5` → yearly cost per zone, cheapest zone, extra cost of the others.
- **Choice 2**, type `NO1`, `2024-01-15`, `16` → 00:00-15:00, average 0.906 NOK/kWh, saving 7.8 % vs. the day average.
- **Choice 2**, type a wrong zone (`NO9`) or date (`2024-13-01`) → a clear message and a new question.
- **Choice 3** → "Region validation passed", "Interval validation passed".

## Tests
    python -m pytest

13 automated tests (cost model and scheduler), all passing.

## Files
| File | Purpose |
|---|---|
| `main.py` | Start here: menu |
| `cost_model.py` | Cost comparison between zones |
| `scheduler.py` | Cheapest continuous block of hours |
| `data/electricity_data_reader.py` | Downloads prices from the API (can be stopped and restarted) |
| `data/data_validation.py` | Checks the data |
| `data/electricity_prices.csv` | Full data 2022-2025 (175,320 rows) |
| `data/electricity_prices_test.csv` | Small sample, used if the full file is missing |
| `data/production_parameters.csv` | Sawmill parameters (Moelven public figures + synthetic values) |
| `tests/` | pytest tests |

## Assumptions and limitations
- Only the spot price is counted. Grid tariff, fees and VAT are not included.
- The cost model assumes consumption is spread evenly over the year.
- The scheduler looks at one day at a time (1-24 hours).
- On the last Sunday in October the API gives one 2-hour row (clocks go back). A block that includes it is one hour longer than asked.
- Prices are historical, not forecasts.

## Data source
hvakosterstrommen.no API: https://www.hvakosterstrommen.no/strompris-api (Nord Pool day-ahead prices)
