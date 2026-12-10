"""Save and load expenses using JSON, CSV, or MySQL."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import csv
import json
from pathlib import Path
import re

from expenses import ExpenseService, check_records, format_cents

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "config" / "database.yaml"



class ExpenseRepository(ABC):
    @abstractmethod
    def load(self):
        """Return expense rows."""

    @abstractmethod
    def save(self, records):
        """Persist the complete expense list."""


class JsonExpenseRepository(ExpenseRepository):
    def __init__(self, filename):
        self.path = Path(filename)

    def load(self):
        with self.path.open(encoding="utf-8") as stream:
            return json.load(stream)

    def save(self, records):
        with self.path.open("w", encoding="utf-8") as stream:
            json.dump(records, stream, indent=2)


class MySqlExpenseRepository(ExpenseRepository):
    def __init__(self, settings, connect=None):
        self.settings = settings
        self.connect = connect

    def _open(self):
        try:
            import pymysql
        except ImportError as error:
            raise DatabaseError("Install dependencies with bash build.sh setup.") from error

        connect = self.connect or pymysql.connect
        try:
            return connect(
                **self.settings.connection_options(),
                database=self.settings.name,
                autocommit=False,
            )
        except pymysql.MySQLError as error:
            raise DatabaseError(
                "Cannot connect to MySQL. Start MAMP, check config/database.yaml, "
                "and create the database with bash build.sh db-create."
            ) from error

    def load(self):
        connection = self._open()
        import pymysql

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT e.expense_date, c.name, e.description, e.amount_cents "
                    "FROM expenses e JOIN categories c ON e.category_id = c.category_id "
                    "ORDER BY e.expense_id"
                )
                return [[day.isoformat(), category, description, cents]
                        for day, category, description, cents in cursor.fetchall()]
        except pymysql.MySQLError as error:
            raise DatabaseError("Could not load MySQL expenses. Check the database tables.") from error
        finally:
            connection.close()

    def save(self, records):
        check_mysql_records(records)
        connection = self._open()
        import pymysql

        try:
            connection.begin()
            with connection.cursor() as cursor:
                write_expense_list(cursor, records)
            connection.commit()
        except Exception as error:
            try:
                connection.rollback()
            except pymysql.MySQLError:
                pass
            if isinstance(error, pymysql.MySQLError):
                raise DatabaseError(
                    "Database save failed. Reload to verify the saved data before retrying."
                ) from error
            raise
        finally:
            connection.close()


class DatabaseError(RuntimeError):
    """A database error that can be shown in the menu."""


def check_mysql_records(records):
    """Check the list before connecting, including the MySQL column limits."""
    check_records(records)
    for day, category, description, cents in records:
        if day < "1000-01-01" or len(category) > 255:
            raise ValueError("MySQL requires dates from year 1000 and categories up to 255 characters.")
        if len(description.encode("utf-8")) > 65535 or cents > 2**64 - 1:
            raise ValueError("Description or amount exceeds the database storage limit.")


def find_or_create_category(cursor, name):
    cursor.execute("SELECT category_id, name FROM categories WHERE name = %s", (name,))
    existing = cursor.fetchone()
    if existing:
        category_id, stored_name = existing
        if stored_name != name:
            raise ValueError(
                f"Use the existing category spelling: {stored_name!r}. "
                "Your database treats these category names as equal."
            )
        return category_id

    cursor.execute("INSERT INTO categories (name) VALUES (%s)", (name,))
    return cursor.lastrowid


def write_expense_list(cursor, records):
    # Replace the old list inside the transaction, so a failed save can roll back.
    cursor.execute("DELETE FROM expenses")
    category_ids = {}
    for day, category, description, cents in records:
        if category not in category_ids:
            category_ids[category] = find_or_create_category(cursor, category)

        cursor.execute(
            "INSERT INTO expenses "
            "(expense_date, category_id, description, amount_cents) "
            "VALUES (%s, %s, %s, %s)",
            (day, category_ids[category], description, cents),
        )


@dataclass(frozen=True)
class DatabaseSettings:
    host: str
    port: int
    user: str
    password: str = field(repr=False)
    name: str

    @classmethod
    def load(cls, filename=DEFAULT_CONFIG):
        import yaml

        with Path(filename).open(encoding="utf-8") as stream:
            document = yaml.safe_load(stream)
        values = document.get("database") if isinstance(document, dict) else None
        if not isinstance(values, dict):
            raise ValueError("YAML must contain a database mapping.")
        for key in ("host", "user", "name"):
            if not isinstance(values.get(key), str) or not values[key].strip():
                raise ValueError(f"database.{key} must contain text.")
        if not isinstance(values.get("password"), str):
            raise ValueError("database.password must be a quoted string.")
        port = values.get("port")
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("database.port must be an integer from 1 to 65535.")
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", values["name"]):
            raise ValueError("Database name must be a simple SQL identifier.")
        return cls(**{key: values[key] for key in ("host", "port", "user", "password", "name")})

    def connection_options(self):
        return dict(host=self.host, port=self.port, user=self.user,
                    password=self.password, charset="utf8mb4", connect_timeout=5)


def save_expenses(records, filename=None):
    if filename is None:
        filename = input("Save filename, for example expenses.json: ").strip()
        if not filename or input("Save and replace this file if it exists? y/n: ") != "y":
            return False
    ExpenseService(JsonExpenseRepository(filename)).save(records)
    print("Expenses saved.")
    return True

def load_expenses(current, filename=None):
    if filename is None:
        if input("Replace current expenses? Save first. y/n: ") != "y":
            return current
        filename = input("JSON filename to open (blank to cancel): ").strip()
        if not filename:
            return current
    records = ExpenseService(JsonExpenseRepository(filename)).load()
    print("Expenses loaded.")
    return records


def export_csv(records, filename=None):
    if filename is None:
        filename = input("CSV filename, for example expenses.csv: ").strip()
        if not filename:
            raise ValueError("Enter a filename.")
        if input("Export and replace this file if it exists? y/n: ") != "y":
            return
    if not filename:
        raise ValueError("Enter a filename.")

    with open(filename, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Date", "Category", "Description", "Amount"])
        for day, category, description, cents in records:
            writer.writerow([day, category, description, format_cents(cents)])

    print("CSV exported.")


def database_service():
    try:
        import yaml
    except ImportError as error:
        raise DatabaseError("Install dependencies with bash build.sh setup.") from error
    try:
        settings = DatabaseSettings.load()
    except FileNotFoundError as error:
        raise DatabaseError(
            "Copy config/database.example.yaml to config/database.yaml "
            "and enter your MAMP settings."
        ) from error
    except yaml.YAMLError as error:
        raise DatabaseError("Invalid YAML in config/database.yaml. Check indentation and quoting.") from error
    return ExpenseService(MySqlExpenseRepository(settings))
