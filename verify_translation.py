"""Explicit paid smoke test with a synthetic record and no dataset transmission."""
import json
import threading
from unittest.mock import patch

from playwright.sync_api import sync_playwright

import chat


def verify():
    fixture = dict(id=42, title="Chicken soup", ingredients=["2 cups water", "1 chicken breast"],
                   directions=["Boil for 20 minutes."], conflict=False)
    with chat.HTTPServer(("127.0.0.1", 0), chat.Handler) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = p.chromium.launch(executable_path="/usr/bin/chromium")
        try:
            with patch.object(server, "find", return_value=[fixture], create=True):
                page = browser.new_page()
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                page.get_by_text("Pollo", exact=True).click()
                page.get_by_text("1. Chicken soup").click()
                page.get_by_text("Enviar esta receta").click()
                page.get_by_text("Traducción automática").wait_for(timeout=22000)
                assert "pollo" in page.locator("article h2").first.inner_text().lower()
                assert "20" in page.locator("article ol").first.inner_text()
                page.get_by_text("Ver original").click()
                assert page.get_by_text("Boil for 20 minutes.").is_visible()
                with page.expect_download() as event:
                    page.locator("#export").click()
                data = event.value.path().read_text()
                assert "Chicken soup" not in data and "pechuga" not in data
                search, selection = json.loads(data)
                assert search["tokens"] == 0 and selection["unknownCharges"] == 0
                action = selection["actions"][-1]
                assert action["kind"] == "translate" and action["spans"][0]["replay"]
                assert selection["tokens"] == action["provider"]["tokens"] > 0
                assert selection["usd"] == action["provider"]["usd"] > 0
                print(page.locator("[role=status]").inner_text())
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    verify()
