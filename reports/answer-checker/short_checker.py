import re
from decimal import Decimal

NUMBER = re.compile(r"-?(\d{1,3}(,\d{3})+|\d+)(\.\d+)?")

def is_right(answer, key, units=()):
    text = answer.strip("*` \n").rstrip(".").strip("*` ")
    for unit in units:
        text = text.removesuffix(" " + unit)
    text = text.removeprefix("$")
    if not NUMBER.fullmatch(text):
        return False
    return Decimal(text.replace(",", "")) == Decimal(key.replace(",", ""))
