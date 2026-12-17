"""Loopback demo. Only user messages cross the session boundary."""
import json
import re
import sqlite3
import time
import unicodedata
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from intent import lookup
from recipes import INDEX, search


def review_candidates(find, query, **filters):
    trace = []
    for depth in (3, 24):
        start = time.perf_counter()
        hits = find(query, limit=depth, **filters)
        eligible = [hit for hit in hits if not hit["conflict"] and
                    ("soup" not in query or re.search(r"\bsoup\b", hit["title"], re.I))]
        trace.append(dict(depth=depth, found=len(hits), accepted=len(eligible),
                          ms=round((time.perf_counter() - start) * 1000, 2)))
        if len(eligible) >= 3 or len(hits) < depth:
            break
    return eligible[:3], trace


def respond(turns, find):
    italian = low = False
    terms = set()
    under = None
    cards = []
    reply = {}
    for raw in turns:
        text = unicodedata.normalize("NFD", raw.lower()).encode("ascii", "ignore").decode()
        ingredients = re.fullmatch(r"ingredients: ([a-z]{2,30}(?: [a-z]{2,30}){0,5})", text)
        position = re.search(r"\b(primera|segunda|tercera|[123])\b", text)
        reset = text.strip(" .!?") == "sin limite de tiempo"
        timed = "media hora" in text or bool(re.search(r"\b30\s*min", text))
        if not reset and re.search(r"\b(?!30\s*min)\d+\s*(min|hora)|\bsin\b|alerg", text):
            reply = dict(text="No puedo verificar esa restricción en esta versión.")
            cards = []
            continue
        if ingredients:
            terms.update(ingredients[1].split())
        elif reset:
            under = None
        elif timed:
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
        elif not any(x in text for x in ("italian", "carbohidrato", "low carb", "pollo", "sopa", "cena")):
            reply = dict(text="Prueba con cena italiana, pollo o sopa.")
            continue
        italian |= "italian" in text
        low |= "carbohidrato" in text or "low carb" in text
        if "pollo" in text:
            terms.add("chicken")
        if "sopa" in text:
            terms.add("soup")
        cards, trace = review_candidates(find, " ".join(sorted(terms)), italian=italian,
                                         low_carb=low, under=under)
        if cards:
            reply = dict(text="Candidatas según el texto original. Nutrición sin verificar.", cards=cards)
        elif under:
            reply = dict(text="No encontré tiempos verificados menores de 30 minutos. ¿Retiramos ese límite?",
                         reset=True)
        else:
            reply = dict(text="No encontré coincidencias. Inicia otra conversación para cambiar los filtros.")
        reply["trace"] = trace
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
        if self.path not in ("/chat", "/ingredients") or self.headers.get_content_type() != "application/json":
            return self.send_error(400)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 24000:
                raise ValueError
            turns = json.loads(self.rfile.read(n))
            if self.path == "/ingredients":
                if self.headers.get("Host") != self.server.server_address[0] + ":" + str(self.server.server_port):
                    return self.send_error(403)
                try:
                    result = lookup(turns)
                except (OSError, ValueError, TypeError, LookupError, sqlite3.Error):
                    return self.send_error(422)
                return self.send(json.dumps(result).encode(), "application/json")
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
