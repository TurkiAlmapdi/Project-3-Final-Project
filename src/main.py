"""Run the expense tracker in the console or desktop window."""

import sys

from expenses import format_cents, make_expense, select_expenses
from storage import DatabaseError, database_service, export_csv, load_expenses, save_expenses


def add_expense(records):
    try:
        records.append(make_expense(
            input("Date YYYY-MM-DD: "),
            input("Category: "),
            input("Description: "),
            input("Amount: "),
        ))
        print("Expense added.")
    except ValueError as error:
        print("Entry canceled.", error)


def print_expenses(records):
    for day, category, note, cents in records:
        print(f"{day} | {category} | {note} | {format_cents(cents)}")
    print("Total:", format_cents(sum(row[3] for row in records)))


def filter_expenses(records):
    print("Leave a filter blank to include all values.")
    start = input("Start date YYYY-MM-DD: ").strip()
    end = input("End date YYYY-MM-DD: ").strip()
    category = input("Category: ").strip().lower()
    print_expenses(select_expenses(records, start, end, category))


def save_menu(records):
    print("Save to: 1 JSON file, 2 MySQL database")
    choice = input("Choose a number or press Enter to cancel: ").strip()
    if choice == "1":
        save_expenses(records)
    elif choice == "2":
        answer = input("Replace all saved database expenses? y/n: ").strip().lower()
        if answer == "y":
            database_service().save(records)
            print("Expenses saved to MySQL.")
    elif choice:
        print("Choose 1 or 2.")


def main():
    records = []
    while True:
        print("\n1 Add | 2 Print | 3 Filter | 4 Save | 5 Load | 6 CSV | 7 Quit")
        choice = input("Choose: ").strip()
        if choice == "7":
            break

        try:
            if choice == "1":
                add_expense(records)
            elif choice == "2":
                print_expenses(records)
            elif choice == "3":
                filter_expenses(records)
            elif choice == "4":
                save_menu(records)
            elif choice == "5":
                records = load_expenses(records)
            elif choice == "6":
                export_csv(records)
            else:
                print("Choose a number from 1 to 7.")
        except (OSError, ValueError, DatabaseError) as error:
            print("Error:", error)


if __name__ == "__main__":
    if "--console" in sys.argv:
        main()
    else:
        from interface import run

        run()
