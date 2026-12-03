# test_calculator.py - simple checks that the calculations are correct
# Run from the project folder with:   python tests/test_calculator.py
import copy
import os
import sys

# Let Python find the powerwise package (it lives one folder above tests/)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from powerwise.calculator import (daily_units, monthly_units, total_monthly_units,
                                  calculate_bill, compare_households, ranked_list)


def make(name, watts, quantity, hours, label_kwh=0):
    return {"name": name, "watts": watts, "quantity": quantity,
            "hours": hours, "label_kwh": label_kwh}


def test_three_fans_30_days():
    # (75 x 3 x 8 x 30) / 1000 = 54 units
    fans = make("Fan", 75, 3, 8)
    assert round(monthly_units(fans), 2) == 54.0


def test_saving_one_hour_less():
    # 10 hours -> 9 hours saves (75 x 3 x 1 x 30) / 1000 = 6.75 units
    before = make("Fan", 75, 3, 10)
    after = make("Fan", 75, 3, 9)
    assert round(monthly_units(before) - monthly_units(after), 2) == 6.75


def test_energy_label_mode():
    # 365 kWh per year = exactly 1 unit per day
    fridge = make("Fridge", 150, 1, 24, label_kwh=365)
    assert round(daily_units(fridge), 4) == 1.0


def test_bill_is_units_times_rate():
    assert calculate_bill(100, 6.5) == 650.0


def test_total_units():
    house = [make("Fan", 75, 3, 8), make("Bulb", 10, 5, 4)]
    # 54 units + (10 x 5 x 4 x 30)/1000 = 6 units
    assert round(total_monthly_units(house), 2) == 60.0


def test_compare_households():
    original = [make("Fan", 75, 3, 10)]
    changed = copy.deepcopy(original)
    changed[0]["hours"] = 9
    result = compare_households(original, changed, 6)
    assert round(result["units_saved"], 2) == 6.75
    assert round(result["bill_saved"], 2) == 40.5


def test_deepcopy_keeps_original_safe():
    original = [make("Fan", 75, 3, 10)]
    changed = copy.deepcopy(original)
    changed[0]["hours"] = 1
    assert original[0]["hours"] == 10


def test_ranking_order():
    house = [make("Small", 10, 1, 1), make("Big", 1000, 1, 5), make("Medium", 100, 1, 5)]
    names = []
    for row in ranked_list(house):
        names.append(row[1])
    assert names == ["Big", "Medium", "Small"]


def test_percentages_add_to_100():
    house = [make("A", 100, 1, 5), make("B", 300, 1, 5)]
    total = 0
    for row in ranked_list(house):
        total = total + row[2]
    assert round(total, 6) == 100.0


# ---- run all the tests ----
tests = [test_three_fans_30_days, test_saving_one_hour_less, test_energy_label_mode,
         test_bill_is_units_times_rate, test_total_units, test_compare_households,
         test_deepcopy_keeps_original_safe, test_ranking_order,
         test_percentages_add_to_100]

passed = 0
for test in tests:
    try:
        test()
        print("PASS:", test.__name__)
        passed = passed + 1
    except AssertionError:
        print("FAIL:", test.__name__)

print()
print(passed, "of", len(tests), "tests passed")
