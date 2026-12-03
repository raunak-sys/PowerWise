# main.py - run this file:  python main.py
from powerwise.helpers import heading, get_number, get_whole_number, yes_no
from powerwise.storage import load_data, save_data, DATA_FILE
from powerwise.calculator import daily_units, monthly_units, total_daily_units, total_monthly_units, calculate_bill
from powerwise.appliances import manage_menu
from powerwise.analysis import analyse, recommendations
from powerwise.simulator import what_if, replacement
from powerwise.reports import save_report, view_reports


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
