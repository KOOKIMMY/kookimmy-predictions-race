"""Sandbox entrypoint for the predicted-predictions-week-01 entry.

Copies the bind-by-receipt file to /output/PREDICTED.json byte-for-byte;
that file is the only thing the sealed scorer reads from the sandbox.
"""

import shutil
from pathlib import Path


def main() -> None:
    target = Path("/output/PREDICTED.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path("/bot/PREDICTED.json"), target)


if __name__ == "__main__":
    main()
