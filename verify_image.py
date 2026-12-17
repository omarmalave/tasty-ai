"""Check one synthetic dish in Chromium. Only --live makes a paid request."""
import argparse
import json
import threading
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import sync_playwright

import chat


def verify(live):
    fixture = dict(id=42, title="Chicken soup", ingredients=["2 cups water", "1 chicken breast"],
                   directions=["Boil for 20 minutes."], conflict=False, ner=["chicken", "carrots", "onion"])
    cached = Path("outputs/image-smoke.json")
    provider = nullcontext() if live else patch.object(chat, "illustrate", return_value=json.loads(cached.read_text()))
    with chat.HTTPServer(("127.0.0.1", 0), chat.Handler) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = p.chromium.launch(executable_path="/usr/bin/chromium")
        try:
            with patch.object(server, "find", return_value=[fixture], create=True), provider:
                page = browser.new_page(viewport={"width": 390, "height": 850})
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                page.get_by_text("Pollo", exact=True).click()
                page.get_by_text("1. Chicken soup").click()
                with page.expect_response("**/image", timeout=75000) as pending:
                    page.get_by_text("Generar imagen").click()
                response = pending.value
                assert response.ok
                if live:
                    cached.write_text(json.dumps(response.json()))
                page.get_by_text("Imagen generada por IA").wait_for()
                image = page.locator("article img")
                assert image.evaluate("i => i.naturalWidth > 0")
                image.screenshot(path="outputs/image-preview.png")
                with page.expect_download() as event:
                    page.locator("#export").click()
                data = event.value.path().read_text()
                assert "base64" not in data and "Chicken soup" not in data
                turn = json.loads(data)[-1]
                assert turn["actions"][-1]["kind"] == "image"
                assert turn["usd"] == response.json()["usd"] > 0
                print("Live" if live else "Cached", turn["usd"])
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    verify(parser.parse_args().live)
