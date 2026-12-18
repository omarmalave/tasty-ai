"""Password-gated, opt-in review server. Requires a TLS reverse proxy."""
import base64
import hmac
import os
import re

from chat import Handler, application


def configure(host, password, *, enable_ai=False):
    if not re.fullmatch(r"[a-z0-9-]+\.onrender\.com", host):
        raise ValueError("Expected a Render service hostname")
    if not re.fullmatch(r"[!-~]{32,128}", password):
        raise ValueError("A generated preview password is required")
    expected = b"Basic " + base64.b64encode(f"demo:{password}".encode())

    class Preview(Handler):
        paid_enabled = enable_ai
        agent_enabled = enable_ai

        def end_headers(self):
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            super().end_headers()

        def valid_host(self):
            return self.headers.get("Host") == host

        def authorized(self):
            if not self.valid_host():
                self.send_error(403)
                return False
            if hmac.compare_digest(self.headers.get("Authorization", "").encode(), expected):
                return True
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="TastyAI"')
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return False

        def do_GET(self):
            if self.path == "/health":
                return self.send(b"ok", "text/plain")
            if self.authorized():
                super().do_GET()

        def do_POST(self):
            if not self.authorized():
                return
            if self.headers.get("Origin") != "https://" + host:
                return self.send_error(403)
            if self.path != "/chat" and not (self.paid_enabled and self.path in (
                    "/ingredients", "/translate", "/image", "/agent")):
                return self.send_error(403)
            super().do_POST()

    return Preview


if __name__ == "__main__":
    handler = configure(os.getenv("RENDER_EXTERNAL_HOSTNAME", ""), os.getenv("PREVIEW_PASSWORD", ""),
                        enable_ai=bool(os.getenv("OPENROUTER_API_KEY")))
    with application(int(os.getenv("PORT", "10000")), host="0.0.0.0", handler=handler) as http:
        # Probe the pinned index with a rare term to bound cold FTS ranking work.
        if not http.find("ribollita", limit=1):
            raise RuntimeError("Recipe index unavailable")
        http.serve_forever()
