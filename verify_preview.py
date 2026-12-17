"""Exercise a local TLS stand-in with a throwaway password and certificate."""
import secrets
import ssl
import subprocess
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from chat import application
from preview import configure


def verify():
    host = "tastyai-check.onrender.com"
    password = secrets.token_hex(32)
    with TemporaryDirectory() as folder, application(0, handler=configure(host, password)) as server:
        key = Path(folder) / "key.pem"
        cert = Path(folder) / "cert.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", f"/CN={host}", "-keyout", key, "-out", cert],
                       check=True, stderr=subprocess.DEVNULL)
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(cert, key)
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                mapping = f"MAP {host} 127.0.0.1:{server.server_port}, MAP * ~NOTFOUND"
                browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=[
                    "--no-proxy-server", "--host-resolver-rules=" + mapping])
                for width in (390, 1280):
                    page = browser.new_page(ignore_https_errors=True, viewport={"width": width, "height": 850},
                                            http_credentials={"username": "demo", "password": password})
                    page.set_default_timeout(6000)
                    page.goto("https://" + host)
                    assert not page.locator("input[type=checkbox]").count()
                    page.get_by_text("Cena italiana", exact=False).click()
                    page.get_by_text("2. Low Carb Italian Beef").click()
                    page.get_by_text("RecipeNLG · #1105854").wait_for()
                    assert not page.locator("article button").filter(has_text="Generar imagen").count()
                    page.get_by_text("Recetas similares", exact=True).click()
                    page.get_by_text("1. Linda", exact=False).wait_for()
                    print(width, "Authenticated selection and semantic retrieval passed")
                    page.close()
                browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    verify()
