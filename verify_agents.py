"""Verify the hosted path with local MCP and synthetic model responses."""
import json
import threading
from unittest.mock import patch

from playwright.sync_api import sync_playwright

from chat import Handler, application


class Hosted(Handler):
    agent_enabled = True


def verify():
    responses = [
        ["es", "search", "italian", "low", "~impossibleingredient"],
        ["retry"], ["accept"], ["es", "faster"], ["es", "search", "30"],
        ["stop"], ["es", "reset"], ["es", "second"],
    ]
    usage = dict(model="fixture", tokens=10, usd=0.00001, ms=1)

    def translate(recipe):
        return dict(recipe=dict(recipe, title="Rollitos de carne"), **usage)

    def image(recipe):
        return dict(id=recipe["id"], image="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==", **usage)

    with application(0, handler=Hosted) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = p.chromium.launch(executable_path="/usr/bin/chromium")
            for width in (390, 1280):
                with patch("agents.infer", side_effect=[(r, usage) for r in responses]), \
                        patch("chat.localize_recipe", translate), patch("chat.illustrate", image):
                    page = browser.new_page(viewport={"width": width, "height": 850})
                    page.set_default_timeout(8000)
                    page.goto(f"http://127.0.0.1:{server.server_port}/")
                    for message, expected in [
                        ("Hola, busco una cena italiana que sea baja en carbohidratos.", "Candidatas según"),
                        ("Me gusta la idea del Cacciatore, pero no tengo mucho tiempo. ¿Tienes algo más rápido?", "No puedo determinar"),
                        ("Tengo menos de media hora", "No encontré tiempos"),
                        ("Sin límite de tiempo", "Candidatas según"),
                        ("Me quedo con la segunda", "Rollitos de carne"),
                    ]:
                        page.locator("form input").fill(message)
                        page.locator("form input").press("Enter")
                        page.locator("form input:enabled").wait_for()
                        page.get_by_text(expected).last.wait_for()
                    page.get_by_text("Imagen generada por IA").wait_for()
                    page.get_by_text("RecipeNLG · #1105854").wait_for()
                    assert "Traza del turno" not in page.locator("body").inner_text()
                    page.locator("#inspect").click()
                    with page.expect_download() as event:
                        page.locator("#export").click()
                    records = json.loads(event.value.path().read_text())
                    assert len(records) == 5
                    assert [c["decision"] for c in records[0]["actions"][0]["calls"]] == ["search", "retry", "accept"]
                    assert records[0]["tokens"] == 30
                    assert [a["kind"] for a in records[-1]["actions"]] == ["agent","translate","image"]
                    print(width, "Agent retry, five turns, automatic final actions and trace passed")
                    page.close()
            browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    verify()
