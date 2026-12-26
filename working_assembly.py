"""Build the linked 6810 assembly books and READMEs from current CAD exports."""
import argparse
from collections import Counter
import csv
from oomp_labels import digest_for, printed_codes
import json
import shutil

import fitz
from PIL import Image

import sys
from working_book_render import meshes
from working_mechanism import ROOT, records
from working_oomp_populate import HARDWARE, REPO, assembly_steps, printed_pieces
from working_printed_pieces import book_part, digest, publish

TOOLS = ROOT/"components/pan_tilt_book"
sys.path.insert(0, str(TOOLS.parent))
from pan_tilt_book import assembly_booklet, assembly_viewer


def verify_book(output, manifest):
    """Every printed code is clickable on Parts and its first-use panel."""
    html = (output/"assembly_instructions.html").read_text(encoding="utf8")
    slides = json.loads(html.split('<script id="viewer-data" type="application/json">',1)[1].split('</script>',1)[0])
    if slides["start"] != "page-01" or slides["slides"][2]["kind"] != "parts":
        raise ValueError("Viewer must open at the cover with Parts on page three")
    with fitz.open(output/"assembly_instructions.pdf") as pdf:
        for pos, (page, slide) in enumerate(zip(pdf, slides["slides"], strict=True), 1):
            links = [item["uri"] for item in page.get_links() if "uri" in item]
            if links != [item["url"] for item in slide["links"]]:
                raise ValueError(f"Viewer link mismatch on page {pos}")
            expected = Counter()
            if pos == 3:
                expected.update(p["short_url"] for p in manifest["parts"].values())
            for number in slide["steps"]:
                items = manifest["steps"][number-1]["loose_parts"]
                expected.update(manifest["parts"][key]["short_url"] for key in items)
            for part in manifest["parts"].values():
                occurrences = expected[part["short_url"]]
                if links.count(part["identity_source"]) < (2 if pos == 3 else 1)*occurrences:
                    raise ValueError(f"Missing direct link for {part['name']} on page {pos}")
            if expected != Counter(url for url in links if url.startswith("https://oom.lt/a/")):
                raise ValueError(f"Missing or unexpected component links on page {pos}")
    path = output/"validation.json"
    report = json.loads(path.read_bytes())
    report.update(piece_links_checked=len(manifest["printed_keys"]), pdf_html_links_match=True,
                  redirect_check="Separate deployment check required")
    path.write_text(json.dumps(report, indent=2), encoding="utf8")


