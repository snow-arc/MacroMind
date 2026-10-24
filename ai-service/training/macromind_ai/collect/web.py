import hashlib
import io
import os
from concurrent.futures import ThreadPoolExecutor

import requests
from ddgs import DDGS
from PIL import Image

HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                         "AppleWebKit/537.36 Chrome/140.0 Safari/537.36"}


def search_urls(queries, per_query):
    urls = []
    for query in queries:
        try:
            hits = DDGS().images(query, max_results=per_query)
        except Exception:
            continue
        urls += [hit["image"] for hit in hits if hit.get("image")]
    return list(dict.fromkeys(urls))


def _fetch(job):
    url, min_side = job
    try:
        res = requests.get(url, headers=HEADERS, timeout=15)
        image = Image.open(io.BytesIO(res.content)).convert("RGB")
    except Exception:
        return None
    return image if min(image.size) >= min_side else None


def collect_class(cls, queries, folder, spec):
    os.makedirs(folder, exist_ok=True)
    saved = len(os.listdir(folder))
    if saved >= spec["per_class"]:
        return saved
    seen = set()
    jobs = [(url, spec["min_side"])
            for url in search_urls(queries, spec["per_query"])]
    with ThreadPoolExecutor(spec["workers"]) as pool:
        for image in pool.map(_fetch, jobs):
            if image is None or saved >= spec["per_class"]:
                continue
            key = hashlib.md5(image.resize((16, 16)).tobytes()).hexdigest()
            if key not in seen:
                seen.add(key)
                image.save(os.path.join(folder, "%s_%04d.jpg" % (cls, saved)),
                           quality=92)
                saved += 1
    return saved
