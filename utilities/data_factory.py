"""Unique customer and payee data for each run."""
import random
import uuid

from faker import Faker

fake = Faker("en_US")


def new_customer() -> dict:
    tag = uuid.uuid4().hex[:8]
    return {
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "street": fake.street_address(),
        "city": fake.city(),
        "state": fake.state_abbr(),
        "zip_code": fake.zipcode(),
        "phone": fake.numerify("##########"),
        "ssn": fake.numerify("#########"),
        "username": f"qa_{tag}",
        "password": f"Pass{tag[:4]}!",
    }


def new_payee(account_number: int | str) -> dict:
    return {
        "name": fake.company(),
        "street": fake.street_address(),
        "city": fake.city(),
        "state": fake.state_abbr(),
        "zip_code": fake.zipcode(),
        "phone": fake.numerify("##########"),
        "account": str(account_number),
    }


def random_amount(low: float = 5, high: float = 40) -> float:
    return round(random.uniform(low, high), 2)
