from decimal import Decimal, localcontext
import re

from runner import require, run

# Official fixed rate of the Saudi riyal. Floating currencies are shown as entered.
FIXED_PER_USD = {"SAR": Decimal("3.75")}


def amount(row, field):
    raw = row[field]
    if not re.fullmatch(r"-?[0-9]{1,16}(?:\.[0-9]{1,2})?", raw):
        raise ValueError(f"{row['id']}: invalid amount in {field}")
    value = Decimal(raw)
    if field in ("budget", "remaining") and value < 0:
        raise ValueError(f"{row['id']}: negative {field}")
    return value


def display(value):
    return f"{value:,.2f}"


def dollars(value, currency, sign=""):
    """Add the US dollar equivalent where the currency has a fixed official rate."""
    rate = FIXED_PER_USD.get(currency)
    return f" (USD {value / rate:{sign},.2f})" if rate and value else ""


def check(rows, on):
    """Forecast on a single currency basis, separating pending exposure."""
    currency = rows[0]["currency"]
    if not re.fullmatch("[A-Z]{3}", currency):
        raise ValueError("use a three-letter uppercase currency code")
    items = []
    keys = ["approved", "forecast", "variance", "pending", "scenario"]
    with localcontext() as context:
        context.prec = 40
        totals = dict.fromkeys(keys, Decimal(0))
        for row in rows:
            require(row, "package", "owner")
            if row["currency"] != currency:
                raise ValueError(f"{row['id']}: mixed currencies")
            approved = amount(row, "budget") + amount(row, "changes")
            if approved < 0:
                raise ValueError(f"{row['id']}: approved budget below zero")
            forecast = amount(row, "incurred") + amount(row, "remaining")
            delta = forecast - approved
            pending = amount(row, "pending")
            figures = dict(zip(keys, [approved, forecast, delta, pending, forecast + pending]))
            for key, value in figures.items():
                totals[key] += value
            items.append({
                "id": row["id"], "owner": row["owner"], "flag": delta > 0 or pending != 0,
                "detail": f"{row['package']} · {currency} {delta:+,.2f}{dollars(delta, currency, '+')} vs budget"
                          f" / pending {display(pending)}{dollars(pending, currency)}",
                **{key: f"{v:.2f}" for key, v in figures.items()},
            })
        return {
            "label": "Forecast vs budget",
            "metric": f"{currency} {totals['variance']:+,.2f}{dollars(totals['variance'], currency, '+')}",
            "summary": f"Forecast {display(totals['forecast'])}{dollars(totals['forecast'], currency)} against "
                       f"{display(totals['approved'])}{dollars(totals['approved'], currency)}. With pending exposure "
                       f"{display(totals['scenario'])}{dollars(totals['scenario'], currency)}.",
            "currency": currency,
            "totals": {key: f"{v:.2f}" for key, v in totals.items()},
            "items": items,
        }


if __name__ == "__main__":
    run("id package owner currency budget changes incurred remaining pending", check)
