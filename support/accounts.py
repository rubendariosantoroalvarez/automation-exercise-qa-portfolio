"""Own-run synthetic credentials. Only the explicit practice-site API is used."""
from dataclasses import dataclass, field
from secrets import token_hex
from uuid import uuid4


@dataclass(frozen=True)
class Account:
    email: str = field(repr=False)
    password: str = field(repr=False)
    name: str = "Portfolio QA"
    firstname: str = "Portfolio"
    lastname: str = "Test"
    company: str = "Example QA"
    address1: str = "100 Example Avenue"
    address2: str = "Suite 2"
    country: str = "Canada"
    state: str = "Ontario"
    city: str = "Example City"
    zipcode: str = "A1A 1A1"
    mobile_number: str = "5550100"
    title: str = "Mr"
    birth_date: str = "15"
    birth_month: str = "6"
    birth_year: str = "1990"

    @classmethod
    def fresh(cls):
        nonce=uuid4().hex
        return cls(email=f"qa-portfolio-{nonce}@example.invalid", password="Qa-" + token_hex(14), name="Portfolio QA "+nonce[:8])

    def fields(self) -> dict[str, str]:
        return vars(self).copy()

    def login_fields(self) -> dict[str, str]:
        return {"email": self.email, "password": self.password}

