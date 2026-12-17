"""Reviewed timing evidence for the pinned snapshot and conservative preparation rules."""
import json
import math
import re

# Estimated elapsed prep and remaining cooking/rest time, allowing parallel work.
# Never overwrite a declared total. Values are planning estimates, not safety targets.
REVIEWED = {
    1006237: (20, 110), 1105854: (20, 45), 1132235: (25, 20), 1134989: (20, 20),
    1173274: (10, 480), 1227395: (10, 30), 1237551: (20, 40), 1244413: (25, 40),
    1658027: (10, 600), 1719471: (25, 60), 1999067: (10, 30),
    181810: (15, 25), 513727: (15, 35), 549510: (15, 0), 699148: (10, 10),
    772616: (15, 10), 1011232: (15, 10), 250716: (5, 25),
    233971: (15, 10), 1795124: (10, 0),
}
# Ingredient-reviewed dishes without a starchy base or added sugar.
LOWER_CARB = {549510, 699148, 233971, 1795124, 1011232, 513727}
ITALIAN_STYLE = {772616, 699148, 233971, 1795124}
# Prefer complete main dishes, then salads. Suppress malformed measurements.
INCOMPLETE = {1707992, 1917182, 1699086, 2066572, 592901, 174735, 169275}
WAIT = re.compile(r"\b(?:min\w*|hours?|hrs?|days?|overnight|chill\w*|refrigerat\w*|"
                  r"rest|stand|wait|cool|soak\w*|marinat\w*|freeze|thaw|reserve|set aside)\b", re.I)
HEAT = re.compile(r"\b(?:boil|heat|grill|bake|cook|fry|simmer|saute|steam|roast|melt|"
                  r"broil|microwave|oven|brown|toast|poach|blanch|sear)\w*\b", re.I)
ASSEMBLE = re.compile(r"\b(?:mix|whisk|combine|stir|toss|arrange|layer|drizzle|blend)\b", re.I)


def estimate(title, ingredients, steps):
    text = " ".join(steps)
    if not steps or not 2 <= len(ingredients) <= 12 or len(text) > 550:
        return None
    if WAIT.search(text) or HEAT.search(text) or not ASSEMBLE.search(text):
        return None
    if not re.search(r"\b(?:salad|slaw|sandwich|wrap|salsa|smoothie|dip)\b", title, re.I):
        return None
    if re.search(r"\b(?:raw|chicken|fish|steak|pork|shrimp|turkey|beef|egg|pasta|rice|"
                 r"bacon|potatoes|cooked|fried|dried beans)\b", " ".join(ingredients), re.I):
        return None
    prep = 5 + 1.5 * len(ingredients) + 1.5 * len(steps)
    return 5 * math.ceil(prep / 5)


def enrich(db):
    db.execute("""CREATE TABLE timing(id INTEGER PRIMARY KEY, minutes INTEGER, estimated INTEGER,
                cuisine INTEGER, diet INTEGER, priority INTEGER)""")
    rows = db.execute("SELECT id,title,ingredients,directions,italian,low_carb,total_minutes FROM recipes")
    for i, title, ingredients, steps, italian, low, reported in rows:
        if i in INCOMPLETE:
            continue
        minutes = reported
        if minutes is None:
            minutes = sum(REVIEWED[i]) if i in REVIEWED else estimate(
                title, json.loads(ingredients), json.loads(steps))
        priority = 0 if i in REVIEWED else 1 if reported else 2
        if i == 549510:
            priority = 1
        db.execute("INSERT INTO timing VALUES (?,?,?,?,?,?)",
                   (i, minutes, reported is None and minutes is not None,
                    italian or i in ITALIAN_STYLE, low or i in LOWER_CARB, priority))
