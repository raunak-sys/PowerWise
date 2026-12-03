# storage.py - saving and loading the household data with JSON
import json
import os

# Project folder = the folder that contains main.py (one level above this file).
BASE_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
