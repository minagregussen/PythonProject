# Electricity price zones NO1-NO5: cost, risk and shift scheduling for a sawmill
ITID4002 Programming for Managers, group portfolio

Case: Moelven Mjøsbruket, a sawmill (public Moelven figures plus synthetic values). The program answers three questions for the plant manager and production planner:
1. What does our electricity cost in each Norwegian price zone (NO1-NO5)?
2. How much does that cost vary from year to year (risk)?
3. When should we run a 16-hour shift to pay as little as possible?

## Quick start
Tested with Python 3.9.6 and 3.13

    pip install -r requirements.txt
    python main.py
    
Alternatively open the interactive Streamlit dashboard in your browser (tabs: Location analysis, Risk analysis, Industrial case, Production scheduling):

    streamlit run dashboard.py

The menu:

| Choice | What it does | User story |
|---|---|---|
| 1 | Compare the yearly spot-price cost in NO1-NO5 for a consumption you type in (GWh) | #4 Cost model |
| 2 | Find the cheapest block of hours in a row for a zone, date and job length, the saving vs. the day average, and vs. a normal 06:00 start | #5 Scheduler |
| 3 | Check the data: zones, intervals, gaps, overlaps, duplicates, all 5 zones every day | #6 Data validation |
| 4 | Price risk per zone: volatility, P95, highest price, share of high-price hours, and how much the yearly cost changes 2022-2025 | Risk analysis |
| 5 | The sawmill case: yearly consumption from the production parameters, cost and risk per zone, recommended zone | Industrial case |
| 0 | Quit | |

## Try this (examples)
- **Choice 1**, type `11,25` (the sawmill's yearly use in GWh) → yearly cost per zone, cheapest zone, extra cost of the others.
- **Choice 2**, type `NO1`, `2024-01-15`, `16` → cheapest consecutive production hours and savings compared with the daily average and standard 06:00 start. 
- **Choice 2**, type a wrong zone (`NO9`) or date (`2024-13-01`) → a clear message and a new question.
- **Choice 3** → data validation results, including known timestamp irregularities. 
- **Choice 4**, type `2022-01-01`, `2025-12-31`, `11.25`, `1.5` → risk table per zone. Use a dot as decimal sign here.
- **Choice 5** → the sawmill uses about 11.25 GWh a year (including active production, idle consumption and startup energy). Average yearly cost 2022-2025: NO4 about 2.7 MNOK, NO2 about 12.3 MNOK. NO2 varied from 6.5 MNOK (2024) to 23.9 MNOK (2022). Recommended zone: NO4.

## Tests
    python -m pytest

52 automated tests (cost model, scheduler, risk model, production model, industrial case), all passing.

## Files
| File | Purpose |
|---|---|
| `main.py` | Start here: menu |
| `dashboard.py` | Interactive Streamlit dashboard |
| `cost_model.py` | Cost comparison between zones |
| `scheduler.py` | Cheapest continuous block of hours, compared with the 06:00 standard start |
| `risk_model.py` | Price and cost risk per zone |
| `production_model.py` | Yearly production, energy use (GWh) and average power (kW) from the production parameters |
| `industrial_case.py` | Puts it together for the sawmill: cost, risk and recommended zone |
| `data/electricity_data_reader.py` | Downloads prices from the API (can be stopped and restarted) |
| `data/data_validation.py` | Checks the data |
| `data/electricity_prices.csv` | Full data 2022-2025 (175,320 rows) |
| `data/electricity_prices_test.csv` | Small sample, used if the full file is missing |
| `data/production_parameters.csv` | Sawmill parameters (Moelven public figures + synthetic values) |
| `tests/` | pytest tests |

## Assumptions and limitations
- Only the spot price is counted. Grid tariff, fees and VAT are not included.
- The cost model assumes consumption is spread evenly over the year.
- The scheduler looks at one day at a time (1-24 hours) and assumes the shift can be moved freely within the applicable production constraints. 
- On the last Sunday in October the API gives one 2-hour row (transition to wintertime). The scheduler then says "Scheduling unavailable" instead of giving a wrong block.
- Choice 4 only accepts a dot as decimal sign (`11.25`, not `11,25`).
- Choice 4 and 5 and the dashboard require the full data file (`data/electricity_prices.csv`).
- Prices are historical, not forecasts.
- The dashboard's Production scheduling tab in the Moelven scenario uses a 16-hour shift, with permitted start times between 00:00 and 08:00.
- Relative savings are not calculated when the reference price is zero or negative.
- Sensitivity analyses assess the impact of excluding five dates with known timestamp irregularities.
- Location recommendations are based solely on electricity costs and exclude factors such as grid capacity, labour and transport costs.
- Estimated shift savings exclude changes in idle electricity costs, startup costs and labour costs. 

## Data sources
- hvakosterstrommen.no API: https://www.hvakosterstrommen.no/strompris-api (Nord Pool day-ahead prices)
- Moelven annual report 2024 (pp. 10-11), used as background information for the industrial case and synthetic production assumptions: https://www.moelven.com/globalassets/konsern/finansielle-rapporter/annual-reports/annual_report_2024-en-web.pdf
