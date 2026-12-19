"""Verify the hosted path with local MCP and synthetic model responses."""
import json
import os
import threading
from unittest.mock import patch

from playwright.sync_api import sync_playwright

from chat import Handler, application


class Hosted(Handler):
    agent_enabled = True


def verify():
    responses = [
        ["es", "search", "italian", "low", "~impossibleingredient"],
        ["retry"], ["accept"], ["es", "faster"], ["accept"], ["es", "search", "30"],
        ["accept"], ["es", "compare"], ["es", "second"],
    ]
    usage = dict(model="fixture", tokens=10, usd=0.00001, ms=1)

    def translate(recipe):
        return dict(recipe=dict(recipe, title="Plato elegido"), **usage)

    def image(recipe):
        return dict(id=recipe["id"], image="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==", **usage)

    with application(0, handler=Hosted) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = p.chromium.launch(executable_path="/usr/bin/chromium")
            for width in (390, 1280):
                with patch("agents.infer", side_effect=[(r, usage) for r in responses]), \
                        patch("chat.localize_titles", lambda names: (["Plato español"] * len(names), usage)), patch("chat.localize_recipe", translate), patch("chat.illustrate", image):
                    page = browser.new_page(viewport={"width": width, "height": 850})
                    page.set_default_timeout(8000)
                    page.goto(f"http://127.0.0.1:{server.server_port}/")
                    for message, expected in [
                        ("Hola, busco una cena italiana que sea baja en carbohidratos.", "Te propongo"),
                        ("Me gusta la primera opción, pero no tengo mucho tiempo. ¿Tienes algo más rápido?", "Estas opciones"),
                        ("Que no duren más de 30 minutos", "Estas opciones"),
                        ("¿Cuál de las dos primeras tarda menos?", None),
                        ("Me quedo con la segunda", "Plato elegido"),
                    ]:
                        page.locator("form input").fill(message)
                        with page.expect_response("**/agent") as pending:
                            page.locator("form input").press("Enter")
                        payload = pending.value.json()
                        if expected is None:
                            first, second = payload["cards"][:2]
                            a, b = first["total_minutes"], second["total_minutes"]
                            assert 0 < a <= 30 and 0 < b <= 30
                            expected = "empatan" if a == b else ("la primera" if a < b else "la segunda")
                            assert expected in payload["text"]
                            selected = second["id"]
                        if "recipe" in payload:
                            assert payload["recipe"]["id"] == selected
                            assert payload["recipe"]["title"] == "Plato elegido"
                            assert "Traduciendo" not in page.locator("body").inner_text()
                        page.locator("form input:enabled").wait_for()
                        page.get_by_text(expected).last.wait_for()
                    page.get_by_text("Imagen generada por IA").wait_for()
                    page.get_by_text(f"RecipeNLG · #{selected}").wait_for()
                    assert "Traza del turno" not in page.locator("body").inner_text()
                    page.locator("#inspect").click()
                    page.locator("#timeline summary").first.click()
                    route = page.locator("#timeline .route").first
                    assert route.is_visible() and route.locator('[data-decision="retry"]').count() == 1
                    assert route.evaluate("e=>e.scrollWidth<=e.clientWidth")
                    with page.expect_download() as event:
                        page.locator("#export").click()
                    records = json.loads(event.value.path().read_text())
                    assert len(records) == 5
                    if os.getenv("CHECK_QDRANT") == "1":
                        assert any(s.get("engine") == "qdrant" for s in records[0]["actions"][0]["spans"])
                        assert "Qdrant" in page.locator("#timeline").inner_text()
                    assert [c["decision"] for c in records[0]["actions"][0]["calls"]] == ["search", "retry", "accept", "es"]
                    steps = records[0]["actions"][0]["steps"]
                    assert [s["role"] for s in steps] == [
                        "orchestrator", "planner", "retrieval", "specialist", "retrieval", "specialist", "titles", "response"]
                    assert records[-1]["actions"][-1]["steps"][-1]["role"] == "image"
                    assert records[0]["tokens"] == 40
                    assert [a["kind"] for a in records[-1]["actions"]] == ["agent","image"]
                    print(width, "Agent retry, five turns, automatic final actions and trace passed")
                    page.close()
            browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    verify()
