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
                for path in ("/", "/chat", "/translate", "/image", "/ingredients", "/agent"):
                    self.assertEqual(request(path, "wrong")[0], 401)
                for path in ("/translate", "/image", "/ingredients", "/agent"):
                    self.assertEqual(request(path)[0], 403)
                self.assertEqual(request("/chat", origin="https://elsewhere.example")[0], 403)
                self.assertEqual(request("/chat", domain="elsewhere.example")[0], 403)
                http.find.assert_not_called()
                self.assertEqual(request("/chat")[0], 200)
                http.find.assert_called_once()
                handler.paid_enabled = True
                for path in ("/translate", "/image", "/ingredients"):
                    self.assertEqual(request(path, "wrong")[0], 401)
                    self.assertEqual(request(path, origin="https://elsewhere.example")[0], 403)
                    self.assertEqual(request(path)[0], 422 if path == "/ingredients" else 400)
            finally:
                http.shutdown()

    def test_opt_in(self):
        handler = configure("demo.onrender.com", secrets.token_hex(), enable_ai=True)
        self.assertTrue(handler.paid_enabled)

    def test_usage(self):
        from io import BytesIO
        from unittest.mock import patch
        import intent
        with patch("intent.key", return_value="test"), patch("intent.urlopen") as fetch:
            for usage in (None, "0", False, -1, 23.91, 25):
                fetch.return_value = BytesIO(json.dumps({"data": {"usage": usage}}).encode())
                with self.assertRaises(ValueError):
                    intent.check_usage(10)
            fetch.return_value = BytesIO(b'{"data":{"usage":23.91}}')
            intent.check_usage(1)
            fetch.side_effect = TimeoutError()
            send = Mock()
            with self.assertRaises(TimeoutError):
                intent.lookup("pollo", send=send)
            send.assert_not_called()


class StartupTests(unittest.TestCase):
    def test_port_bound_before_mcp_and_released_on_failure(self):
        from socket import create_connection
        from unittest.mock import patch
        from chat import application

        servers = []

        def bind(*args):
            servers.append(HTTPServer(*args))
            return servers[0]

        def unavailable():
            with create_connection(servers[0].server_address, timeout=1):
                raise RuntimeError("MCP unavailable")

        with patch("chat.HTTPServer", bind), patch("recipe_tools.connect", unavailable):
            with self.assertRaisesRegex(RuntimeError, "MCP unavailable"):
                with application(0):
                    self.fail("Application became ready without MCP")
        self.assertEqual(servers[0].fileno(), -1)
