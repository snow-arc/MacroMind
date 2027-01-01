from macromind_ai.feedback.calibration import read_weights
from macromind_ai.meal.fit import fit_meal
from macromind_ai.meal.model import save_meal
from macromind_ai.meal.more import with_more
from macromind_ai.meal.rows import weighed_rows
from macromind_ai.runtime import setup_device


def train_meal(cfg):
    spec = cfg["meal"]
    rows = with_more(cfg, weighed_rows(cfg))
    model = fit_meal(rows, spec, setup_device(cfg))
    return save_meal(spec["model"], model, spec["backbone"],
                     len(read_weights(cfg)))
