# ======================================================================
# PowerWise - Smart Household Electricity Management System
# SINGLE-FILE VERSION: the same code as main.py + the powerwise/ modules,
# combined into one file. Keep it in the project folder, next to the
# "data" folder (it needs data/sample_household.json for the sample).
#
# Run:  python powerwise_single.py
# Charts need:  pip install matplotlib   (the program works without it)
# ======================================================================
import json
import os
import csv
import copy
from datetime import datetime


# ------------------------------------------------------------------
# SECTION: helpers
# ------------------------------------------------------------------
# helpers.py - small functions used everywhere to ask the user for input safely


def heading(title):
    print()
    print("=" * 55)
    print(" " + title)
    print("=" * 55)


def get_text(prompt):
    """Keep asking until the user types something."""
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("  This cannot be empty.")


def get_number(prompt, low, high):
    """Keep asking until the user types a number between low and high."""
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("  Please enter a number.")
            continue
        if value < low or value > high:
            print("  Value must be between", low, "and", high)
        else:
            return value


def get_whole_number(prompt, low, high):
    """Same as get_number but only accepts whole numbers."""
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if value < low or value > high:
            print("  Value must be between", low, "and", high)
        else:
            return value


def yes_no(prompt):
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer == "y":
            return True
        if answer == "n":
            return False
        print("  Please type y or n.")


# ------------------------------------------------------------------
# SECTION: storage
# ------------------------------------------------------------------
# storage.py - saving and loading the household data with JSON

# Project folder = the folder that contains this file.
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(BASE_FOLDER, "data")
DATA_FILE = os.path.join(DATA_FOLDER, "appliances.json")
SAMPLE_FILE = os.path.join(DATA_FOLDER, "sample_household.json")

# Starting value only. The user should enter the average rate from their own bill.
DEFAULT_RATE = 6.0


def load_data():
    """Returns a dictionary: {"rate": ..., "appliances": [...]}"""
    data = {"rate": DEFAULT_RATE, "appliances": []}
    try:
        file = open(DATA_FILE, "r")
        loaded = json.load(file)
        file.close()
    except FileNotFoundError:
        return data
    except (json.JSONDecodeError, OSError):
        print("  The saved file was damaged. Starting with an empty list.")
        return data

    if "appliances" in loaded:
        data["appliances"] = loaded["appliances"]
        data["rate"] = loaded.get("rate", DEFAULT_RATE)
    return data


def save_data(data):
    if not os.path.exists(DATA_FOLDER):
        os.mkdir(DATA_FOLDER)
    try:
        file = open(DATA_FILE, "w")
        json.dump(data, file, indent=2)
        file.close()
        print("  Saved.")
    except OSError:
        print("  Error: could not save the file.")


def load_sample_file():
    """Reads the sample household from data/sample_household.json"""
    try:
        file = open(SAMPLE_FILE, "r")
        sample = json.load(file)
        file.close()
        return sample
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        print("  Could not read", SAMPLE_FILE)
        print("  (Keep the data folder next to the program.)")
        return []


# ------------------------------------------------------------------
# SECTION: catalogue
# ------------------------------------------------------------------
# catalogue.py - predefined appliances
# Each item is [name, watts, hours per day, energy label kWh per year (0 = none)]
# These are only STARTING ESTIMATES. Users enter their own appliance's values.
CATALOGUE = [
    ["Ceiling Fan", 75, 8, 0],
    ["LED Bulb", 9, 5, 0],
    ["Television", 80, 4, 0],
    ["Refrigerator", 150, 24, 300],
    ["Laptop", 60, 5, 0],
    ["Washing Machine", 500, 1, 0],
    ["Air Conditioner", 1500, 6, 0],
    ["Water Pump", 750, 1, 0],
]


# ------------------------------------------------------------------
# SECTION: calculator
# ------------------------------------------------------------------
# calculator.py - all the calculations (no input or printing here)

DAYS_IN_MONTH = 30


def daily_units(appliance):
    """Units (kWh) used per day by one appliance entry."""
    if appliance["label_kwh"] > 0:
        # Energy label figure: kWh per year for ONE appliance
        return appliance["label_kwh"] * appliance["quantity"] / 365
    # Formula: watts x quantity x hours / 1000
    return appliance["watts"] * appliance["quantity"] * appliance["hours"] / 1000


def monthly_units(appliance):
    return daily_units(appliance) * DAYS_IN_MONTH


