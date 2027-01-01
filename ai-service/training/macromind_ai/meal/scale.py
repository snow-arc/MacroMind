from torch import nn


def prepare(x, spec, stats=None):
    x = nn.functional.normalize(x.float(), dim=1)
    if stats is None:
        stats = (x.mean(dim=0), x.std(dim=0, unbiased=False) + 1e-6)
    x = ((x - stats[0]) / stats[1]).clamp(-spec["clip"], spec["clip"])
    return x * (spec["energy"] / x.shape[1]) ** 0.5, stats
