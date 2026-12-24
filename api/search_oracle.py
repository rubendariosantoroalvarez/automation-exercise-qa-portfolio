"""Contract assertions and exploratory lexical observations are intentionally separate."""
from dataclasses import dataclass

from api.client import ApiResult, assert_contract, assert_products


@dataclass(frozen=True)
class SearchObservation:
    total: int
    literal_name_matches: int
    literal_name_nonmatches: int


def assess_documented_search(result: ApiResult, term: str) -> SearchObservation:
    """The official Search Product example describes a searched products list.

    It does not specify that every product name contains the query verbatim,
    or which fields the service searches. Preserve the lexical observation
    without treating an undocumented matching rule as a product defect.
    """
    assert term in {"top", "tshirt", "jean"}, "Only documented example terms use this oracle"
    assert_contract(result, 200)
    rows = assert_products(result)
    assert rows, "Documented search example must return a non-empty product list"
    assert all(type(row["id"]) is int for row in rows), "Product ID must be an integer"
    assert len({row["id"] for row in rows}) == len(rows), "Search result contains duplicate IDs"
    matches = sum(term.casefold() in row["name"].casefold() for row in rows)
    return SearchObservation(len(rows), matches, len(rows)-matches)
