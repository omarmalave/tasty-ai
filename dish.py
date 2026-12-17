"""Generate an optional food photo from culinary tags, never raw conversation text."""
import base64
import json
import re
from urllib.request import Request, urlopen

from intent import LEDGER, key, metered

MODEL = "black-forest-labs/flux.2-klein-4b"
API = "https://openrouter.ai/api/v1"
FOODS = set("""beef rolls roll ups stew soup chicken pork turkey sausage fish salmon tuna shrimp
pasta lasagna pizza casserole rice noodles bread cake pie cookies muffins pudding ice cream
salad sandwich burger curry tacos potato potatoes beans egg eggs bacon cheese tomato tomatoes
onion garlic spinach broccoli mushroom mushrooms pepper peppers zucchini carrot carrots lemon
chocolate vanilla strawberry apple banana grilled baked roasted fried steamed creamy italian
meatballs meatloaf steak seafood lentils squash corn chili pancakes waffles cheese mozzarella
parmesan basil parsley ham butter cabbage dumplings wings ribs barbecue lamb tofu
avocado cauliflower lettuce cucumber yogurt oats oatmeal cinnamon berries""".split())


def prompt_for(recipe):
    def tags(text):
        return list(dict.fromkeys(w for w in re.findall("[a-z]+", text.lower()) if w in FOODS))
    dish = tags(recipe["title"])
    ingredients = tags(" ".join(recipe["ner"]))
    if not dish or len(set(dish + ingredients)) < 2:
        raise ValueError("Insufficient dish evidence")
    return ("Editorial food photograph of one finished dish, natural window light, "
            "three-quarter view, ceramic plate or bowl, no people or text. Dish: "
            + " ".join(dish[:8]) + ". Ingredients: " + ", ".join(ingredients[:10]))


def generate(prompt):
    with urlopen(f"{API}/models/{MODEL}/endpoints", timeout=8) as response:
        endpoints = json.load(response)["data"]["endpoints"]
    prices = next((e["pricing"] for e in endpoints if e["tag"] == "black-forest-labs" and e["status"] == 0), {})
    if not 0 < float(prices.get("image_output", 0)) <= .000004 or any(
            float(prices.get(k, 0)) for k in ("prompt", "completion", "image", "request")):
        raise ValueError("Unexpected image pricing")
    body = dict(model=MODEL, modalities=["image"], provider=dict(only=["black-forest-labs"], allow_fallbacks=False),
                messages=[dict(role="user", content=prompt)], image_config=dict(aspect_ratio="1:1", image_size="1K"))
    request = Request(f"{API}/chat/completions", json.dumps(body).encode(),
                      {"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    with urlopen(request, timeout=60) as response:
        data = json.loads(response.read(12000000))
    image = data["choices"][0]["message"]["images"][0]["image_url"]["url"]
    return image, data["usage"]["total_tokens"], data["usage"]["cost"]


def illustrate(recipe, path=LEDGER, send=generate):
    image, trace = metered(prompt_for(recipe), path, send, cents=10, model=MODEL)
    match = re.fullmatch(r"data:image/(png|jpeg|webp);base64,([A-Za-z0-9+/=]+)", image)
    if not match or not base64.b64decode(match[2], validate=True):
        raise ValueError("Invalid image")
    return dict(id=recipe["id"], image=image, **trace)
