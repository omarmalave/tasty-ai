"""Build private indexes without putting the source CSV in the deploy artifact."""
import hashlib
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import catalog
import recipes
import semantic
from profile_recipes import REVISION, SHA


def prepare(source):
    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected RecipeNLG snapshot")
    catalog.build(source, recipes.INDEX)
    semantic.build()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        source = Path(folder) / "RecipeNLG.csv"
        url = f"https://huggingface.co/datasets/Mahimas/recipenlg/resolve/{REVISION}/RecipeNLG.csv"
        with urlopen(url, timeout=120) as response, source.open("wb") as output:
            shutil.copyfileobj(response, output)
        prepare(source)
