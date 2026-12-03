# PowerWise - Smart Household Electricity Management System

A Python terminal application that helps a household estimate, analyse and reduce
its electricity consumption. Built as a first-year Algorithmic Thinking and
Programming (ATP) project. PowerWise works from values the user types in - no smart
meter or sensors are needed.

## Features

1. **Manage appliances** - choose from a catalogue or add your own; view, edit, remove.
2. **Consumption and bill** - daily and monthly units per appliance and for the house,
   plus an estimated bill.
3. **Analyse usage** - ranking, percentage share, and bar / pie charts (Matplotlib).
4. **Smart recommendations** - rule-based advice with savings calculated from your
   own values (no machine learning).
5. **What-if simulator** - change hours, quantity or appliances in a temporary copy
   (`copy.deepcopy`) and compare with the original. Your real data only changes if
   you choose to apply it.
6. **Appliance replacement simulator** - compare an existing appliance with a
   replacement; shows yearly savings and payback time.
7. **Reports** - save results as JSON and CSV and view them later.
8. **Set electricity rate** - the bill uses one rate per unit that you enter.

## How the calculations work

    Units (kWh) = Power (W) x Quantity x Hours per day x Days / 1000
    Bill        = Units x Rate per unit

Appliances that switch on and off (refrigerators, air conditioners) can use the
**energy label figure** (kWh per year) instead of watts x hours.

**Limitations - please read:**
- Catalogue wattages are only starting estimates. Enter the real values for your appliances.
- The bill is an estimate using one flat rate and a 30-day month. It is not an official
  electricity bill and does not model slab tariffs, fixed charges or taxes.
- The default rate (Rs 6.00 per unit) is just a starting value. Use the average rate
  from your own bill (total bill / units consumed).

## How to run

Requires Python 3. Charts need Matplotlib (the program still works without it):

    pip install -r requirements.txt

Run from inside the project folder (the one containing `main.py`):

    python main.py                  # modular version (recommended)
    python powerwise_single.py      # same program in a single file
    python tests/test_calculator.py # run the tests

Tip: on the first run choose **1 -> 6** to load the sample household for a quick demo.
The program prints the location of its data file when it starts.

## Project structure

    powerwise_project/
    |-- main.py                  starts the program and shows the main menu
    |-- powerwise_single.py      everything combined into one file
    |-- powerwise/               the modules
    |   |-- __init__.py
    |   |-- helpers.py           safe input functions
    |   |-- storage.py           saving / loading JSON
    |   |-- catalogue.py         predefined appliances
    |   |-- calculator.py        all calculations
    |   |-- appliances.py        add / edit / remove / view appliances
    |   |-- analysis.py          ranking, charts, recommendations
    |   |-- simulator.py         what-if and replacement simulators
    |   `-- reports.py           save and view reports (JSON + CSV)
    |-- data/
    |   |-- appliances.json      your saved appliances and rate (created/updated by the program)
    |   `-- sample_household.json  demo household loaded by option 1 -> 6
    |-- reports/                 saved reports appear here
    |-- tests/
    |   `-- test_calculator.py   checks the calculations
    |-- requirements.txt
    `-- README.md

`main.py` and `powerwise_single.py` contain the same program. If you change the
code, change the modules and remember that the single file will then be out of date.

## Python concepts used

Functions, loops, conditionals, lists and dictionaries, file handling, JSON, CSV,
exception handling, modular programming (`import`), `copy.deepcopy`, data analysis
(ranking and percentages), basic visualisation with Matplotlib, and simple tests.

## Team

- Member 1 - Nived Krishna
- Member 2 - Raunak Arman
- Member 3 - Sekhar S
