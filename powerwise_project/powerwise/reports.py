# reports.py - saving reports (JSON + CSV) and viewing old ones
import csv
import json
import os
from datetime import datetime

from powerwise.helpers import heading, get_whole_number
from powerwise.storage import BASE_FOLDER
from powerwise.calculator import monthly_units, total_monthly_units, calculate_bill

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
