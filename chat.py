"""Loopback demo. Only user messages cross the session boundary."""
import json
import re
import sqlite3
import time
import unicodedata
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from dish import illustrate
from intent import lookup, localize_recipe, localize_titles


def eligible_dish(hit, query):
    if hit["conflict"]:
        return False
    if "soup" not in query.split():
        return True
    title = hit["title"].lower()
    if not re.search(r"\bsoup\b", title):
        return False
    if re.search(r"\bsoup[ -]+(bowls?|dip|servers?|mix|base)\b|\bwith\b.*\bsoup\b", title):
        return False
    return not any(re.search(r"\belephant\b", item, re.I) for item in hit.get("ingredients", []))


def review_candidates(find, query, **filters):
    trace = []
    for depth in (3, 24):
        start = time.perf_counter()
        hits = find(query, limit=depth, **filters)
        eligible = [hit for hit in hits if eligible_dish(hit, query)]
        trace.append(dict(depth=depth, found=len(hits), accepted=len(eligible),
                          ms=round((time.perf_counter() - start) * 1000, 2)))
        engine = getattr(find, "engine", None)
        if engine in ("sqlite", "qdrant", "local"):
            trace[-1]["engine"] = engine
        if len(eligible) >= 3 or len(hits) < depth:
            break
    return eligible[:3], trace


def normalize(raw):
    return unicodedata.normalize("NFD", raw.lower()).encode("ascii", "ignore").decode()


def language(raw, fallback="es"):
    text = normalize(raw)
    if text.startswith("ingredients-en:"):
        return "en"
    if text.startswith("ingredients") or re.search(
            r"\b(hola|quiero|busco|cena|pollo|sopa|italiana|baja|con|y|para|recetas?|tengo|comida|soy|prefiero|dame|gustaria|minutos|vegetariana|vegetariano)\b", text):
        return "es"
    english = r"\b(i|want|please|with|and|italian|low|dinner|chicken|soup|recipes?|under|show|give|salmon|broccoli|beef|hello|lunch|breakfast|meal|meals|can|looking|vegetarian|minutes|suggest|would|something)\b"
    return "en" if re.search(english, text) else fallback


ORDINALS = {"primera": 0, "first": 0, "1": 0, "segunda": 1, "second": 1,
            "2": 1, "tercera": 2, "third": 2, "3": 2}


PRESET = re.compile(r"preset:(es|en):([01]):([01]):(0|[1-9][0-9]{0,2}|1000):((?:[a-z]{2,30}(?: [a-z]{2,30}){0,5})?)")


