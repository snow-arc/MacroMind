import argparse
import os

from macromind_ai.assistant.foods import name_index
from macromind_ai.assistant.known import read_config
from macromind_ai.assistant.learn_intent import (fit_intents, read_phrases,
                                                 save_intents)
from macromind_ai.config import CONFIG_DIR, DEFAULT_CONFIG, load_config
from macromind_ai.data.names import load_names


def train(cfg):
    spec = cfg["assistant"]
    tags = read_config(spec["tags"], "tags")
    index = name_index(load_names(cfg),
                       {k: v["aliases"] for k, v in tags.items()},
                       read_config(spec["aliases"], "aliases"))
    texts, intents = read_phrases(os.path.join(CONFIG_DIR, spec["phrases"]))
    kinds, weight = fit_intents(texts, intents, index, spec["intent"])
    return len(texts), save_intents(spec["intents"], kinds, weight)


def main():
    parser = argparse.ArgumentParser(description="train the assistant")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    count, path = train(load_config(parser.parse_args().config))
    print(f"learned from {count} sentences, saved {path}")


if __name__ == "__main__":
    main()
