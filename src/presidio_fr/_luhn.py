"""Luhn checksum."""


def luhn_valid(digits: str) -> bool:
    """Return True if the digits satisfy the Luhn formula, counted from the right."""
    total = 0
    for i, digit in enumerate(reversed(digits)):
        n = int(digit)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0
