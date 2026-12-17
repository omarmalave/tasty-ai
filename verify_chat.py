"""Run against python3 chat.py with Playwright and system Chromium."""
import os
from playwright.sync_api import sync_playwright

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
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        print(width, page.locator("article h2").inner_text())
        page.reload()
        page.locator("form input").fill("Sopa italiana de pollo en menos de 30 minutos")
        page.locator("form input").press("Enter")
        page.get_by_text("Sin límite de tiempo").click()
        page.get_by_text("Búsqueda local · 2 consultas").click()
        page.get_by_text("Límite 24").wait_for()
        titles = page.locator("main button:enabled").all_text_contents()[:3]
        assert len(titles) == 3 and all("soup" in title.lower() for title in titles)
        print(width, "Verified bounded retry and three soup titles")
        if width == 1280 and os.getenv("LIVE_INTENT") == "1":
            page.reload()
            page.set_default_timeout(25000)
            page.locator("#ai").check()
            page.locator("form input").fill("salmón y brócoli")
            page.locator("form input").press("Enter")
            page.get_by_text("Búsqueda: salmon broccoli").wait_for()
            page.locator("main button:enabled").first.click()
            page.get_by_text("RecipeNLG · #1684957").wait_for()
            print(page.locator("main small").first.inner_text())
        page.close()
    browser.close()
