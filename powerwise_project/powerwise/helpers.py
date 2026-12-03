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
