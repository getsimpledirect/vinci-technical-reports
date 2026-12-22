"""GSM8K extraction from the saved grader, plus a last-number sensitivity check."""
import re

GSM = re.compile(r"#### (\-?[0-9\.\,]+)")
NUMBER = re.compile(r"[-+]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?|[-+]?\.[0-9]+")


def norm(s):
    s = s.replace(",", "").replace("$", "")
    return re.sub(r"\.$", "", s).lower()


def strict(text):
    match = GSM.search(text)
    return norm(match[1]) if match else None


def last_number(text):
    numbers = NUMBER.findall(text)
    return norm(numbers[-1]) if numbers else None
