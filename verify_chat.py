"""Run against python3 chat.py with Playwright and system Chromium."""
import json
import os
import sqlite3
from recipes import INDEX
from verify_trace import verify_trace

with sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True) as db:
    full = db.execute("PRAGMA user_version").fetchone()[0] == 2
db.close()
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
    assert not page.locator("input[type=checkbox]").count()
    page.locator("form input").fill("Tengo salmón y brócoli")
    with page.expect_request("**/ingredients") as request:
        page.locator("form input").press("Enter")
    assert request.value.post_data_json == "salmón y brócoli"
    page.get_by_text("Candidatas según").last.wait_for()
    page.locator("main button:enabled").first.click()
    page.get_by_text("RecipeNLG · #1074459" if full else "RecipeNLG · #1684957").wait_for()
    assert "OpenRouter" not in page.locator("body").inner_text()
    first, second = export_trace(page)
    assert first["tokens"] == 74 and first["usd"] == 0.0000102
    assert second["tokens"] == second["usd"] == 0
    assert second["actions"][0]["spans"][0]["replay"]
    page.unroute("**/ingredients")


def check_memory(page, browser):
    page.reload()
    calls = []
    def capture(request):
        if request.method == "POST":
            calls.append(request.url.split("/")[-1])
    page.on("request", capture)
    page.locator("form input").fill("Italian low-carb dinner")
    page.locator("form input").press("Enter")
    page.locator("#save").click()
    assert page.evaluate("localStorage.getItem('tastyai.preferences.v1')") == "preset:en:1:1:0:"
    isolated = browser.new_page()
    isolated.goto(page.url)
    assert isolated.locator("#saved").is_hidden()
    isolated.evaluate("localStorage.setItem('tastyai.preferences.v1', 'preset:es:0:0:1500:chicken')")
    isolated.reload()
    assert isolated.locator("#saved").is_hidden()
    isolated.add_init_script("""Object.defineProperty(window, 'localStorage', {
        get() { throw new DOMException('blocked', 'SecurityError') }
    })""")
    isolated.reload()
    isolated.get_by_text("Pollo", exact=True).click()
    isolated.get_by_text("Candidatas según").wait_for()
    assert isolated.locator("#save").is_hidden()
    isolated.get_by_text("Almacenamiento local no disponible.").wait_for()
    isolated.close()
    page.get_by_text("New chat", exact=True).click()
    page.locator("#resume").wait_for()
    assert calls == ["chat"]
    page.locator("#resume").click()
    page.get_by_text("Which of the first two").wait_for()
    assert not page.locator("input[type=checkbox]").count()
    page.locator("main > button:enabled").nth(1).click()
    page.get_by_text("RecipeNLG · #1105854").wait_for()
    assert calls == ["chat"] * 3
    page.locator("#forget").click()
    page.reload()
    assert page.locator("#saved").is_hidden()
    assert page.evaluate("localStorage.getItem('tastyai.preferences.v1')") is None
    page.remove_listener("request", capture)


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
        page.set_default_timeout(25000 if full else 4000)
        page.goto(os.getenv("CHAT_URL", "http://127.0.0.1:8077/"))
        page.get_by_text("Cena italiana", exact=False).click()
        page.get_by_text("¿Cuál de las dos").click()
        page.get_by_text("No puedo determinar").wait_for()
        assert page.locator("main > button:enabled").count() == 4
        for msg in ("Menos de media hora", "Sin límite de tiempo", "Me quedo con la segunda"):
            page.locator("form input").fill(msg)
            page.locator("form input").press("Enter")
            page.locator("form input:enabled").wait_for()
        page.get_by_text("No encontré opciones").wait_for()
        assert page.locator("article small").inner_text().endswith("#1105854")
        assert page.locator("article ol li").count()
        page.get_by_text("Traza del turno 5").click()
        page.locator("details[open]").get_by_text("Historial #1 · MCP").first.wait_for()
        verify_trace(export_trace(page), image=False)
        page.route("**/image", lambda route: route.fulfill(status=422))
        page.get_by_text("Generar imagen").click()
        page.get_by_text("Imagen no disponible").wait_for()
        assert page.locator("article ol li").count()
        page.route("**/translate", lambda route: route.fulfill(status=422))
        page.get_by_text("Traducir receta").click()
        page.get_by_text("Conservamos la receta").wait_for()
        assert page.locator("article section").is_visible()
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        last = export_trace(page)[-1]
        assert last["unknownCharges"] == 2 and last["actions"][-1]["status"] == "failed"
        check_neighbors(page, "Recetas similares")
        page.reload()
        page.get_by_text("Menos de media hora", exact=True).click()
        page.get_by_text("¿Cuál de las dos").click()
        page.get_by_text("empatan con 20 min" if full else "la segunda tarda menos", exact=False).wait_for()
        page.locator("main > button:enabled").nth(1).click()
        page.get_by_text("RecipeNLG · #461648" if full else "RecipeNLG · #1892466").wait_for()
        page.locator("article").get_by_text("Total según la fuente · 20 min" if full else "Total según la fuente · 10 min").wait_for()
        print(width, "Compared reported totals")
        check_accounting(page)
        check_memory(page, browser)
        page.reload()
        page.locator("form input").fill("Sopa italiana de pollo en menos de 30 minutos")
        page.locator("form input").press("Enter")
        page.get_by_text("Sin límite de tiempo").click()
        page.locator("form input:enabled").wait_for()
        if full:
            page.get_by_text("Búsqueda local · 1 consultas").last.click()
        else:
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
            page.locator("form input").fill("salmón y brócoli")
            page.locator("form input").press("Enter")
            page.get_by_text("Candidatas según").last.wait_for()
            page.locator("main button:enabled").first.click()
            page.get_by_text("RecipeNLG · #1074459" if full else "RecipeNLG · #1684957").wait_for()
            assert len(calls) == 1
            print(page.locator("main small").first.inner_text())
        page.close()
    browser.close()
