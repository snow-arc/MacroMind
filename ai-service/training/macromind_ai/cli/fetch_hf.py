import argparse

from huggingface_hub import snapshot_download

from macromind_ai.config import DEFAULT_CONFIG, load_config


def main():
    parser = argparse.ArgumentParser(description="download a dataset repo")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    spec = load_config(args.config)["sources"][args.source]
    path = snapshot_download(repo_id=spec["repo"], repo_type="dataset",
                             allow_patterns=spec["patterns"],
                             local_dir=spec["root"],
                             max_workers=spec["workers"])
    print("ready: " + path, flush=True)


if __name__ == "__main__":
    main()
