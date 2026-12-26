"""Read the pan, tilt and right-angle mechanism definitions in publication order."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent


def definitions(**kwargs):
    directory = Path(kwargs.get("definitions", ROOT / "config/part_details"))
    designs = []
    for path in directory.glob("*/working.yaml"):
        design = yaml.safe_load(path.read_bytes())
        if path.parent.name != design["id"]:
            raise ValueError(f"Definition ID does not match {path}")
        pieces = design["pieces"]
        if sorted(p["index"] for p in pieces) != list(range(1, len(pieces) + 1)):
            raise ValueError(f"Duplicate or missing print number in {path}")
        if len({p["role"] for p in pieces}) != len(pieces):
            raise ValueError(f"Duplicate role in {path}")
        designs.append(design)
    if not designs or len({d["order"] for d in designs}) != len(designs):
        raise ValueError("Expected 6810 designs with distinct catalogue positions")
    return sorted(designs, key=lambda design: design["order"])


def main(**kwargs):
    from working_oomp_populate import main as populate
    return populate(**kwargs)


if __name__ == "__main__":
    main()
