# Expense Tracker

Add, view, and filter expenses by date, category, or both. Open a saved JSON
file or a MySQL list and export expenses to CSV. Both the desktop and the
console can save to JSON, MySQL, or both. When saving to both, the app writes
JSON first and warns if the MySQL save cannot be confirmed.

## Run it

Install Python 3.10+ and Pipenv (python -m pip install pipenv). Open Git Bash
in the project folder and run:

    bash build.sh setup
    bash build.sh run
    bash build.sh console
    bash build.sh test

Use run for the desktop window or console for the terminal menu. JSON and CSV
work without MAMP. On Windows, after setup, you can also run the console from
PowerShell with .venv/Scripts/python.exe src/main.py --console.

## Set up MySQL in MAMP

1. Start MySQL in MAMP. Check the port in MAMP's settings.
2. Copy config/database.example.yaml to config/database.yaml. Set the host,
   port, user, and password for your MAMP installation. Keep the copy private.
3. Run bash build.sh db-create. This creates categories and expenses if
   they do not already exist.
4. Add a sample expense. Save it to MySQL (or Both), then reopen it from MySQL.

MySQL saves replace the stored list only after confirmation. Back up existing
expenses before replacing them. The separate bash build.sh db-drop command
permanently removes the database named in the YAML; use it only for a database
you intend to remove. Tests run with sample files and a mock database.

## Project structure

    src/main.py           Starts the console or desktop window
    src/console.py        Console prompts and menu
    src/interface.py      Desktop window
    src/expenses.py       Expense validation, filters, and business rules
    src/storage.py        JSON, CSV, MySQL, and YAML settings
    src/database_admin.py  Database setup and removal
    config/               Example database settings
    sql/                  Table definitions
    scripts/              Bash scripts to create and drop the database
    tests/                Automated tests

The first edition of *Computer Scripting Techniques with Python* guides the
src layout, Pipenv, and build script (Chapters 9-11), the use of classes
(Chapters 17-18), and the MAMP and database setup (Chapters 22-24). The
interface, expense rules, and storage are separate. Each expense points
to one category through category_id.

## Verification

The automated tests passed. Console and desktop save/load were also tested
with a temporary sample database on the MySQL server bundled with MAMP.
No existing MAMP database was changed.