def total_daily_units(household):
    total = 0
    for appliance in household:
        total = total + daily_units(appliance)
    return total


def total_monthly_units(household):
    total = 0
    for appliance in household:
        total = total + monthly_units(appliance)
    return total


def calculate_bill(units, rate):
    """Simple estimate: units x rate per unit."""
    return units * rate


def compare_households(original, changed, rate):
    """Compare monthly units and bill of two households."""
    old_units = total_monthly_units(original)
    new_units = total_monthly_units(changed)
    old_bill = calculate_bill(old_units, rate)
    new_bill = calculate_bill(new_units, rate)
    return {
        "old_units": old_units,
        "new_units": new_units,
        "units_saved": old_units - new_units,
        "old_bill": old_bill,
        "new_bill": new_bill,
        "bill_saved": old_bill - new_bill,
    }


def ranked_list(household):
    """List of [units, name, percent], biggest consumer first."""
    total = total_monthly_units(household)
    rows = []
    for appliance in household:
        units = monthly_units(appliance)
        percent = 0
        if total > 0:
            percent = units / total * 100
        rows.append([units, appliance["name"], percent])
    rows.sort(reverse=True)
    return rows


# ------------------------------------------------------------------
# SECTION: appliances
# ------------------------------------------------------------------
# appliances.py - add, view, edit and remove appliances


def show_appliances(household):
    if len(household) == 0:
        print("  No appliances yet.")
        return
    print()
    print("  No. Name                  Watts  Qty  Hours  Label kWh/yr")
    print("  " + "-" * 56)
    number = 1
    for a in household:
        print("  " + str(number).ljust(4) + a["name"].ljust(22) +
              str(a["watts"]).ljust(7) + str(a["quantity"]).ljust(5) +
              str(a["hours"]).ljust(7) + str(a["label_kwh"]))
        number = number + 1


def add_from_catalogue(data):
    household = data["appliances"]
    print()
    number = 1
    for item in CATALOGUE:
        print("  " + str(number).rjust(2) + ". " + item[0].ljust(20) + str(item[1]) + " W (estimate)")
        number = number + 1
    choice = get_whole_number("  Choose appliance: ", 1, len(CATALOGUE))
    item = CATALOGUE[choice - 1]
    print("  The wattage shown is only an estimate - enter your own appliance's value.")
    watts = get_number("  Power rating in watts: ", 1, 10000)
    quantity = get_whole_number("  Quantity: ", 1, 100)
    hours = get_number("  Average hours per day (0-24): ", 0, 24)
    label = 0
    if item[3] > 0:
        label = get_number("  Energy label kWh per year per unit (0 to use watts): ", 0, 5000)
    household.append({"name": item[0], "watts": watts, "quantity": quantity,
                      "hours": hours, "label_kwh": label})
    print("  Added", item[0])
    save_data(data)


def add_custom(data):
    household = data["appliances"]
    name = get_text("  Appliance name: ")
    watts = get_number("  Power rating in watts: ", 1, 10000)
    quantity = get_whole_number("  Quantity: ", 1, 100)
    hours = get_number("  Average hours per day (0-24): ", 0, 24)
    label = get_number("  Energy label kWh per year per unit (0 if none): ", 0, 5000)
    household.append({"name": name, "watts": watts, "quantity": quantity,
                      "hours": hours, "label_kwh": label})
    print("  Added", name)
    save_data(data)


def edit_appliance(data):
    household = data["appliances"]
    show_appliances(household)
    number = get_whole_number("  Number to edit: ", 1, len(household))
    a = household[number - 1]
    print("  Editing", a["name"])
    a["watts"] = get_number("  New watts: ", 1, 10000)
    a["quantity"] = get_whole_number("  New quantity: ", 1, 100)
    a["hours"] = get_number("  New hours per day: ", 0, 24)
    a["label_kwh"] = get_number("  New label kWh/year (0 if none): ", 0, 5000)
    save_data(data)


def remove_appliance(data):
    household = data["appliances"]
    show_appliances(household)
    number = get_whole_number("  Number to remove: ", 1, len(household))
    if yes_no("  Remove " + household[number - 1]["name"] + "?"):
        household.pop(number - 1)
        save_data(data)


