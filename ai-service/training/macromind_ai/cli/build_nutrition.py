import argparse
import collections

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.nutrition.table import build_table, save_table


def report(table):
    kinds = collections.Counter(entry["kind"] for entry in table.values())
    print("dishes with nutrition: %d  (%s)" % (len(table), ", ".join(
        "%s %d" % item for item in sorted(kinds.items()))))
    for name in ("pizza", "falafel", "mansaf", "musakhan", "caesar_salad",
                 "zarb", "toum", "tabbouleh"):
        if name in table:
            e = table[name]
            kcal = e["per100"]["kcal"] * e["serving_g"] / 100
            print("  %-13s %-6s %5.0f kcal/100g  serving %4dg = %4.0f kcal"
                  % (name, e["kind"], e["per100"]["kcal"], e["serving_g"],
                     kcal))


def main():
    parser = argparse.ArgumentParser(description="build nutrition table")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    table = build_table(cfg)
    report(table)
    print("saved to " + save_table(cfg, table))


if __name__ == "__main__":
    main()
