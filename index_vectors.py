"""Upload the packed full catalog to Qdrant. Only source ordinals and vectors leave this machine."""
import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np

from semantic import PACKED, packed
from vector_store import DIM, collection, connect

SIZE = 2_231_142
BATCH = 1024


def request(client, method, path, **kwargs):
    for attempt in range(7):
        try:
            response = client.request(method, path, **kwargs)
            if response.status_code != 429 and response.status_code < 500:
                response.raise_for_status()
                return response.json()["result"]
        except httpx.TransportError:
            if attempt == 6:
                raise
        time.sleep(2**attempt)
    raise RuntimeError("Qdrant unavailable or rate limited")


def upload(config):
    if not packed() or PACKED.stat().st_size != SIZE * DIM:
        raise ValueError("Build the full catalog and packed vectors first")
    data = np.memmap(PACKED, dtype=np.int8, mode="r", shape=(SIZE, DIM))
    name = collection(PACKED)
    path = "/collections/" + name
    with connect(config["QDRANT_URL"], config["QDRANT_INDEX_KEY"], 60) as client:
        if client.get(path).status_code == 404:
            request(client, "PUT", path, json=dict(
                vectors=dict(size=DIM, distance="Dot", datatype="float16", on_disk=True),
                hnsw_config=dict(m=0, on_disk=True)))
        info = request(client, "GET", path)
        params = info["config"]["params"]["vectors"]
        if (params["size"], params["distance"], params["datatype"]) != (DIM, "Dot", "float16"):
            raise ValueError("Incompatible collection")

        def send(start):
            end = min(start+BATCH, SIZE)
            ids = list(range(start+1, end+1))
            if info["points_count"]:
                rows = request(client, "POST", path+"/points", json=dict(
                    ids=ids, with_payload=False, with_vector=False))
                if len(rows) == len(ids):
                    return end
            batch = dict(ids=ids, vectors=data[start:end].tolist())
            request(client, "PUT", path+"/points?wait=true", json=dict(batch=batch))
            return end

        with ThreadPoolExecutor(max_workers=4) as pool:
            for n, end in enumerate(pool.map(send, range(0, SIZE, BATCH))):
                if n % 50 == 0 or end == SIZE:
                    print(name, end, flush=True)
        count = request(client, "POST", path+"/points/count", json={"exact": True})["count"]
        if count != SIZE:
            raise ValueError("Point count mismatch")
        print("Verified", count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    upload(json.loads(parser.parse_args().config.read_text()))
