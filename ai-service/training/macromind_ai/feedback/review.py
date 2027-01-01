import csv
import os
import re
import time
import uuid

QUEUE_NAME = re.compile(r"[0-9a-f]{32}\.jpg")
QUEUE_FIELDS = ["time", "file", "label", "predicted", "confidence"]


def _log(spec):
    return os.path.join(spec["queue"], "queue.csv")


def queue_item(spec, image, record):
    os.makedirs(spec["queue"], exist_ok=True)
    name = uuid.uuid4().hex + ".jpg"
    image.save(os.path.join(spec["queue"], name), "JPEG", quality=92)
    new = not os.path.exists(_log(spec))
    with open(_log(spec), "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=QUEUE_FIELDS)
        if new:
            writer.writeheader()
        writer.writerow(dict(record, file=name,
                             time=time.strftime("%Y-%m-%d %H:%M")))
    return name


def read_queue(spec):
    if not os.path.exists(_log(spec)):
        return []
    with open(_log(spec), newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return [row for row in rows
            if os.path.exists(os.path.join(spec["queue"], row["file"]))]


def reject_item(spec, name):
    os.makedirs(spec["rejected"], exist_ok=True)
    os.replace(os.path.join(spec["queue"], name),
               os.path.join(spec["rejected"], name))
