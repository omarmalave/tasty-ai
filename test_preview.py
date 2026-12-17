import base64
import json
import secrets
import threading
import unittest
from http.client import HTTPConnection
from http.server import HTTPServer
from unittest.mock import Mock

from preview import configure


class PreviewTests(unittest.TestCase):
    def test_invalid_config(self):
        for host, password in [("", secrets.token_hex()), ("bad/host", secrets.token_hex()),
                               ("demo.onrender.com", ""), ("demo.onrender.com", "short")]:
            with self.assertRaises(ValueError):
                configure(host, password)

    def test_access(self):
        secret = secrets.token_hex()
        host = "demo.onrender.com"
        handler = configure(host, secret)
        with HTTPServer(("127.0.0.1", 0), handler) as http:
            http.find = Mock(return_value=[])
            threading.Thread(target=http.serve_forever, daemon=True).start()
            try:
                def request(path, password=secret, origin="https://" + host, domain=host):
                    conn = HTTPConnection("127.0.0.1", http.server_port, timeout=3)
                    auth = base64.b64encode(f"demo:{password}".encode()).decode()
                    headers = {"Authorization": "Basic " + auth, "Host": domain, "Origin": origin,
                               "Content-Type": "application/json"}
                    conn.request("GET" if path in ("/", "/health") else "POST", path,
                                 json.dumps(["pollo"]), headers)
                    response = conn.getresponse()
                    body = response.read()
                    conn.close()
                    return response.status, body

                self.assertEqual(request("/health", "")[0], 200)
                for path in ("/", "/chat", "/translate", "/image", "/ingredients"):
                    self.assertEqual(request(path, "wrong")[0], 401)
                for path in ("/translate", "/image", "/ingredients"):
                    self.assertEqual(request(path)[0], 403)
                self.assertEqual(request("/chat", origin="https://elsewhere.example")[0], 403)
                self.assertEqual(request("/chat", domain="elsewhere.example")[0], 403)
                http.find.assert_not_called()
                self.assertEqual(request("/chat")[0], 200)
                http.find.assert_called_once()
            finally:
                http.shutdown()
