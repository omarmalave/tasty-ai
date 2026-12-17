"""Loopback demo. Only user messages cross the session boundary."""
import json
import re
import sqlite3
import unicodedata
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from recipes import INDEX, search


def respond(turns, find):
    italian = low = False
    query = ""
    under = None
    cards = []
    reply = {}
    for raw in turns:
        text = unicodedata.normalize("NFD", raw.lower()).encode("ascii", "ignore").decode()
        position = re.search(r"\b(primera|segunda|tercera|[123])\b", text)
        if "sin limite de tiempo" in text:
            under = None
        elif "media hora" in text or "30 min" in text:
            under = 30
        elif position and "tarda" not in text:
            index = ("primera", "segunda", "tercera").index(position[0]) if not position[0].isdigit() else int(position[0])-1
            if index < len(cards):
                reply = dict(text="Receta original en inglés", recipe=cards[index])
            else:
                reply = dict(text="No hay una opción disponible en esa posición.")
            continue
        elif "tarda" in text or "compar" in text:
            reply = dict(text="Las dos primeras no tienen tiempo total verificado. No puedo determinar cuál es más rápida."
                         if len(cards) >= 2 else "Necesito dos opciones para comparar.")
            continue
        elif re.search(r"\d+\s*(min|hora)|\bsin\b|alerg", text):
            reply = dict(text="No puedo verificar esa restricción en esta versión.")
            continue
        elif any(x in text for x in ("italian", "carbohidrato", "low carb", "pollo", "sopa", "cena")):
            italian |= "italian" in text
            low |= "carbohidrato" in text or "low carb" in text
            if "pollo" in text:
                query = "chicken"
            elif "sopa" in text:
                query = "soup"
        else:
            reply = dict(text="Prueba con cena italiana, pollo o sopa.")
            continue
        cards = [r for r in find(query, italian=italian, low_carb=low, under=under)
                 if not r["conflict"]]
        if cards:
            reply = dict(text="Candidatas según el texto original. Nutrición sin verificar.", cards=cards)
        elif under:
            reply = dict(text="No encontré tiempos verificados menores de 30 minutos. ¿Retiramos ese límite?",
                         reset=True)
        else:
            reply = dict(text="No encontré coincidencias. Inicia otra conversación para cambiar los filtros.")
    return reply


class Handler(BaseHTTPRequestHandler):
    def send(self, content, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path != "/":
            return self.send_error(404)
        self.send(Path(__file__).with_name("chat.html").read_bytes(), "text/html")

    def do_POST(self):
        if self.path != "/chat" or self.headers.get_content_type() != "application/json":
            return self.send_error(400)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 24000:
                raise ValueError
            turns = json.loads(self.rfile.read(n))
            if not isinstance(turns, list) or not 1 <= len(turns) <= 20 or not all(
                    isinstance(t, str) and 0 < len(t) <= 300 for t in turns):
                raise ValueError
        except (ValueError, RecursionError):
            return self.send_error(400)
        with closing(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)) as db:
            reply = respond(turns, lambda q, **kw: search(db, q, **kw))
        self.send(json.dumps(reply).encode(), "application/json")


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8077), Handler).serve_forever()