def load_sample(data):
    household = data["appliances"]
    sample = load_sample_file()
    if len(sample) == 0:
        return
    if len(household) > 0:
        if not yes_no("  This replaces your appliances. Continue?"):
            return
    household.clear()
    for appliance in sample:
        household.append(appliance)
    print("  Sample household loaded.")
    save_data(data)


def manage_menu(data):
    household = data["appliances"]
    while True:
        heading("MANAGE APPLIANCES")
        print("  1. View appliances")
        print("  2. Add from catalogue")
        print("  3. Add custom appliance")
        print("  4. Edit appliance")
        print("  5. Remove appliance")
        print("  6. Load sample household")
        print("  7. Back")
        choice = get_whole_number("  Choose: ", 1, 7)
        if choice == 1:
            show_appliances(household)
        elif choice == 2:
            add_from_catalogue(data)
        elif choice == 3:
            add_custom(data)
        elif choice == 4 and len(household) > 0:
            edit_appliance(data)
        elif choice == 5 and len(household) > 0:
            remove_appliance(data)
        elif choice == 6:
            load_sample(data)
        elif choice == 7:
            return
        else:
            print("  Add some appliances first.")


# ------------------------------------------------------------------
# SECTION: analysis
# ------------------------------------------------------------------
# analysis.py - ranking, charts and energy-saving recommendations


# Charts need matplotlib. If it is not installed, the program still works.
try:
    import matplotlib.pyplot as plt
    CHARTS_AVAILABLE = True
except ImportError:
    CHARTS_AVAILABLE = False


def analyse(household):
    heading("ENERGY USAGE ANALYSIS")
    rows = ranked_list(household)
    print("  Rank  Appliance               Units    Share")
    print("  " + "-" * 50)
    rank = 1
    for row in rows:
        bar = "#" * int(row[2] / 2)
        print("  " + str(rank).ljust(6) + row[1].ljust(24) + str(round(row[0], 1)).ljust(9) +
              str(round(row[2], 1)) + "%  " + bar)
        rank = rank + 1
    print()
    print("  Biggest consumer:", rows[0][1], "-", round(rows[0][2], 1), "% of the total")

    if not CHARTS_AVAILABLE:
        print("  (Install matplotlib to see charts: pip install matplotlib)")
        return
    print("  Charts: 1. Bar chart  2. Pie chart  3. Skip")
    choice = get_whole_number("  Choose: ", 1, 3)
    names = []
    values = []
    for row in rows:
        names.append(row[1])
        values.append(row[0])
    if choice == 1:
        plt.figure(figsize=(9, 5))
        plt.bar(names, values, color="teal")
        plt.title("Monthly Consumption by Appliance")
        plt.ylabel("Units (kWh)")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.show()
    elif choice == 2:
        plt.figure(figsize=(7, 7))
        plt.pie(values, labels=names, autopct="%1.1f%%")
        plt.title("Share of Household Consumption")
        plt.show()


def recommendations(household, rate):
    heading("SMART RECOMMENDATIONS")
    total = total_monthly_units(household)
    found = False
    index = 0
    for a in household:
        units = monthly_units(a)
        share = 0
        if total > 0:
            share = units / total * 100

        # Rules: flag big consumers and long running hours
        reasons = []
        if share >= 25:
            reasons.append("it uses " + str(round(share, 1)) + "% of your electricity")
        if a["label_kwh"] == 0 and a["hours"] >= 10:
            reasons.append("it runs " + str(a["hours"]) + " hours per day")

        if len(reasons) > 0:
            found = True
            print()
            print("  " + a["name"] + ": " + " and ".join(reasons) + ".")
            if a["label_kwh"] == 0 and a["hours"] >= 1:
                # Try the same household with 1 hour less usage
                changed = copy.deepcopy(household)
                changed[index]["hours"] = a["hours"] - 1
                result = compare_households(household, changed, rate)
                print("    Using it 1 hour less per day saves " +
                      str(round(result["units_saved"], 2)) + " units (about Rs " +
                      str(round(result["bill_saved"], 2)) + ") every month.")
            else:
                print("    Check its energy rating when you next replace it.")
        index = index + 1

    if not found:
        print("  No appliance stands out. Your usage looks balanced.")
    else:
        print()
        print("  Note: these savings overlap, so do not add them together.")


# ------------------------------------------------------------------
# SECTION: simulator
# ------------------------------------------------------------------
# simulator.py - What-If simulator and Appliance Replacement simulator