def compose(folder, data, rows, **kwargs):
    reuse = kwargs.get('reuse_book', False)
    output = folder/"assembly"
    raw = output/"render/raw"
    steps = assembly_steps(data)
    counts = Counter()
    for step in steps:
        counts.update(step["loose_parts"])
    parts = {}
    for row in rows:
        role = row["role"]
        if counts.pop(role) != 1 or role in parts:
            raise ValueError(role)
        parts[role] = book_part(row, REPO)
        if not reuse:
            shutil.copyfile(folder/row["folder"]/"3dpr.png", raw/f"part_{role}.png")
    printed = list(parts)
    for role, quantity in counts.items():
        label, repo, identity = HARDWARE[role]
        md5 = digest_for(identity)
        alpha, phrase = printed_codes(dict(md5=md5))
        parts[role] = dict(key=role, id=identity, name=label, quantity=quantity,
                           md5=md5, links=dict(a=f"https://oom.lt/a/{alpha}", bip=f"https://oom.lt/bip/{phrase}"),
                           md5_6_alpha=alpha, short_url=f"https://oom.lt/a/{alpha}",
                           short_label=f"oom.lt/a/{alpha}",
                           identity_source=f"https://github.com/oomlout/oomp_{repo}_version_5/tree/main/parts/{identity}")
    length = data["plate_width"]
    if data.get("bend_offset"):
        title="6810 offset joint / 5 x 5 / 90 degrees"
        note="Print both plates. Bed 1 has the right saddle. Bed 2 has the left. Point the curved reliefs inward."
        mount="Keep the load flat against the spacer. Release the lock and check a full turn with the load clear of the bench."
    elif data.get("bend"):
        title="6810 T joint / 5 x 5 / 90 degrees"
        note="Build two identical 5 x 5 locks. Print both plates for the T, including one saddle on each."
        mount="Bolt the saddles to the lower corners. Centre the upright and bolt its lower corners through the cheeks."
    elif data.get("rail_row"):
        title="6810 pan / 5 x 6 / 2020 extrusion"
        note=f'Centre the 20 mm extrusion slot {data["rail_row"]:g} mm from the bearing axis on the indexed face.'
        mount="Use fasteners matched to the extrusion slot. Check one full turn with the lock released."
    elif data["oobb_type"] == "pan":
        title = f"6810 pan / {data['width']} x {data['height']}"
        note = "The five M6 channel nuts shown fit a twin tilt. Use just the horizontal pair for a single tilt."
        mount = "Attach the tilt through the spacer before fitting the pan wheel. Use one M6 x 25 hex bolt per channel nut."
    else:
        single = data.get("single")
        title = (f"6810 single tilt / 5 x 5 x {length}" if single else
                 f"6810 twin tilt / {data['width']} x 5 x {length}")
        note = "The optional pan is a separate print. Remove its wheel and hold its channel nuts by their flats."
        points = "the two holes 15 mm either side of centre" if single else "all five holes in the base recess"
        mount = f"To mount on the pan, fit extra M6 x 25 hex bolts from above through {points}. Refit the pan wheel."
    book = dict(cover_title=title, cover_subtitle="OOBB / 10 degree indexing / 50 x 65 x 7 mm bearing",
                logo_svg="source_file/assembly/oomlout-logo.svg", logo_symbol_subpaths=3,
                project_url=REPO, project_name=folder.name, details_title="Print and assembly",
                details=[f"Print all {len(rows)} pieces once. Select a picture or name in the parts list to open its files.",
                         "Use M3 x 20 screws on the two guide posts. The yellow lock must slide freely. The opposite hub screw is M3 x 16.",
                         "CSK means countersunk. Use fully threaded M6 hex bolts with 10 mm flats and 4 mm heads.",
                         note, mount, "AI-generated drawings and instructions. Check fit and travel before applying a load."],
                summary_title="Printed pieces", hardware_title="Bearings and hardware",
                summary_step=True, summary_view="book_cover", signature_pages=4,
                viewer_layout="a4-landscape-four-step", viewer_start="page-01")
    dependencies = [ROOT/"config/part_details"/folder.name/"working.yaml", ROOT/"working_populate.py",
                    folder/"working.yaml", folder/"3dpr.stl", folder/"pieces.json", ROOT/book["logo_svg"],
                    ROOT/"working_assembly.py", ROOT/"working_book_render.py",
                    ROOT/"working_oomp_populate.py", ROOT/"working_printed_pieces.py",
                    ROOT/"oomp_labels.py", ROOT/"bip_39_wordlist.txt",
                    ROOT/"components/render_printed_pieces.py"]
    if data.get("bend_offset"):
        fit=json.loads((folder/"checks.json").read_bytes())
        book.update(step_notes=True, details_title="Build the two hubs, then join them",
                    cover_subtitle=f'OOBB / Two 6810 bearings / {data["bend_offset"]:g} mm offset / 10 degree indexing',
                    summary_title_text="Check both axes",
                    summary_example="payload",
                    summary_notes=[
                        "Hold one wheel still while testing the other axis. Loosen the wheel just enough to lift the yellow clip. Rotate, let the bumps seat in the next pair of dimples and tighten by hand.",
                        f'The upper face sits {fit["payload_to_base_edge_mm"]:g} mm past the base edge. A flat plate clears the two front bolt heads by {fit["payload_to_joint_mm"]:g} mm. Check that both heads sit fully in their pockets.',
                        f'The released clip has only {fit["released_lock_to_payload_mm"]:g} mm of nominal space behind the plate. Remove burrs, check for rubbing and leave room under the base for the plate to swing.',
                        "Optional 3 × 11 plate, 6 mm thick. Recess two M6 × 25 heads by 2 mm. Use the two holes 15 mm either side of centre. Fit the extra nuts in the rear channel before installing the upper wheel."])
        # The example is a reference load, outside the joint inventory.
        dependencies.extend([folder/"payload.png",folder/"checks.json"])
    dependencies.extend(folder/(step["key"]+".scad") for step in steps)
    dependencies.extend(folder/r["folder"]/"3dpr.stl" for r in rows)
    dependencies.extend(sorted(p for p in TOOLS.iterdir() if p.is_file()))
    hashes = {p.relative_to(ROOT).as_posix(): digest(p) for p in dependencies}
    manifest = dict(style=json.loads((TOOLS/"style.json").read_bytes()), parts=parts,
                    printed_keys=printed, steps=steps, configuration_title=title, book=book,
                    physical_item_count=sum(p["quantity"] for p in parts.values()),
                    source_hashes=hashes, source_sha256=digest(folder/"3dpr.stl"))
    if reuse:
        previous = json.loads((output / "assembly_manifest.json").read_bytes())
        validation = json.loads((output / "validation.json").read_bytes())
        if validation["pdf_sha256"] != digest(output / "assembly_instructions.pdf"):
            raise ValueError(f"Changed PDF for {folder.name}")
        for key, value in manifest.items():
            if key != "source_hashes" and previous.get(key) != value:
                raise ValueError(f"Rebuild {folder.name} before changing {key}")
        for name, sha in previous["source_hashes"].items():
            if name in ("working_populate.py", "working_assembly.py", "working_oomp_populate.py",
                        "working_printed_pieces.py", "components/pan_tilt_book/assembly_viewer.py",
                        "components/pan_tilt_book/assembly_viewer.html"):
                continue
            if hashes.get(name) != sha:
                raise ValueError(f"Rebuild after changing {name}")
        previous["source_hashes"] = hashes
        manifest = previous
        (output / "assembly_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    else:
        assembly_booklet.publish(output=output, data=manifest)
        assembly_booklet.review_outputs(output=output, data=manifest)
    with (output/"parts.csv").open("w", newline="", encoding="utf8") as stream:
        keys = ("name", "quantity", "id", "md5", "md5_6_alpha", "short_url", "identity_source")
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(keys + ("bip", "md5_link", "oomp"))
        for part in parts.values():
            writer.writerow([part.get(k, "") for k in keys] +
                            [part.get("links", {}).get(k, "") for k in ("bip", "md5", "oomp")])
    assembly_viewer.publish(output=output, data=manifest)
    verify_book(output, manifest)
    if reuse:
        return
    with Image.open(folder/"assembled.png" if (folder/"assembled.png").exists() else raw/"book_cover.png") as image:
        image.thumbnail((280, 210), Image.Resampling.LANCZOS)
        image.save(output/"thumbnail.png")
    thumbs = output/"thumbnails"
    thumbs.mkdir(exist_ok=True)
    for step in steps:
        name = step["key"]+".png"
        with Image.open(output/"cards"/name) as image:
            image.thumbnail((480,480), Image.Resampling.LANCZOS)
            image.save(thumbs/name)


def main(**kwargs):
    for folder, data in records(**kwargs):
        specs = printed_pieces(data)
        if data.get("printed_pieces", specs) != specs:
            raise ValueError(f"Refresh populate and working_oomp before publishing {folder}")
        rows = publish(folder, specs, **kwargs)
        meshes(folder, data, **kwargs)
        compose(folder, data, rows)
        print(f"{folder.name}: {len(rows)} linked pieces", flush=True)
    import working_readme
    working_readme.main(**kwargs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", default="")
    main(**vars(parser.parse_args()))
