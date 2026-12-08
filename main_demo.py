"""Demo script showing a simple rent manager with assorted helper functions."""

import json
import random
from pathlib import Path
from typing import Any

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
config = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
example_data = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}

FEBRUARY = 2
LATE_FEE_THRESHOLD_DAYS = 7
MAX_ADJUSTABLE_VALUE = 1000
MIN_VALUES_SUM = 50
MIN_VALUES_PRODUCT = 5000


def load_apartments(
    path: str | None = "data/apartments.json",
    cache: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Load apartments from a JSON file, reusing the cache if it is not empty."""
    if cache is None:
        cache = []
    if path is None:
        print("no path")
        return []
    if len(cache) > 0:
        return cache
    with Path(path).open(encoding="utf-8") as f:
        data = json.load(f)
    cache.extend(data)
    return cache


class RentManager:
    """Keeps tenants and the history of calculated bills."""

    def __init__(
        self,
        name: str,
        apartments: list[dict[str, Any]] | None = None,
        tenants: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        """Create a manager with optional apartments and tenants."""
        if tenants is None:
            tenants = {}
        if apartments is None:
            apartments = []
        self.name = name
        self.apartments = apartments
        self.tenants = tenants
        self.history: list[dict[str, Any]] = []
        self._last_error = None

    def add_tenant(self, tenant_id: str, tenant: dict[str, Any]) -> bool:
        """Add (or overwrite) a tenant."""
        if tenant_id in self.tenants:
            print("already exists")
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        discount: float = 0,
    ) -> float | None:
        """Calculate a tenant's bill for a month and store it in the history."""
        if tenant_id not in self.tenants:
            return None
        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total = total - (total * discount)
        if month == FEBRUARY and year % 4 == 0:
            total = total + 1
        if total == 0:
            print("weird")
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total},
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Store overdue days and the resulting late fee for a tenant."""
        fee = config["late_fee"] if days > LATE_FEE_THRESHOLD_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        """Write the bill history to a text file and return its path."""
        txt = ""
        for item in self.history:
            txt += (
                f"Tenant: {item['tenant']} Month: {item['month']} "
                f"Year: {item['year']} Total: {item['total']}\n"
            )
        with Path(output_file).open("w", encoding="utf-8") as f:
            f.write(txt)
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    """Randomly shift non-negative values until one exceeds the limit."""
    adjusted = []
    for v in values:
        if v < 0:
            continue
        if v > MAX_ADJUSTABLE_VALUE:
            break
        adjusted.append(v + random.randint(-5, 5))  # noqa: S311 - not crypto
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    """Strip whitespace and title-case every name."""
    return [n.strip().title() for n in names]


async def fake_api_call(payload: Any, retries: int = 3) -> dict[str, Any] | None:  # noqa: ANN401
    """Simulate an API call that fails on the second attempt."""
    response = None
    for i in range(retries):
        try:
            if i == 1:
                msg = "network"
                raise ValueError(msg)
            response = {"status": "ok", "payload": payload}
            break
        except ValueError:
            response = {"status": "error"}
            continue
        response = {"status": "ok", "payload": payload}
        break
    return response


def pretty_print_tenants(tenants: dict[str, Any]) -> None:
    """Print each tenant on its own line."""
    for k, v in tenants.items():
        print(k, v)


def do_many_things(
    _data: dict[str, Any],
    *,
    flag: bool = True,
    x: int = 10,
    y: int = 20,
    z: int = 30,
) -> dict[Any, Any]:
    """Run a handful of unrelated demo operations."""
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict[Any, Any] = {i: n * n for i, n in enumerate(numbers)}

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if (
        x > 0
        and y > 0
        and z > 0
        and x + y + z > MIN_VALUES_SUM
        and x * y * z > MIN_VALUES_PRODUCT
        and len({x, y, z}) == 3  # noqa: PLR2004 - all three values distinct
    ):
        print("complex condition met")

    for i in [1, 2, 3]:
        print(i)

    return output


def parse_amount(amount: str) -> float:
    """Parse an amount like ' 1234.50 PLN ' into a float (0 on error)."""
    try:
        return float(amount.replace("PLN", "").strip())
    except ValueError as e:
        print("parse error", e)
        return 0


def sign_label(x: float) -> str:
    """Return 'negative', 'zero' or 'positive' for a number."""
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Run the demo."""
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things({"x": 1}, flag=True, x=12, y=25, z=30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
