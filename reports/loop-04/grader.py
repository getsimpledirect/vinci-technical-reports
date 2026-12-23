"""December 16 extraction checks. A missing prediction scores wrong."""
import hashlib
import json
import re
import zipfile

NUMBER = re.compile(r"-?\$?\d[\d,]*(?:\.\d+)?")
LABEL = re.compile(r"[ \t]*([(\[])?[ \t]*([A-Za-z0-9])(?![A-Za-z0-9])(?!\.\d)")


def gsm(text, gold):
    text = text.split("\nQ:")[0]
    numbers = NUMBER.findall(text)
    last = numbers[-1] if numbers else None
    cues = list(re.finditer("####|the answer is", text, re.I))
    strict = NUMBER.search(text, cues[-1].end()) if cues else None
    cue = "The answer is"
    original = NUMBER.search(text, text.rindex(cue) + len(cue)) if cue in text else None

    def right(value):
        if not value:
            return False
        return abs(float(value.replace(",", "").replace("$", "")) - float(gold)) <= 1e-6

    return [right(original[0] if original else last), right(strict and strict[0]), right(last)]


def first_answer(text, gold):
    """Exploratory rule written December 22, 2026 after inspecting results."""
    prefix = text.split("\nQ:", 1)[0]
    prefix = re.split(r"\n(?:#|Question:|Q:|Problem)", prefix, maxsplit=1)[0]
    return gsm(prefix, gold)[0]


def arc_key(path):
    with zipfile.ZipFile(path) as archive:
        raw = archive.read("ARC-V1-Feb2018-2/ARC-Challenge/ARC-Challenge-Test.jsonl")
    if hashlib.sha256(raw).hexdigest() != "9fa8ffb3e3a1f88cb302d53dd95aae81e39209ad9bcf974376b319d8fd35717c":
        raise ValueError("Unexpected ARC test split")
    return list(map(json.loads, raw.splitlines()))


def arc(text, key):
    kept = re.split(r"(?m)^[ \t]*(?:Question:|Q:)", text, 1)[0]

    def tagged(position, strict):
        if position < 0:
            return None
        match = LABEL.match(kept, position + len("Answer:"))
        if not match:
            return None
        if strict and not match[1] and re.match("[ \t]*[A-Za-z]", kept[match.end():]):
            return None
        label = match[2].upper()
        return label if label in "ABCDE12345" else None

    last = kept.rfind("Answer:")
    labels = re.findall(r"(?<![A-Za-z0-9])([A-E1-5])(?![A-Za-z0-9])", kept)
    loose = tagged(last, False) or (labels[-1] if labels else None)
    return [value == key for value in (tagged(kept.find("Answer:"), True), tagged(last, True), loose)]


def long_math(text, gold):
    def normalize(value):
        cleaned = value.replace("$", "").replace(",", "").replace(" ", "").removesuffix(".")
        cleaned = re.sub(r"^(-?[0-9]+)\.0+$", r"\1", cleaned)
        return "0" if cleaned == "-0" else cleaned

    def loose(value):
        return value.replace(",", "").replace("$", "").removesuffix(".").lower()

    tail = text.partition("The answer is")[2]
    first = re.match(r"\s*(-?(?:\$\s?)?[0-9][0-9,]*(?:\.[0-9]+)?)", tail)
    numbers = re.findall(r"-?[$0-9.,]{2,}|-?[0-9]+", text)
    return [bool(first and normalize(first[1]) == normalize(gold)),
            bool(numbers and loose(numbers[-1]) == loose(gold))]


def reading_key(path):
    import duckdb

    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != "8c6646d36bd5a95061e076788cf3161d11f6f3e7d625dac7a83bbed0a49f69f7":
        raise ValueError("Unexpected SQuAD validation split")
    return dict(duckdb.read_parquet(path).project("id, answers.text").fetchall())


def reading(text, golds):
    import string
    from collections import Counter

    def words(value):
        clean = value.lower().translate(str.maketrans("", "", string.punctuation))
        return re.sub(r"\b(a|an|the)\b", " ", clean).split()

    first = text.lstrip(" \t").partition("\n")[0].strip()
    line = next((s.strip() for s in text.split("\n") if s.strip()), "")
    loose = re.split("Passage:|Question:", re.sub("^Answer:", "", line, flags=re.I), 1)[0].strip()
    pred = words(loose)
    exact = bool(first) and any(words(first) == words(g) for g in golds)
    for gold in golds:
        ref = words(gold)
        overlap = sum((Counter(pred) & Counter(ref)).values())
        if overlap and 4 * overlap >= len(pred) + len(ref):
            return [exact, exact, True]
    return [exact, exact, False]
