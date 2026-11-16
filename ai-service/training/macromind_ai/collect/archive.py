import os
import subprocess
import zipfile


def download(url, folder, name):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        os.makedirs(folder, exist_ok=True)
        subprocess.run(["curl", "-sSfL", "--retry", "5", "-C", "-",
                        "-o", path + ".part", url], check=True)
        os.replace(path + ".part", path)
    return path


def extract(path):
    target = path[:-len(".zip")]
    if not os.path.isdir(target):
        with zipfile.ZipFile(path) as archive:
            archive.extractall(target)
    return target
