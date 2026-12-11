
"""Start here: menu for the electricity price tool (NO1-NO5)."""

import runpy
from pathlib import Path

FOLDER = Path(__file__).parent

MENU = """
Electricity prices NO1-NO5

1  Compare yearly cost in NO1-NO5
2  Find the cheapest hours for a shift
3  Check the data
4  Analyze electricity price risk
5  Sawmill case: cost and risk for Moelven Mjøsbruket
0  Quit
"""

PROGRAMS = {
    "1": FOLDER / "cost_model.py",
    "2": FOLDER / "scheduler.py",
    "3": FOLDER / "data" / "data_validation.py",
    "4": FOLDER / "risk_model.py",
    "5": FOLDER / "industrial_case.py",
}

if __name__ == "__main__":
    while True:
        print(MENU)
        choice = input("Choose 0-5: ").strip()

        if choice == "0":
            print("Goodbye!")
            break

        if choice in PROGRAMS:
            try:
                runpy.run_path(
                    str(PROGRAMS[choice]),
                    run_name="__main__"
                )
            except SystemExit as error:
                if error.code not in (0, None):
                    print(f"Program exited with code {error.code}.")
        else:
            print("Please type 0, 1, 2, 3, 4 or 5.")
