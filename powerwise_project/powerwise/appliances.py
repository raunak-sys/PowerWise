# appliances.py - add, view, edit and remove appliances
from powerwise.helpers import heading, get_text, get_number, get_whole_number, yes_no
from powerwise.storage import save_data, load_sample_file
from powerwise.catalogue import CATALOGUE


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
