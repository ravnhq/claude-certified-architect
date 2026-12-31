"""Scored question quotas for a certification blueprint."""
from decimal import Decimal


def expected_draw(domains, size=60):
    """Use largest remainders with ties broken by ascending domain number."""
    weights = {d: Decimal(str(data["weight"])) for d, data in domains.items()}
    if sum(weights.values()) != 100 or min(weights.values()) <= 0:
        raise ValueError("Domain weights must be positive and total 100%")
    exact = {d: w * size / 100 for d, w in weights.items()}
    seats = {d: int(x) for d, x in exact.items()}
    ranked = sorted(seats, key=lambda d: (seats[d] - exact[d], int(d)))
    for d in ranked[:size - sum(seats.values())]:
        seats[d] += 1
    return seats
