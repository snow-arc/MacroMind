from macromind_ai.weighed import (acetada, cafeteria, china, ecust, flavoria,
                                  italy, lab, omni, phone, web)
from macromind_ai.weighed.guard import refuse_kitchen

READERS = {
    "lab": lab.read,
    "cafeteria": cafeteria.read,
    "phone": phone.read,
    "china": china.read,
    "italy": italy.read,
    "ecust": ecust.read,
    "acetada": acetada.read,
    "omni": omni.read,
    "flavoria": flavoria.read,
    "web": web.read,
}


def reader(name):
    refuse_kitchen(name)
    if name not in READERS:
        raise SystemExit("unknown kitchen %r" % name)
    return READERS[name]
