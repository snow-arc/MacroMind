import json
import re

REF = re.compile(r'"#/components/schemas/([^"]+)"')


def _kinds(schema):
    return set(re.findall(r'"(?:type|\$ref)": "([^"]+)"', json.dumps(schema)))


def _inputs(doc):
    bodies = [method.get("requestBody", {}) for methods in
              doc["paths"].values() for method in methods.values()]
    shapes, left = doc["components"]["schemas"], REF.findall(
        json.dumps(bodies))
    found = set()
    while left:
        name = left.pop()
        if name not in found:
            found.add(name)
            left += REF.findall(json.dumps(shapes[name]))
    return found


def _fields(name, old, new, asked):
    now = new.get("properties", {})
    for field, was in old.get("properties", {}).items():
        if field not in now:
            yield "%s.%s is gone" % (name, field)
        elif not _kinds(was) <= _kinds(now[field]):
            yield "%s.%s has another type" % (name, field)
    if asked:
        for field in sorted(set(new.get("required", []))
                            - set(old.get("required", []))):
            yield "%s.%s must be sent now" % (name, field)


def lost(old, new):
    for path, methods in old["paths"].items():
        for method in methods:
            if method not in new["paths"].get(path, {}):
                yield "%s %s is gone" % (method.upper(), path)
    shapes, asked = new["components"]["schemas"], _inputs(new)
    for name, was in old["components"]["schemas"].items():
        if name not in shapes:
            yield "%s is gone" % name
        else:
            yield from _fields(name, was, shapes[name], name in asked)
