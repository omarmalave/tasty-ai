"""Exhaustive bounded replay check against chat.respond."""
from itertools import product

from chat import respond

ORDERS = ("first", "second", "third")
ACTIONS = (*ORDERS, "Which is faster?", "Similar recipes", "Dinner", "without eggs")


def check():
    count = 0
    for length in range(5):
        for actions in product(ACTIONS, repeat=length):
            for size in range(4):
                turns = ["Dinner", *actions]
                calls = []
                latest = []
                selected = None
                for turn in turns:
                    if turn in ORDERS:
                        rank = ORDERS.index(turn)
                        selected = latest[rank] if rank < len(latest) else None
                    elif turn == "without eggs":
                        latest, selected = [], None
                    elif turn == "Dinner" or (turn == "Similar recipes" and selected is not None):
                        calls.append(selected if turn == "Similar recipes" else None)
                        latest = [10 * len(calls) + i for i in range(size)]
                        selected = None

                observed = []

                def find(query, **filters):
                    observed.append(filters.get("seed"))
                    return [dict(id=10 * len(observed) + i, conflict=False) for i in range(size)]

                result = respond(turns, find)
                expected = selected if turns[-1] in ORDERS else None
                actual = result.get("recipe", {}).get("id")
                if actual != expected or observed != calls:
                    raise AssertionError((turns, size, expected, actual, calls, observed))
                if "recipe" in respond(["first"], find) or observed != calls:
                    raise AssertionError(("fresh session", turns, size))
                count += 1
    print("Verified selection histories:", count)


if __name__ == "__main__":
    check()
