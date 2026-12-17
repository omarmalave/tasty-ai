"""Bounded replay verification over two independent preference histories."""
from itertools import product
from agents import run
from unittest.mock import Mock


def check():
    count = 0
    for old, new, term, mode in product((0, 15, 20, 31, 1000), (10, 20, 35, 90),
                                        ("japanese vegetarian", "chicken"), ("under", "at most")):
        prior = f"preset:en:0:0:{old}:{term}"
        limit = new + int(mode == "at most")
        model = Mock(side_effect=[["en", "search", "salmon"], ["accept"]])
        find = Mock(return_value=[dict(id=123, conflict=False, title="Meal")])
        reply = run([prior, f"Now {mode} {new} minutes"], find, model)
        assert reply["history"] == [f"preset:en:0:0:{limit}:{term}"], (prior, new, mode)
        assert find.call_args.args == (term,) and find.call_args.kwargs["under"] == limit
        fresh = run(["Under 30 minutes"], find, Mock(side_effect=[["en", "search"], ["accept"]]))
        assert fresh["history"] == ["preset:en:0:0:30:"]
        count += 1
    print("Verified time corrections and fresh conversations:", count)


if __name__ == "__main__":
    check()
