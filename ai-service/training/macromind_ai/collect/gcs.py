import json
import os
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://storage.googleapis.com/storage/v1/b/%s/o?%s"
MEDIA = "https://storage.googleapis.com/%s/%s"


def list_objects(bucket, prefix):
    names = []
    token = None
    while True:
        query = {"prefix": prefix, "maxResults": 1000,
                 "fields": "items(name),nextPageToken"}
        if token:
            query["pageToken"] = token
        url = API % (bucket, urllib.parse.urlencode(query))
        with urllib.request.urlopen(url, timeout=60) as res:
            page = json.load(res)
        names += [item["name"] for item in page.get("items", [])]
        token = page.get("nextPageToken")
        if not token:
            return names


def _download(job):
    url, path = job
    if os.path.exists(path):
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    urllib.request.urlretrieve(url, path + ".part")
    os.replace(path + ".part", path)
    return 1


def mirror(bucket, names, root, workers):
    jobs = [(MEDIA % (bucket, urllib.parse.quote(name)),
             os.path.join(root, name)) for name in names]
    with ThreadPoolExecutor(workers) as pool:
        return sum(pool.map(_download, jobs))
