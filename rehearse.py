"""Capture a browser session against the development sample. Use --image for one paid illustration."""
import argparse
import json
import sqlite3
import subprocess
import threading
from contextlib import closing
from pathlib import Path
from tempfile import mkdtemp

from playwright.sync_api import sync_playwright

from chat import application
from recipes import INDEX

MESSAGES = (
    "Quiero una cena italiana baja en carbohidratos",
    "¿Cuál de las dos primeras tarda menos?",
    "Tengo menos de media hora, ¿hay algo más rápido?",
    "Sin límite de tiempo",
    "Me quedo con la segunda",
)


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


def drive(page, output, image, record=False):
    def capture(index):
        if record:
            page.screenshot(path=output / f"frame-{index}.png", caret="hide")

    capture(0)
    page.set_default_timeout(10000)
    field = page.locator("form input")
    cards = page.locator("main > button:enabled")
    for index, message in enumerate(MESSAGES):
        field.fill(message)
        with page.expect_response("**/chat") as pending:
            field.press("Enter")
        assert pending.value.ok
        page.locator("form input:enabled").wait_for()
        if index in (0, 3):
            assert len(pending.value.json()["cards"]) == 3
            second = cards.nth(1).inner_text().split(". ", 1)[1]
        elif index == 1:
            page.get_by_text("No puedo determinar").wait_for()
        elif index == 2:
            assert "cards" not in pending.value.json()
            page.get_by_text("Sin límite de tiempo", exact=True).wait_for()
        capture(index + 1)
    article = page.locator("article")
    assert article.locator("h2").inner_text() == second
    assert article.locator("small").inner_text().endswith("#1105854")
    with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
        title, ingredients, steps = db.execute(
            "SELECT title,ingredients,directions FROM recipes WHERE id=1105854").fetchone()
    assert second == title
    assert article.locator("ul li").all_text_contents() == json.loads(ingredients)
    assert article.locator("ol li").all_text_contents() == json.loads(steps)
    if image:
        page.get_by_text("Generar imagen").click()
        page.get_by_text("Imagen generada por IA").wait_for(timeout=80000)
        photo = article.locator("img")
        assert photo.evaluate("img => img.naturalWidth > 0")
        photo.screenshot(path=output / "dish.png")
    with page.expect_download() as event:
        page.locator("#export").click()
    raw = event.value.path().read_text()
    assert not any(part in raw for part in (*MESSAGES, title, "base64", "API_KEY"))
    turns = json.loads(raw)
    verify_trace(turns, image)
    (output / "trace.json").write_text(raw)
    print(output, "source=1105854", "ms=", [t["ms"] for t in turns],
          "tokens=", turns[-1]["tokens"], "USD=", turns[-1]["usd"])


    if record:
        page.reload()
        page.get_by_text("Menos de media hora", exact=True).click()
        page.get_by_text("¿Cuál de las dos").wait_for()
        capture(6)
        page.get_by_text("¿Cuál de las dos").click()
        page.get_by_text("la segunda tarda menos").wait_for()
        capture(7)
        field.fill("Me quedo con la segunda")
        field.press("Enter")
        article.get_by_text("RecipeNLG · #1892466").wait_for()
        article.get_by_text("Total según la fuente · 10 min").wait_for()
        capture(8)
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-framerate", "1/5", "-i", "frame-%d.png",
            "-vf", "fps=24", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", "walkthrough.mp4",
        ], cwd=output, check=True)


def rehearse(image, record=False):
    output = Path(mkdtemp(prefix="rehearsal-", dir="outputs"))
    with application(0) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = p.chromium.launch(executable_path="/usr/bin/chromium")
            page = browser.new_page(viewport={"width": 1280, "height": 850})
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            drive(page, output, image, record)
            browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--image", action="store_true")
    mode.add_argument("--record", action="store_true")
    args = parser.parse_args()
    rehearse(args.image, args.record)
