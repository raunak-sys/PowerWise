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
