"""Refresh pan and tilt guides from verified books and matching mechanism inputs."""
import argparse
import json

import yaml

from working_assembly import compose
from working_mechanism import ROOT, records
from working_oomp_populate import build_oomp_id, mechanisms, printed_pieces
import working_readme


def main(**kwargs):
    selected = kwargs.get("filter", "")
    designs = {build_oomp_id(dict(r)): r for r in mechanisms(filter=selected)}
    if not designs:
        raise ValueError("No matching definition")
    for folder, data in records(filter=selected):
        source = ROOT / "parts_source" / folder.name / "working.yaml"
        if data != yaml.safe_load(source.read_bytes())["oobb_details"]:
            raise ValueError(f"Refresh the OOMP record for {folder.name}")
        recipe = designs[folder.name]
        if any(data.get(k) != value for k, value in recipe.items()) or data["printed_pieces"] != printed_pieces(recipe):
            raise ValueError(f"Definition changed for {folder.name}. Run action_make_all.py")
        rows = json.loads((folder / "pieces.json").read_bytes())
        compose(folder, data, rows, reuse_book=True)
        print("Checked", folder.name, flush=True)
    working_readme.main(filter=selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", default="")
    main(**vars(parser.parse_args()))
    import working_showcase
    working_showcase.main()
