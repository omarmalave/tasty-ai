"""Run against python3 chat.py with Playwright and system Chromium."""
import json
import os
from playwright.sync_api import sync_playwright

def export_trace(page):
    with page.expect_download() as event:
        page.locator("#export").click()
    data = event.value.path().read_text()
    assert not any(word in data for word in ("salmón", "broccoli", "Cena", "Roll Ups", "API_KEY"))
    return json.loads(data)


def check_accounting(page):
    page.reload()
    assert page.locator("#export").is_disabled()
    page.route("**/ingredients", lambda route: route.fulfill(json=dict(
        language="es", terms=["salmon", "broccoli"], tokens=74, usd=0.0000102,
        model="fixture", ms=150)))
    page.locator("#ai").check()
    page.locator("form input").fill("salmón y brócoli")
    page.locator("form input").press("Enter")
    page.get_by_text("Búsqueda: salmon broccoli").wait_for()
    page.locator("main button:enabled").first.click()
    page.get_by_text("RecipeNLG · #1684957").wait_for()
    first, second = export_trace(page)
    assert first["tokens"] == 74 and first["usd"] == 0.0000102
    assert second["tokens"] == second["usd"] == 0
    assert second["actions"][0]["spans"][0]["replay"]
    page.unroute("**/ingredients")


def check_neighbors(page, label):
    if os.getenv("CHECK_VECTORS") != "1":
        return
    page.get_by_text(label, exact=True).click()
    first = page.locator("main > button:enabled").first
    first.wait_for()
    title = first.inner_text().split(". ", 1)[1]
    assert "Italian" in title and "Low Carb" in title
    first.click()
    page.locator("article").nth(1).wait_for()
    assert page.locator("article h2").last.inner_text() == title
    assert not page.locator("article small").last.inner_text().endswith("#1105854")
    print(label, title)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/chromium")
    for width in (390, 1280):
        page = browser.new_page(viewport={"width": width, "height": 850})
        page.set_default_timeout(4000)
        page.goto(os.getenv("CHAT_URL", "http://127.0.0.1:8077/"))
        page.get_by_text("Cena italiana", exact=False).click()
        page.get_by_text("¿Cuál de las dos").click()
        page.get_by_text("No puedo determinar").wait_for()
        for msg in ("Menos de media hora", "Sin límite de tiempo", "Me quedo con la segunda"):
            page.locator("form input").fill(msg)
            page.locator("form input").press("Enter")
            page.locator("form input:enabled").wait_for()
        page.get_by_text("No encontré tiempos").wait_for()
        assert page.locator("article small").inner_text().endswith("#1105854")
        assert page.locator("article ol li").count()
        page.get_by_text("Traza del turno 5").click()
        page.locator("details[open]").get_by_text("Historial #1 · MCP").first.wait_for()
        page.route("**/image", lambda route: route.fulfill(status=422))
        page.get_by_text("Generar imagen").click()
        page.get_by_text("Imagen no disponible").wait_for()
        assert page.locator("article ol li").count()
        page.route("**/translate", lambda route: route.fulfill(status=422))
        page.get_by_text("Enviar esta receta").click()
        page.get_by_text("Conservamos la receta").wait_for()
        assert page.locator("article section").is_visible()
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        last = export_trace(page)[-1]
        assert last["unknownCharges"] == 2 and last["actions"][-1]["status"] == "failed"
        check_neighbors(page, "Recetas similares")
        check_accounting(page)
        page.reload()
        page.locator("form input").fill("Sopa italiana de pollo en menos de 30 minutos")
        page.locator("form input").press("Enter")
        page.get_by_text("Sin límite de tiempo").click()
        page.get_by_text("Búsqueda local · 2 consultas").click()
        page.get_by_text("Límite 24").wait_for()
        titles = page.locator("main button:enabled").all_text_contents()[:3]
        assert len(titles) == 3 and all("soup" in title.lower() for title in titles)
        print(width, "Verified bounded retry and three soup titles")
        page.reload()
        page.locator("form input").fill("Italian low-carb dinner")
        page.locator("form input").press("Enter")
        page.get_by_text("Which of the first two").click()
        page.get_by_text("Neither of the first two").wait_for()
        page.locator("form input").fill("la segunda")
        page.locator("form input").press("Enter")
        page.get_by_role("heading", name="Directions").wait_for()
        assert page.locator("article small").inner_text().endswith("#1105854")
        check_neighbors(page, "Similar recipes")
        if width == 1280 and os.getenv("LIVE_INTENT") == "1":
            page.reload()
            page.set_default_timeout(25000)
            calls = []
            page.on("request", lambda req: calls.append(req.url) if req.url.endswith("/ingredients") else None)
            page.locator("form input").fill("Cena")
            page.locator("form input").press("Enter")
            page.get_by_text("Candidatas según").wait_for()
            page.locator("#ai").check()
            page.locator("form input").fill("salmón y brócoli")
            page.locator("form input").press("Enter")
            page.get_by_text("Búsqueda: salmon broccoli").wait_for()
            page.locator("main button:enabled").first.click()
            page.get_by_text("RecipeNLG · #1684957").wait_for()
            assert len(calls) == 1 and not page.locator("#ai").is_checked()
            print(page.locator("main small").first.inner_text())
        page.close()
    browser.close()
