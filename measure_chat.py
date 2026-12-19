"""Paired local Chromium measurements for the five-turn offline demo."""
import importlib.util
import json
import subprocess
import threading
from contextlib import contextmanager
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

import chat

MESSAGES = (
    "Quiero una cena italiana baja en carbohidratos",
    "¿Cuál de las dos primeras tarda menos?",
    "Tengo menos de media hora, ¿hay algo más rápido?",
    "Sin límite de tiempo",
    "Me quedo con la segunda",
)

BASE = "63d3bbc04d28dd560ec0030ee690d336d9855350"
STAGES = ("paint", "search", "compare", "restrict", "reset", "select")


def baseline(folder):
    for name in ("chat.py", "chat.html"):
        (folder / name).write_bytes(subprocess.check_output(["git", "show", f"{BASE}:{name}"]))
    spec = importlib.util.spec_from_file_location("prior_chat", folder / "chat.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@contextmanager
def serve(module):
    with module.application(0) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()


def sample(browser, url, width):
    page = browser.new_page(viewport={"width": width, "height": 850})
    page.set_default_timeout(10000)
    try:
        page.goto(url)
        page.wait_for_function("performance.getEntriesByName('first-contentful-paint').length > 0")
        times = [page.evaluate("performance.getEntriesByName('first-contentful-paint')[0].startTime")]
        field = page.locator("form input")
        for message, expected in zip(MESSAGES, ("1. ", "No puedo determinar", "No encontré",
                                                "1. ", "RecipeNLG · #1105854"), strict=True):
            field.fill(message)
            with page.expect_response("**/chat") as response:
                elapsed = field.evaluate("""input => new Promise(resolve => {
                  const observer = new MutationObserver(() => {
                    if (input.disabled) return
                    observer.disconnect()
                    requestAnimationFrame(() => requestAnimationFrame(() => resolve(performance.now()-start)))
                  })
                  observer.observe(input,{attributes:true,attributeFilter:['disabled']})
                  const start=performance.now()
                  input.form.requestSubmit()
                })""")
            if not response.value.ok:
                raise ValueError("Chat request failed")
            selector = "main > button:enabled" if expected == "1. " else "main"
            if expected not in page.locator(selector).first.inner_text():
                raise ValueError(f"Unexpected turn {len(times)}")
            times.append(elapsed)
        return times
    finally:
        page.close()


def report(samples):
    for stage, before, after in zip(STAGES, *[map(median, zip(*rows)) for rows in samples], strict=True):
        increase = (after / before - 1) * 100
        print(f"{stage:10} {before:6.1f} {after:6.1f} {increase:+6.1f}%",
              "REVIEW" if increase > 20 else "", flush=True)


if __name__ == "__main__":
    with TemporaryDirectory() as temp, serve(baseline(Path(temp))) as old, serve(chat) as new, sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium")
        print("Chromium", browser.version, "median ms before / after", flush=True)
        results = {}
        for width in (390, 1280):
            print(width, flush=True)
            samples = results[width] = [[], []]
            for pair in range(11):
                for i in ((0, 1) if pair % 2 else (1, 0)):
                    row = sample(browser, (old, new)[i], width)
                    if pair:
                        samples[i].append(row)
            report(samples)
        browser.close()
        Path("outputs/chat-timings.json").write_text(json.dumps(results))
