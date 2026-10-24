def normalize(name):
    return name.strip().lower().replace("-", "_").replace(" ", "_")


def target_class(cfg, source, raw):
    return cfg["merge"].get(source + "/" + raw, normalize(raw))


def class_index(names):
    classes = sorted(set(names))
    return classes, {name: i for i, name in enumerate(classes)}