def respond(turns, find, spans=None):
    lang = language(turns[0])

    def say(es, en, **data):
        return dict(language=lang, text=es if lang == "es" else en, **data)

    italian = low = False
    terms = set()
    under = None
    cards = []
    selected = None
    for number, raw in enumerate(turns, 1):
        text = normalize(raw)
        preset = PRESET.fullmatch(raw)
        if text.startswith("preset:") and (number != 1 or not preset):
            raise ValueError("Invalid saved search")
        similar = text.strip(" .!?") in ("recetas similares", "similar recipes")
        ingredients = re.fullmatch(r"ingredients(?:-en|-es)?: ([a-z]{2,30}(?: [a-z]{2,30}){0,5})", text)
        position = re.search(r"\b(" + "|".join(ORDINALS) + r")\b", text)
        reset = text.strip(" .!?") in ("sin limite de tiempo", "remove time limit")
        timed = re.search(r"media hora|half an hour|\b30\s*min", text)
        unsupported = r"\b(?!30\s*min)\d+\s*(min|hora|hour)|\b(sin|without|no|exclude)\b|alerg|allerg"
        if not preset and not reset and re.search(unsupported, text):
            reply = say("No puedo verificar esa restricción en esta versión.",
                        "I cannot verify that restriction yet.")
            cards = []
            selected = None
            continue
        if preset:
            lang, cuisine, diet, minutes, keywords = preset.groups()
            italian, low = cuisine == "1", diet == "1"
            under = int(minutes) or None
            terms.update(keywords.split())
        elif similar:
            if selected is None:
                reply = say("Elige una receta primero.", "Select a recipe first.")
                continue
        elif ingredients:
            terms.update(ingredients[1].split())
        elif reset:
            under = None
        elif timed:
            under = 30
        elif re.search(r"tarda|compar|faster|quickest|fastest|quicker|less time", text):
            if len(cards) < 2:
                reply = say("Necesito dos opciones para comparar.", "I need two options to compare.")
            else:
                first, second = (item.get("total_minutes") for item in cards[:2])
                if first is None and second is None:
                    reply = say("Las dos primeras no tienen tiempo total verificado. No puedo determinar cuál es más rápida.",
                                "Neither of the first two has a verified total time. I cannot tell which is faster.")
                elif first is None or second is None:
                    known = 1 if first is not None else 2
                    minutes = first if first is not None else second
                    reply = say(f"La opción {known} indica {minutes} min. Falta el otro total para comparar.",
                                f"Option {known} reports {minutes} min. I need both totals to compare.")
                elif first == second:
                    reply = say(f"Según la fuente, empatan con {first} min.",
                                f"Both sources report {first} min. It is a tie.")
                else:
                    winner = "primera" if first < second else "segunda"
                    choice = "first" if first < second else "second"
                    reply = say(f"Según la fuente, la {winner} tarda menos. La primera indica {first} min y la segunda {second} min.",
                                f"The {choice} is faster according to the sources. The first reports {first} min and the second {second} min.")
                if any(item.get("estimated") for item in cards[:2]) and first and second:
                    faster = "empatan" if first == second else ("la primera es más rápida" if first < second else "la segunda es más rápida")
                    english = "a tie" if first == second else ("first is faster" if first < second else "second is faster")
                    reply = say(f"Con los tiempos estimados, {faster}. Primera: {first} min. Segunda: {second} min.",
                                f"Estimated comparison: {english}. First: {first} min. Second: {second} min.")
                reply["cards"] = cards
            continue
        elif position:
            index = ORDINALS[position[0]]
            if index < len(cards):
                selected = cards[index]["id"]
                reply = say("Receta original en inglés", "Original recipe", recipe=cards[index])
            else:
                selected = None
                reply = say("No hay una opción disponible en esa posición.", "That option is unavailable.")
            continue
        elif not re.search(r"italian|carbohidrato|low[- ]carb|pollo|chicken|sopa|soup|cena|dinner", text):
            reply = say("Prueba con cena italiana, pollo o sopa.", "Try Italian dinner, chicken or soup.")
            continue
        if not ingredients and not preset:
            italian |= "italian" in text
            low |= bool(re.search(r"carbohidrato|low[- ]carb", text))
            if re.search(r"pollo|chicken", text):
                terms.add("chicken")
            if re.search(r"sopa|soup", text):
                terms.add("soup")
        ranking = {"seed": selected} if similar else {}
        selected = None
        cards, trace = review_candidates(find, " ".join(sorted(terms)), italian=italian,
                                         low_carb=low, under=under, **ranking)
        if spans is not None:
            spans.extend(dict(a, turn=number, replay=number < len(turns)) for a in trace)
        if cards:
            reply = say("Candidatas según el texto original. Nutrición sin verificar.",
                        "Matches based on recipe text. Nutrition is unverified.", cards=cards)
        elif under:
            reply = say("No encontré opciones con ese límite de tiempo. ¿Lo quitamos?",
                        "No matches within that time limit. Remove the limit?", reset=True)
        else:
            reply = say("No encontré coincidencias. Inicia otra conversación para cambiar los filtros.",
                        "No matches. Start a new chat to change filters.")
        if len(terms) <= 6 and (terms or italian or low or under):
            reply["preset"] = f"preset:{lang}:{int(italian)}:{int(low)}:{under or 0}:{' '.join(sorted(terms))}"
        reply["trace"] = trace
    return reply


class RetrievalError(Exception):
    pass


@contextmanager
def application(port=8077, *, host="127.0.0.1", handler=None):
    from recipe_tools import connect
    with HTTPServer((host, port), handler or Handler) as http, connect() as call:
        def find(query, **filters):
            try:
                result = call(query=query, estimates=getattr(handler, "agent_enabled", False), **filters)
            except Exception as error:
                raise RetrievalError from error
            if result.isError or not result.structuredContent:
                raise RetrievalError("Recipe tool failed")
            find.engine = result.structuredContent.get("engine")
            return result.structuredContent["recipes"]

        http.find = find
        yield http


