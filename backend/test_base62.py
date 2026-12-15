from app.core.base62 import encode_base62

numbers = [0, 1, 10, 61, 62, 125, 1000, 123456]

for number in numbers:
    short_code = encode_base62(number)

    print(f"Decimal: {number} -> Base62: {short_code}")