def what_if(data):
    household = data["appliances"]
    rate = data["rate"]
    heading("WHAT-IF SIMULATOR")
    print("  You are changing a COPY. Your real data stays safe.")
    scenario = copy.deepcopy(household)

    while True:
        show_appliances(scenario)
        print()
        print("  1. Change hours per day   2. Change quantity")
        print("  3. Remove an appliance    4. Compare with original")
        print("  5. Cancel")
        choice = get_whole_number("  Choose: ", 1, 5)
        if choice == 1:
            n = get_whole_number("  Appliance number: ", 1, len(scenario))
            scenario[n - 1]["hours"] = get_number("  New hours per day: ", 0, 24)
        elif choice == 2:
            n = get_whole_number("  Appliance number: ", 1, len(scenario))
            scenario[n - 1]["quantity"] = get_whole_number("  New quantity: ", 1, 100)
        elif choice == 3:
            if len(scenario) > 1:
                n = get_whole_number("  Appliance number: ", 1, len(scenario))
                scenario.pop(n - 1)
            else:
                print("  Cannot remove the last appliance.")
        elif choice == 4:
            result = compare_households(household, scenario, rate)
            print()
            print("                 Original    Scenario")
            print("  Units / month  " + str(round(result["old_units"], 2)).ljust(12) +
                  str(round(result["new_units"], 2)))
            print("  Bill (Rs)      " + str(round(result["old_bill"], 2)).ljust(12) +
                  str(round(result["new_bill"], 2)))
            print("  Estimated saving: " + str(round(result["units_saved"], 2)) +
                  " units, Rs " + str(round(result["bill_saved"], 2)) + " per month")
            if yes_no("  Apply this scenario to your real data?"):
                household.clear()
                for a in scenario:
                    household.append(a)
                save_data(data)
                return
            if not yes_no("  Keep experimenting?"):
                print("  Original data unchanged.")
                return
        else:
            print("  Scenario discarded. Original data unchanged.")
            return


def replacement(data):
    household = data["appliances"]
    rate = data["rate"]
    heading("APPLIANCE REPLACEMENT SIMULATOR")
    show_appliances(household)
    n = get_whole_number("  Appliance to replace (number): ", 1, len(household))
    old = household[n - 1]
    new_house = copy.deepcopy(household)
    new = new_house[n - 1]

    if old["label_kwh"] > 0:
        print("  Your appliance uses an energy label figure, so enter the new one.")
        new["label_kwh"] = get_number("  New appliance kWh per year (per unit): ", 1, 5000)
    else:
        new["watts"] = get_number("  New appliance power rating in watts: ", 1, 10000)
    price = get_number("  Price of new appliance in Rs (0 if unknown): ", 0, 10000000)

    result = compare_households(household, new_house, rate)
    yearly = result["bill_saved"] * 12
    print()
    print("  Monthly units saved :", round(result["units_saved"], 2))
    print("  Yearly units saved  :", round(result["units_saved"] * 12, 2))
    print("  Monthly bill saved  : Rs", round(result["bill_saved"], 2))
    print("  Yearly bill saved   : Rs", round(yearly, 2))
    if result["units_saved"] <= 0:
        print("  This replacement would NOT reduce your consumption.")
    elif price > 0:
        print("  Payback time        :", round(price / yearly, 1), "years")
    print("  This is an estimate based on your rate of Rs", rate, "per unit.")


# ------------------------------------------------------------------
# SECTION: reports
# ------------------------------------------------------------------
# reports.py - saving reports (JSON + CSV) and viewing old ones


REPORT_FOLDER = os.path.join(BASE_FOLDER, "reports")   # project_folder/reports


def save_report(household, rate):
    if not os.path.exists(REPORT_FOLDER):
        os.mkdir(REPORT_FOLDER)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    units = total_monthly_units(household)
    bill = calculate_bill(units, rate)
    report = {"created": datetime.now().strftime("%Y-%m-%d %H:%M"),
              "rate": rate, "monthly_units": units, "bill": bill, "appliances": []}
    for a in household:
        report["appliances"].append({"name": a["name"], "monthly_units": monthly_units(a)})

    try:
        file = open(os.path.join(REPORT_FOLDER, "report_" + stamp + ".json"), "w")
        json.dump(report, file, indent=2)
        file.close()

        file = open(os.path.join(REPORT_FOLDER, "report_" + stamp + ".csv"), "w", newline="")
        writer = csv.writer(file)
        writer.writerow(["Appliance", "Monthly units"])
        for item in report["appliances"]:
            writer.writerow([item["name"], round(item["monthly_units"], 2)])
        writer.writerow(["TOTAL", round(units, 2)])
        writer.writerow(["Rate (Rs per unit)", rate])
        writer.writerow(["Estimated bill (Rs)", round(bill, 2)])
        file.close()
        print("  Report saved in:", REPORT_FOLDER)
    except OSError:
        print("  Error: could not save the report.")


