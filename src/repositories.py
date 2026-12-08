"""Persistence tier; existing JSON rows remain backward compatible."""
from abc import ABC, abstractmethod
import json
from pathlib import Path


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
