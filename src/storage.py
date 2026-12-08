"""Save and load expense lists using JSON files."""
from repositories import JsonExpenseRepository
from services import ExpenseService

def save_expenses(records, filename=None):
    if filename is None:
        filename = input("Save filename, for example expenses.json: ").strip()
        if input("Save and replace this file if it exists? y/n: ") != "y":
            return
    ExpenseService(JsonExpenseRepository(filename)).save(records)
    print("Expenses saved.")

def load_expenses(current, filename=None):
    if filename is None:
        if input("Replace current expenses? Save first. y/n: ") != "y":
            return current
        filename = input("JSON filename to open: ").strip()
    records = ExpenseService(JsonExpenseRepository(filename)).load()
    print("Expenses loaded.")
    return records

