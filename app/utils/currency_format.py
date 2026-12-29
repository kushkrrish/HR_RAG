from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

_SUPPORTED_CURRENCIES = {"INR": "₹", "USD": "$", "EUR": "€"}


def format_currency(amount: str | int | float | Decimal, currency: str = "INR") -> str:
    """Format a monetary amount safely with explicit currency validation."""
    code = currency.strip().upper()
    symbol = _SUPPORTED_CURRENCIES.get(code)
    if symbol is None:
        raise ValueError(f"Unsupported currency code: {code}")

    try:
        value = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Invalid monetary amount: {amount!r}") from exc

    return f"{symbol}{value:,.2f}"
