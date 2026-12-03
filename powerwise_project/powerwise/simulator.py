# simulator.py - What-If simulator and Appliance Replacement simulator
import copy

from powerwise.helpers import heading, get_number, get_whole_number, yes_no
from powerwise.storage import save_data
from powerwise.calculator import compare_households
from powerwise.appliances import show_appliances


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
