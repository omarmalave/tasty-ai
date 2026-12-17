"""Propose supported food preferences from explicit first-person evidence only."""
import re

from chat import normalize

CUISINES = {
    "italiana": "italian", "mexicana": "mexican", "japonesa": "japanese",
    "india": "indian", "tailandesa": "thai", "griega": "greek", "coreana": "korean",
    "francesa": "french", "china": "chinese", "espanola": "spanish",
    "vietnamita": "vietnamese", "mediterranea": "mediterranean",
}
FOODS = {
    "pollo": "chicken", "salmon": "salmon", "brocoli": "broccoli", "tofu": "tofu",
    "pasta": "pasta", "quinoa": "quinoa", "aguacate": "avocado", "espinaca": "spinach",
}
DIETS = {
    "vegetarian": "vegetarian", "vegetariano": "vegetarian", "vegetariana": "vegetarian",
    "low carb": "low", "low-carb": "low", "baja en carbohidratos": "low",
    "bajo en carbohidratos": "low",
}
# A complete clause prevents "I prefer vegetarian meals tonight" from becoming a profile.
BOUNDARY = re.compile(
    r"[.!;]+|,?\s+(?:y|pero|and|but)\s+(?=hoy |quiero |busco |tonight |today |i |prefiero |me gusta |me encanta |soy |i'm )"
    r"|,\s*(?=hoy |quiero |busco |tonight |today |i |prefiero |me gusta |me encanta |soy |i'm )"
)
DIET = re.compile(
    r"(?:(?:yo )?(?:soy|prefiero|suelo comer|sigo|me gusta|me encanta) "
    r"(?:(?:una |la )?(?:dieta|comida|cocina) |comer )?"
    r"|(?:i am|i'm|i prefer|i love|i like|i follow|i usually eat) (?:a )?)"
    r"(.+?)(?: food| diet| meals)?"
)
CUISINE = re.compile(
    r"(?:(?:yo )?(?:prefiero|me gusta|me encanta|amo) (?:la )?(?:comida|cocina|gastronomia) "
    r"|mi (?:comida|cocina) favorita es (?:la )?|my favou?rite cuisine is )([a-z]+)"
    r"|(?:i prefer|i love|i like) ([a-z]+) (?:food|cuisine|meals)"
)


FAVORITE = re.compile(
    r"(?:(?:me encanta|me gusta|prefiero) (?:el |la )?|mi ingrediente favorito es (?:el |la )?"
    r"|i (?:love|like|prefer) |my favou?rite ingredient is )([a-z]+)"
)


def suggestion(message, language):
    if any(mark in message for mark in '“”«»"'):
        return None
    text = " ".join(normalize(message.replace("’", "'")).split())
    if re.search(r"\b(?:alerg\w*|allerg\w*|no|not|never|nunca|sin|without|don't|dont)\b", text):
        return None
    tags = set()
    for clause in BOUNDARY.split(text):
        clause = clause.strip()
        if match := DIET.fullmatch(clause):
            if tag := DIETS.get(match[1]):
                tags.add(tag)
        if match := FAVORITE.fullmatch(clause):
            food = FOODS.get(match[1], match[1])
            if food in FOODS.values():
                tags.add(food)
        if match := CUISINE.fullmatch(clause):
            value = match[1] or match[2]
            if value in CUISINES:
                tags.add(CUISINES[value])
            elif value in CUISINES.values():
                tags.add(value)
    if not tags or len(tags & set(CUISINES.values())) > 1:
        return None
    if len(tags & set(FOODS.values())) > 1 or ("vegetarian" in tags and tags & {"chicken", "salmon"}):
        return None
    terms = " ".join(sorted(tags - {"italian", "low"}))
    return f"preset:{language}:{int('italian' in tags)}:{int('low' in tags)}:0:{terms}"