def view_reports():
    heading("PREVIOUS REPORTS")
    if not os.path.exists(REPORT_FOLDER):
        print("  No reports saved yet.")
        return
    files = []
    for name in os.listdir(REPORT_FOLDER):
        if name.endswith(".json"):
            files.append(name)
    files.sort(reverse=True)
    if len(files) == 0:
        print("  No reports saved yet.")
        return

    number = 1
    for name in files:
        print("  " + str(number) + ". " + name)
        number = number + 1
    choice = get_whole_number("  Open report number (0 to go back): ", 0, len(files))
    if choice == 0:
        return
    try:
        file = open(os.path.join(REPORT_FOLDER, files[choice - 1]), "r")
        report = json.load(file)
        file.close()
    except (OSError, json.JSONDecodeError):
        print("  Could not read that report.")
        return
    print("  Created:", report["created"])
    for item in report["appliances"]:
        print("   ", item["name"].ljust(22), round(item["monthly_units"], 2), "units")
    print("  Total:", round(report["monthly_units"], 2), "units at Rs", report["rate"],
          "per unit = Rs", round(report["bill"], 2))


# ------------------------------------------------------------------
# SECTION: main
# ------------------------------------------------------------------
# main.py - run this file:  python main.py


def consumption(household, rate):
    heading("CONSUMPTION AND BILL")
    print("  Appliance               Daily units   Monthly units")
    print("  " + "-" * 50)
    for a in household:
        print("  " + a["name"].ljust(24) + str(round(daily_units(a), 2)).ljust(14) +
              str(round(monthly_units(a), 2)))
    print("  " + "-" * 50)
    units = total_monthly_units(household)
    print("  TOTAL".ljust(26) + str(round(total_daily_units(household), 2)).ljust(14) +
          str(round(units, 2)))

    print()
    print("  Rate used        : Rs", rate, "per unit")
    print("  ESTIMATED BILL   : Rs", round(calculate_bill(units, rate), 2))
    print("  (Estimate for a 30-day month. It is not an official electricity bill.)")
    if yes_no("  Save this as a report?"):
        save_report(household, rate)


def set_rate(data):
    heading("ELECTRICITY RATE")
    print("  Current rate: Rs", data["rate"], "per unit")
    print("  Tip: use the average rate from your own electricity bill")
    print("  (total bill divided by units consumed).")
    data["rate"] = get_number("  New rate in Rs per unit: ", 0.1, 100)
    save_data(data)


def main():
    data = load_data()
    household = data["appliances"]
    save_data(data)          # creates the data file straight away
    print("  Your data file is:", DATA_FILE)

    while True:
        heading("POWERWISE - SMART HOUSEHOLD ELECTRICITY MANAGER")
        print("  1. Manage Appliances")
        print("  2. Calculate Consumption and Bill")
        print("  3. Analyse Energy Usage")
        print("  4. Smart Recommendations")
        print("  5. What-If Simulator")
        print("  6. Appliance Replacement Simulator")
        print("  7. View Previous Reports")
        print("  8. Set Electricity Rate")
        print("  9. Exit")
        choice = get_whole_number("  Choose an option: ", 1, 9)

        if choice == 1:
            manage_menu(data)
        elif choice == 9:
            print("  Goodbye! Save energy, save money.")
            break
        elif choice == 7:
            view_reports()
        elif choice == 8:
            set_rate(data)
        elif len(household) == 0:
            print("  Please add appliances first (option 1).")
        elif choice == 2:
            consumption(household, data["rate"])
        elif choice == 3:
            analyse(household)
        elif choice == 4:
            recommendations(household, data["rate"])
        elif choice == 5:
            what_if(data)
        elif choice == 6:
            replacement(data)
        input("\n  Press Enter to continue...")


# This line means: only start the program when this file is run directly
if __name__ == "__main__":
    main()
