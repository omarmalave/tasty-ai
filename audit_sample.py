"""Review agreement and near duplicates in the local profile's reservoir."""
import itertools
import json
import re
from collections import Counter
from pathlib import Path


def words(text):
    return set(re.findall("[a-z]+", text.lower()))


def audit(sample):
    counts = Counter()
    diversity = set()
    signatures = []
    examples = {}
    for ordinal, title, ingredients, text, entities, flags in sample:
        food = words(" ".join(ingredients))
        instructions = words(text)
        ner = words(" ".join(entities))
        diversity.update(x.strip().lower() for x in entities if x.strip())
        signatures.append((ordinal, food | instructions | words(title)))
        for line in ingredients:
            tokens = words(line)
            if not tokens:
                continue
            counts["lines"] += 1
            for field, vocabulary in (("directions", instructions), ("ner", ner)):
                hit = bool(tokens & vocabulary)
                counts[field] += hit
                examples.setdefault(field + ("_hit" if hit else "_miss"), [ordinal, line])
        for flag in flags:
            examples.setdefault(flag, ordinal)
    near = []
    for (i, a), (j, b) in itertools.combinations(signatures, 2):
        if not a or min(len(a), len(b)) < .9 * max(len(a), len(b)):
            continue
        intersection = len(a & b)
        if intersection >= .9 * (len(a) + len(b) - intersection):
            near.append([i, j])
    n = len(sample)
    return dict(records=n, unique_entities=len(diversity), mentions=counts,
                candidate_pairs=n*(n-1)//2, near_count=len(near),
                near_examples=near[:5], examples=examples)


if __name__ == "__main__":
    report = json.loads(Path("outputs/profile.json").read_text())
    if not report["complete"]:
        raise ValueError("Incomplete profile")
    print(json.dumps(audit(report["sample"]), indent=2))
