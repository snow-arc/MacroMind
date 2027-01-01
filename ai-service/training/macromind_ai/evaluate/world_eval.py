import numpy as np

from macromind_ai.data.folds import make_folds, phash_groups
from macromind_ai.data.manifest import load_phashes
from macromind_ai.train.eyes import fit_head
from macromind_ai.train.head import predict_head

HELD_OUT = ["test", "feedback"]


def jordanian_folds(cfg, world):
    rows = np.nonzero(world["source"] == "jordanian")[0]
    files = [world["files"][i] for i in rows]
    groups = phash_groups(files, load_phashes(cfg),
                          cfg["folds"]["group_phash_distance"])
    folds = make_folds(world["labels"][rows], groups, cfg)
    return [(rows[train], rows[test]) for train, test in folds]


def cross_world(cfg, world):
    count = len(world["classes"])
    public = np.nonzero(world["split"] == "train")[0]
    tests = np.nonzero(np.isin(world["split"], HELD_OUT))[0]
    prob = np.zeros((len(world["labels"]), count), dtype=np.float32)
    for k, (train_j, test_j) in enumerate(jordanian_folds(cfg, world)):
        rows = np.concatenate([public, train_j])
        model = fit_head(world["features"][rows], world["labels"][rows],
                         count, cfg)
        prob[test_j] = predict_head(model, world["features"][test_j], cfg)
        if k == 0:
            prob[tests] = predict_head(model, world["features"][tests],
                                       cfg)
        print("  fold %d of %d done" % (k + 1, cfg["folds"]["k"]),
              flush=True)
    return prob


def subset_rows(world):
    subsets = {}
    tested = np.isin(world["split"], HELD_OUT) | \
        (world["source"] == "jordanian")
    for source in np.unique(world["source"][tested]):
        rows = np.nonzero(tested & (world["source"] == source))[0]
        subsets[source + (" cv" if source == "jordanian" else " test")] = rows
    return subsets
