"""Validated YAML connection settings shared by database tools."""
from dataclasses import dataclass, field
from pathlib import Path
import re
import yaml

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "config" / "database.yaml"


@dataclass(frozen=True)
class DatabaseSettings:
    host: str
    port: int
    user: str
    password: str = field(repr=False)
    name: str

    @classmethod
    def load(cls, filename=DEFAULT_CONFIG):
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
