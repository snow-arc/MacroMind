import os
import zipfile

import requests


def download(url, folder):
    path = os.path.join(folder, url.rsplit("/", 1)[-1])
    if os.path.exists(path):
        return path
    os.makedirs(folder, exist_ok=True)
    with requests.get(url, stream=True, timeout=60) as res:
        res.raise_for_status()
        with open(path + ".part", "wb") as fh:
            for chunk in res.iter_content(1 << 20):
                fh.write(chunk)
    os.replace(path + ".part", path)
    return path


def extract(path):
    target = path[:-len(".zip")]
    if not os.path.isdir(target):
        with zipfile.ZipFile(path) as archive:
            archive.extractall(target)
    return target
