ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

BASE = len(ALPHABET)


def encode_base62(number: int) -> str:

    if number == 0:
        return ALPHABET[0]

    result = ""

    while number > 0:
        remainder = number % BASE

        result = ALPHABET[remainder] + result

        number = number // BASE

    return result