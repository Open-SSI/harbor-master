"""Command-line entry point for the MLIP Arena Cu2 workflow variant."""

import argparse
from pathlib import Path

from .adapter import Adapter


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--task-ids", nargs="+")
    args = parser.parse_args()
    Adapter(**vars(args)).run()


if __name__ == "__main__":
    main()
