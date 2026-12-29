"""Can one clue pass your test? usage: python one_clue.py questions.csv   (columns: question, answer)"""
import csv, random, re, sys
from collections import Counter, defaultdict

rows = [(r["question"], r["answer"]) for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))]
random.Random(1).shuffle(rows)
half = len(rows) // 2
choose, check = rows[:half], rows[half:]


def clues(text):
    words = Counter(re.findall(r"\w+", text.lower()))
    facts = {f"times it says '{w}'": n for w, n in words.items()}
    facts["number of words, in fives"] = sum(words.values()) // 5
    facts["number of lines"] = text.count("\n") + 1
    facts["number of digits"] = sum(c.isdigit() for c in text)
    return facts


seen = [(clues(q), a) for q, a in choose]
common = Counter(name for facts, _ in seen for name in facts)
usual = Counter(a for _, a in seen).most_common(1)[0][0]
results = []
for name in [n for n, times in common.items() if times >= len(seen) / 10]:
    table = defaultdict(Counter)
    for facts, answer in seen:
        table[facts.get(name, 0)][answer] += 1
    rule = {value: answers.most_common(1)[0][0] for value, answers in table.items()}
    right = sum(rule[facts.get(name, 0)] == a for facts, a in seen)
    results.append((right, name, rule))

print(f"always answering {usual!r}: {sum(a == usual for _, a in check)} of {len(check)}")
for right, name, rule in sorted(results, key=lambda r: -r[0])[:5]:
    fresh = sum(rule.get(clues(q).get(name, 0), usual) == a for q, a in check)
    print(f"{name}: {right} of {len(choose)} when chosen, {fresh} of {len(check)} on the other half")
