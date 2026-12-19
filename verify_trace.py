"""Check the five-turn offline session before any optional provider actions."""


def verify_trace(turns, image):
    assert [t["turn"] for t in turns] == [1, 2, 3, 4, 5]
    for turn in turns:
        actions = turn["actions"]
        kinds = ["chat", "image"] if image and turn["turn"] == 5 else ["chat"]
        assert [a["kind"] for a in actions] == kinds
        assert all(a["status"] == "ok" for a in actions)
        assert not turn["unknownCharges"]
        assert turn["usd"] == sum(a.get("provider", {}).get("usd", 0) for a in actions)
        assert turn["tokens"] == sum(a.get("provider", {}).get("tokens", 0) for a in actions)
        assert ("provider" in actions[-1]) == (len(kinds) == 2)
        assert "provider" not in actions[0]
    assert any(not s["replay"] and s["found"] == 0 for s in turns[2]["actions"][0]["spans"])
    if image:
        assert turns[-1]["usd"] > 0 and turns[-1]["tokens"] > 0
