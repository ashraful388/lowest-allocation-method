"""Lowest Allocation Method for integer transportation problems. Python 3.8+."""

import argparse
import json
from pathlib import Path


def integer_vector(values, name, nonnegative=False):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError(f"{name} must be a nonempty array")
    if any(type(v) is not int or (nonnegative and v < 0) for v in values):
        raise ValueError(f"Invalid integer in {name}")
    return list(values)


def solve(costs, supply, demand, *, dummy_cost=0, method="lam"):
    """Return shipments and total cost, including any dummy route."""
    remaining_supply = integer_vector(supply, "supply", nonnegative=True)
    remaining_demand = integer_vector(demand, "demand", nonnegative=True)
    if not isinstance(costs, (list, tuple)) or len(costs) != len(supply):
        raise ValueError("Provide one cost row per supplier")
    matrix = [integer_vector(row, "cost row") for row in costs]
    if any(len(row) != len(demand) for row in matrix):
        raise ValueError("Provide one unit cost per destination in every row")
    if type(dummy_cost) is not int or method not in ("lam", "northwest"):
        raise ValueError("Use an integer dummy cost and method lam or northwest")

    difference = sum(supply) - sum(demand)
    dummy = None
    if difference > 0:
        dummy = "last column"
        remaining_demand.append(difference)
        for row in matrix:
            row.append(dummy_cost)
    elif difference < 0:
        dummy = "last row"
        remaining_supply.append(-difference)
        matrix.append([dummy_cost] * len(demand))

    shipments = [[0] * len(remaining_demand) for _ in remaining_supply]
    while True:
        rows = [i for i, amount in enumerate(remaining_supply) if amount]
        cols = [j for j, amount in enumerate(remaining_demand) if amount]
        if not rows:
            break
        if method == "northwest":
            i, j = rows[0], cols[0]
        else:
            smallest = min(min(remaining_supply[i] for i in rows),
                           min(remaining_demand[j] for j in cols))
            # Union of cells incident to a row or column with the smallest margin.
            # Comparing (cost, row, column) gives a reproducible final tie rule.
            _, i, j = min(
                (matrix[i][j], i, j) for i in rows for j in cols
                if remaining_supply[i] == smallest or remaining_demand[j] == smallest
            )
        amount = min(remaining_supply[i], remaining_demand[j])
        shipments[i][j] = amount
        remaining_supply[i] -= amount
        remaining_demand[j] -= amount

    total_cost = sum(cost * amount for row, assigned in zip(matrix, shipments)
                     for cost, amount in zip(row, assigned))
    return {"method": method, "shipments": shipments, "total_cost": total_cost, "dummy": dummy}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", type=Path, help="JSON file with costs, supply and demand")
    parser.add_argument("--method", choices=("lam", "northwest"), default="lam")
    args = parser.parse_args()
    try:
        payload = json.loads(args.instance.read_text(encoding="utf-8"))
        result = solve(**payload, method=args.method)
    except (OSError, TypeError, ValueError) as error:
        parser.exit(2, f"Invalid instance: {error}\n")
    print(json.dumps(result, indent=2))