def present(reply):
    """Keep original recipe text server-side until localization is complete."""
    spanish = reply["language"] == "es"
    calls = reply.setdefault("calls", [])
    if "cards" in reply:
        cards = reply["cards"]
        titles = [c["title"] for c in cards]
        if spanish:
            titles, usage = localize_titles(titles)
            calls.append(dict(role="titles", decision="es", **usage))
        reply["cards"] = [dict(id=c["id"], title=t, total_minutes=c.get("total_minutes"),
                               estimated=bool(c.get("estimated"))) for c, t in zip(cards, titles, strict=True)]
        preset = PRESET.fullmatch(reply.get("preset", ""))
        if reply.get("trace"):
            if preset and preset[4] != "0":
                reply["text"] = ("Estas opciones encajan en tu tiempo. Los tiempos estimados incluyen la preparación."
                                 if spanish else "These fit your time limit. Estimates include preparation.")
            else:
                reply["text"] = "Te propongo estas opciones." if spanish else "Here are some ideas."
        if preset and "vegetarian" in preset[5].split():
            reply["text"] += (" Clasificación vegetariana estimada según los ingredientes." if spanish
                              else " Vegetarian classification is inferred from ingredients.")
        if preset and preset[3] == "1":
            reply["text"] += (" La clasificación por carbohidratos es orientativa." if spanish
                              else " Carb classification is approximate.")
    if spanish and "recipe" in reply:
        source = reply["recipe"]
        result = localize_recipe(source)
        reply["recipe"] = dict(result["recipe"], total_minutes=source.get("total_minutes"),
                               estimated=bool(source.get("estimated")))
        reply["text"] = "Receta en español"
        calls.append(dict(role="translation", decision="es",
                          **{k: result[k] for k in ("model", "tokens", "usd", "ms")}))


class Handler(BaseHTTPRequestHandler):
    paid_enabled = True
    agent_enabled = False

    def valid_host(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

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
        page = Path(__file__).with_name("chat.html").read_bytes()
        if self.agent_enabled:
            page = page.replace(b'data-agent="no"', b'data-agent="yes"')
        if not self.paid_enabled:
            page = page.replace(b'data-paid="yes"', b'data-paid="no"')
        self.send(page, "text/html")

    def do_POST(self):
        if self.path not in ("/chat", "/ingredients", "/translate", "/image", "/agent") or self.headers.get_content_type() != "application/json":
            return self.send_error(400)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 24000:
                raise ValueError
            turns = json.loads(self.rfile.read(n))
            if not self.valid_host():
                return self.send_error(403)
            recall = self.path == "/chat" and isinstance(turns, dict)
            related = recall and turns.get("related") is True
            if recall or self.path in ("/translate", "/image"):
                if not isinstance(turns, dict) or type(turns.get("id")) is not int:
                    raise ValueError
                expected_id = turns["id"]
                turns = turns.get("turns")
            if self.path == "/ingredients":
                try:
                    result = lookup(turns)
                    result['language'] = language(turns)
                except (OSError, ValueError, TypeError, LookupError, sqlite3.Error):
                    return self.send_error(422)
                return self.send(json.dumps(result).encode(), "application/json")
            if not isinstance(turns, list) or not 1 <= len(turns) <= 20 or not all(
                    isinstance(t, str) and 0 < len(t) <= 300 for t in turns):
                raise ValueError
        except (ValueError, RecursionError):
            return self.send_error(400)
        start = time.perf_counter()
        spans = []
        try:
            if self.path == "/agent":
                if not self.agent_enabled:
                    return self.send_error(403)
                from agents import run
                reply = run(turns, self.server.find)
                spans = reply.pop("spans")
                from preferences import suggestion
                if preference := suggestion(turns[-1], reply["language"]):
                    reply["preferenceSuggestion"] = preference
            else:
                reply = respond(turns, self.server.find, spans)
        except ValueError:
            return self.send_error(400)
        except RetrievalError:
            return self.send_error(503, "Recipe search unavailable")
        if recall and reply.get("recipe", {}).get("id") != expected_id:
            return self.send_error(409)
        if related:
            if len(turns) >= 19:
                return self.send_error(400)
            try:
                reply = respond([*turns, "similar recipes"], self.server.find, spans)
            except RetrievalError:
                return self.send_error(503)
        if self.agent_enabled and self.path in ("/chat", "/agent"):
            try:
                present(reply)
            except (OSError, ValueError, TypeError, LookupError, sqlite3.Error):
                return self.send_error(422)
        if self.path in ("/image", "/translate") or (self.path == "/chat" and "recipe" in reply):
            for span in spans:
                span["replay"] = True
        interaction = dict(turn=len(turns), spans=spans,
                           ms=round((time.perf_counter() - start) * 1000, 2))
        if self.path in ("/translate", "/image"):
            if reply.get("recipe", {}).get("id") != expected_id:
                return self.send_error(400)
            if self.path == "/translate" and reply["language"] != "es":
                return self.send_error(400)
            try:
                action = illustrate if self.path == "/image" else localize_recipe
                reply = action(reply["recipe"])
            except (OSError, ValueError, TypeError, LookupError, sqlite3.Error):
                return self.send_error(422)
        elif "recipe" in reply:
            from semantic import available
            reply["similar"] = available()
        reply["interaction"] = interaction
        self.send(json.dumps(reply).encode(), "application/json")


if __name__ == "__main__":
    with application() as http:
        http.serve_forever()
