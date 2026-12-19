"""Content-derived meal tags and planning estimates for both catalog builds."""
import json
import math
import re

WAIT = re.compile(r"\b(?:min(?:ute)?s?|hours?|hrs?|days?|overnight|chill\w*|refrigerat\w*|"
                  r"rest|stand|wait|cool|soak\w*|marinat\w*|freeze|thaw|reserve|set aside)\b", re.I)
HEAT = re.compile(r"\b(?:boil|heat|grill|bake|cook|fry|simmer|saute|steam|roast|melt|"
                  r"broil|microwave|oven|brown|toast|poach|blanch|sear)\w*\b", re.I)
ASSEMBLE = re.compile(r"\b(?:mix|whisk|combine|stir|toss|arrange|layer|drizzle|blend)\b", re.I)
ASSEMBLY = re.compile(r"\b(?:salad|slaw|sandwich|wrap|salsa|smoothie|dip|caprese|sunomono)\b", re.I)
ITALIAN = re.compile(r"\b(?:caprese|scampi|piccata|cacciatore|saltimbocca|frittata|carpaccio)\b", re.I)
PRODUCE = re.compile(r"\b(?:tomatoes|tomato|cucumber|lettuce|spinach|zucchini|arugula|kale|avocado)s?\b", re.I)
STARCH = re.compile(r"\b(?:honey|syrup|flour|bread\w*|rice|pasta|macaroni|spaghetti|orzo|noodles?|"
                    r"potato\w*|corn\w*|beans?|lentils?|croutons?|fruit|raisins?|apples?|quinoa|tortillas?|"
                    r"penne|linguine|couscous|tortellini|vermicelli|rotini|ravioli|sugar\w*)\b", re.I)
MALFORMED = re.compile(r"^(?:\d+ )?(?:12|13|14|23|34) (?:cups?|tea\w*|table\w*)\b", re.I)
SALAD = re.compile(r"\b(?:salad|slaw|caprese|sunomono)\b", re.I)
SLOW = re.compile(r"\bcook on (?:low|high) (?:for )?(\d+)(?:\s*(?:-|to)\s*(\d+))?\s*hours?\b", re.I)
BAKE = re.compile(r"\bbake\b(?: at \d{3}°?F?)?[, ]+(?:covered,? )?(?:for )?(\d+)(?:\s*(?:-|to)\s*(\d+))?\s*minutes?\b", re.I)


def estimate(title, ingredients, steps):
    if not steps or not 2 <= len(ingredients) <= 12:
        return None
    text = " ".join(steps)
    if len(text) > 550 or not text.strip():
        return None
    if ASSEMBLY.search(title):
        if WAIT.search(text) or HEAT.search(text) or not ASSEMBLE.search(text):
            return None
        food = re.sub(r'\brice (?:wine )?vinegar\b', 'vinegar', ' '.join(ingredients), flags=re.I)
        if re.search(r"\b(?:raw|chicken|fish|steak|pork|shrimp|turkey|beef|egg|pasta|rice|"
                     r"bacon|potatoes|cooked|fried|dried beans)\b", food, re.I):
            return None
        prep = 5 + len(ingredients) + len(steps)
        if len(text) >= 170:
            prep += 5
        return 5 * math.ceil(prep / 5)
    if "hour" in text.lower() and (slow := SLOW.search(text)):
        if not re.search(r"\b(?:slow cooker|crock[ -]?pot)\b", text, re.I):
            return None
        remaining = re.sub(r"\bslow cooker\b", "", text[:slow.start()] + text[slow.end():], flags=re.I)
        if len(steps) <= 4 and not WAIT.search(remaining) and not HEAT.search(remaining):
            hours = int(slow[2] or slow[1])
            if 1 <= int(slow[1]) <= hours <= 12:
                return hours * 60 + 5 * math.ceil((5 + len(ingredients)) / 5)
    if "bake" in text.lower() and (match := BAKE.search(text)):
        remaining = text[:match.start()] + text[match.end():]
        remaining = re.sub(r"\bpreheat (?:the )?oven\b|\bdo not freeze\b", "", remaining, flags=re.I)
        if WAIT.search(remaining) or HEAT.search(remaining):
            return None
        bake = int(match[2] or match[1])
        if 5 <= int(match[1]) <= bake <= 120 and "per side" not in text.lower():
            return bake + 5 * math.ceil((5 + len(ingredients) + len(steps)) / 5)


def attributes(title, ingredients, steps, italian, low, reported):
    if not ingredients or not steps or any(MALFORMED.match(x) for x in ingredients):
        return None
    minutes = reported if reported is not None else estimate(title, ingredients, steps)
    if not low and SALAD.search(title):
        food = ' '.join(ingredients)
        low = bool(PRODUCE.search(food) and not STARCH.search(food + ' ' + title))
    priority = 0 if reported is not None else 1 if minutes is not None else 2
    return (minutes, reported is None and minutes is not None,
            italian or bool(ITALIAN.search(title)), low, priority)


def enrich(db):
    db.execute("""CREATE TABLE timing(id INTEGER PRIMARY KEY, minutes INTEGER, estimated INTEGER,
                cuisine INTEGER, diet INTEGER, priority INTEGER)""")
    rows = db.execute("SELECT id,title,ingredients,directions,italian,low_carb,total_minutes FROM recipes")
    for i, title, ingredients, steps, italian, low, reported in rows:
        values = attributes(title, json.loads(ingredients), json.loads(steps), italian, low, reported)
        if values:
            db.execute("INSERT INTO timing VALUES (?,?,?,?,?,?)", (i, *values))
