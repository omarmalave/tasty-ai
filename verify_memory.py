"""Exercise opt-in memory against the full private catalog with synthetic provider calls."""
import threading
from unittest.mock import patch
from playwright.sync_api import sync_playwright
from verify_agents import Hosted, application


def verify_consent(page, url):
    page.goto(url)
    def ask(text):
        page.locator("form input").fill(text)
        with page.expect_response("**/agent") as event:
            page.locator("form input").press("Enter")
        page.locator("form input:enabled").wait_for()
        return event.value.json()

    def saved():
        return page.evaluate("localStorage.getItem('tastyai.preferences.v1')")

    offer = page.locator("#proposal")
    confirm = page.locator("#confirm-preference")
    ask("Hoy quiero algo vegetariano en menos de 20 minutos")
    assert offer.is_hidden() and saved() is None
    page.reload()
    prompt = "Soy vegetariana y hoy quiero una cena japonesa en menos de 20 minutos"
    result = ask(prompt)
    assert result["preferenceSuggestion"] == "preset:es:0:0:0:vegetarian"
    assert result["history"][0] == "preset:es:0:0:20:japanese vegetarian"
    assert saved() is None and "vegetariana" in offer.inner_text() and "20" not in offer.inner_text()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    confirm.click()
    assert saved() == result["preferenceSuggestion"]
    page.reload()
    page.locator("#resume").click()
    page.locator(".dish").first.wait_for()
    assert page.evaluate("turns[0]") == saved()
    assert offer.is_hidden()
    page.reload()
    ask("Prefiero la comida mexicana")
    assert "vegetariana" in offer.inner_text() and "mexicana" in offer.inner_text()
    page.get_by_text("Ahora no", exact=True).click()
    assert saved() == result["preferenceSuggestion"]
    page.reload()
    ask("Prefiero la comida mexicana")
    confirm.click()
    assert saved() == "preset:es:0:0:0:mexican"
    page.locator("#forget").click()
    assert saved() is None
    page.reload()
    ask("I love Thai food")
    assert "Remember this preference?" in offer.inner_text()
    page.reload()
    assert saved() is None


def verify(page, url):
    page.goto(url)
    def ask(text):
        page.locator("form input").fill(text)
        page.locator("form input").press("Enter")
        page.locator("form input:enabled").wait_for()

    ask("Cena japonesa vegetariana en menos de 20 minutos")
    page.locator("#save").click()
    page.reload()
    assert "< 20 min" in page.locator("#saved").inner_text()
    page.locator("#resume").click()
    page.locator(".dish").first.wait_for()
    ask("Ahora en menos de 25 minutos")
    page.locator("#save").click()
    assert "< 25 min" in page.locator("#saved").inner_text()
    page.locator(".dish:enabled").first.click()
    page.locator("article img").wait_for()
    page.locator("article button[id^=like]").click()
    page.reload()
    isolated = page.context.browser.new_page()
    isolated.goto(url)
    assert isolated.locator("#likes").is_hidden() and isolated.locator("#saved").is_hidden()
    isolated.close()
    page.locator("#forget").click()
    page.locator("#likes summary").click()
    with page.expect_response("**/chat") as related:
        page.get_by_text("Más como este").click()
    result = related.value.json()
    assert result["cards"] and all(c["id"] != related.value.request.post_data_json["id"] for c in result["cards"])
    page.reload()
    page.locator("#likes summary").click()
    page.locator("#likes button").first.click()
    page.locator("article img").wait_for()
    assert page.evaluate("records[0].memory") == "episodic"
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.evaluate("""() => {
      const [item]=episodes();
      localStorage.setItem(episodeKey,JSON.stringify([{...item,id:1}]));
    }""")
    page.reload()
    page.locator("#likes summary").click()
    with page.expect_response("**/chat") as event:
        page.locator("#likes button").first.click()
    assert event.value.status == 409
    assert page.locator("article").count() == 0
    page.locator("#likes button").last.click()
    page.reload()
    assert page.locator("#likes").is_hidden() and page.locator("#saved").is_hidden()


if __name__ == "__main__":
    usage = dict(model="fixture", tokens=1, usd=0, ms=1)
    def infer(role, data):
        if role == "planner":
            if "Thai" in data["message"]:
                return ["en", "search", "thai"], usage
            if "mexicana" in data["message"]:
                return ["es", "search", "mexican"], usage
            return ["es", "search"], usage
        return ["accept"], usage

    with application(0, handler=Hosted) as server, sync_playwright() as p, \
            patch("agents.infer", infer), patch("chat.localize_titles", lambda names: (names, usage)), \
            patch("chat.localize_recipe", lambda recipe: dict(recipe=recipe, **usage)), \
            patch("chat.illustrate", lambda r: dict(id=r["id"], image="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==", **usage)):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = p.chromium.launch(executable_path="/usr/bin/chromium")
        for width in (390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 820})
            page.set_default_timeout(8000)
            verify(page, f"http://127.0.0.1:{server.server_port}/")
            verify_consent(page, f"http://127.0.0.1:{server.server_port}/")
            page.close()
            print(width, "Preference consent, recall, replacement, stale ID rejection and erasure passed")
        browser.close()
        server.shutdown()
