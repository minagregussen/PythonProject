"""Start here: menu for the electricity price tool (NO1-NO5)."""

import runpy
from pathlib import Path

FOLDER = Path(__file__).parent

MENU = """
Electricity prices NO1-NO5
1  Compare yearly cost in NO1-NO5
2  Find the cheapest hours for a shift
3  Check the data
0  Quit
"""

PROGRAMS = {
    "1": FOLDER / "cost_model.py",
    "2": FOLDER / "scheduler.py",
    "3": FOLDER / "data" / "data_validation.py",
}

while True:
    print(MENU)
    choice = input("Choose 0-3: ").strip()
    if choice == "0":
        print("Goodbye!")
        break
    if choice in PROGRAMS:
        runpy.run_path(str(PROGRAMS[choice]), run_name="__main__")
    else:
        print("Please type 0, 1, 2 or 3.")
    



