"""Expense rules shared by the console and desktop."""

from datetime import date



class ExpenseService:
    def __init__(self, repository):
        self.repository = repository

    def load(self):
        return check_records(self.repository.load())

    def save(self, records):
        self.repository.save(check_records(records))


def make_expense(day, category, description, amount):
    row = [day.strip(), category.strip(), description.strip(), read_cents(amount)]
    check_expense(row)
    return row


def check_expense(row):
    if not isinstance(row, list) or len(row) != 4:
        raise ValueError("Each expense must have four values.")

    day, category, description, cents = row
    if not isinstance(day, str):
        raise ValueError("The date must be text.")
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("Dates must use YYYY-MM-DD.")
    for text in (category, description):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Category and description must contain text.")
    if type(cents) is not int or cents <= 0:
        raise ValueError("The amount must be a positive integer in cents.")


def check_records(records):
    if not isinstance(records, list):
        raise ValueError("The file must contain a list of expenses.")
    for row in records:
        check_expense(row)
    return records


def select_expenses(records, start="", end="", category=""):
    start, end = start.strip(), end.strip()
    category = category.strip().lower()
    for boundary in [start, end]:
        if boundary and date.fromisoformat(boundary).isoformat() != boundary:
            raise ValueError("Filter dates must use YYYY-MM-DD.")
    if start and end and start > end:
        raise ValueError("Start date must be on or before end date.")
    selected = []
    for row in records:
        if start and row[0] < start:
            continue
        if end and row[0] > end:
            continue
        if category and row[1].strip().lower() != category:
            continue
        selected.append(row)
    return selected


def read_cents(text):
    parts = text.strip().split(".")
    if len(parts) > 2:
        raise ValueError("Use an amount such as 12.50.")
    for part in parts:
        if not part.isascii() or not part.isdigit():
            raise ValueError("Enter digits, with an optional decimal point.")
    fraction = "00"
    if len(parts) == 2:
        if len(parts[1]) > 2:
            raise ValueError("Use at most two decimal places.")
        fraction = parts[1].ljust(2, "0")
    cents = int(parts[0]) * 100 + int(fraction)
    if cents == 0:
        raise ValueError("Enter an amount greater than zero.")
    return cents


def format_cents(cents):
    return f"{cents // 100}.{cents % 100:02d}"
