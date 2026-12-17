"""Exhaustive finite input check against the production reviewer."""
from itertools import product

from chat import review_candidates


def check():
    count = 0
    for length in range(9):
        for conflicts in product((False, True), repeat=length):
            rows = [dict(id=i, conflict=c) for i, c in enumerate(conflicts)]
            calls = []

            def find(query, limit, **filters):
                calls.append((query, limit, filters))
                return rows[:limit]

            results, trace = review_candidates(find, "chicken", italian=True, under=30)
            expected = [i for i, c in enumerate(conflicts) if not c][:3]
            depths = [3, 24] if length >= 3 and any(conflicts[:3]) else [3]
            if ([r["id"] for r in results] != expected
                    or [t["depth"] for t in trace] != depths
                    or calls != [("chicken", d, dict(italian=True, under=30)) for d in depths]):
                raise AssertionError((conflicts, expected, results, calls))
            count += 1
    print("Verified conflict sequences:", count)


if __name__ == "__main__":
    check()
