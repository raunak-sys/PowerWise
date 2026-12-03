# analysis.py - ranking, charts and energy-saving recommendations
import copy

from powerwise.helpers import heading, get_whole_number
from powerwise.calculator import total_monthly_units, monthly_units, ranked_list, compare_households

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
