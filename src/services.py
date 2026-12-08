"""Business tier: validate data before it crosses the persistence boundary."""
from validation import check_records


class ExpenseService:
    def __init__(self, repository):
        self.repository = repository

    def load(self):
        return check_records(self.repository.load())

    def save(self, records):
        self.repository.save(check_records(records))
