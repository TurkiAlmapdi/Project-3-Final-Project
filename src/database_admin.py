"""Create/drop the configured database; expense CRUD is a later milestone."""
import argparse
from pathlib import Path
import pymysql
from config import DatabaseSettings, DEFAULT_CONFIG


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("create", "drop"))
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    args = parser.parse_args()
    settings = DatabaseSettings.load(args.config)
    if args.action == "drop":
        if input(f"Type {settings.name} to permanently delete this database: ") != settings.name:
            raise SystemExit("Canceled.")
    connection = pymysql.connect(**settings.connection_options())
    try:
        with connection.cursor() as cursor:
            if args.action == "drop":
                cursor.execute(f"DROP DATABASE IF EXISTS `{settings.name}`")
            else:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{settings.name}` CHARACTER SET utf8mb4")
                connection.select_db(settings.name)
                schema = Path(__file__).resolve().parents[1] / "sql" / "schema.sql"
                # This project's schema contains simple DDL, no procedures or embedded semicolons.
                sql = "\n".join(line for line in schema.read_text(encoding="utf-8").splitlines()
                                if not line.lstrip().startswith("--"))
                for statement in sql.split(";"):
                    if statement.strip():
                        cursor.execute(statement)
        print(f"Database {args.action} completed: {settings.name}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
