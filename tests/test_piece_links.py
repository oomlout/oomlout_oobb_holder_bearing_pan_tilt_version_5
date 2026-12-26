"""Offline publishing checks. Run after python working_assembly.py."""
import base64
import csv
import json
from collections import Counter
from xml.etree import ElementTree
from zipfile import ZipFile
import re

from PIL import Image
import yaml

from working_mechanism import ROOT, records
from working_oomp_populate import printed_pieces
from working_printed_pieces import digest, links


def test_piece_exports_and_linked_books():
    from working_assembly import verify_book
    total = 0
    urls = set()
    for folder, data in records():
        parent = yaml.safe_load((folder/"working.yaml").read_bytes())
        assert re.fullmatch(r"[0-9a-z]{5}[a-z]", parent["md5_6_alpha"])
        assert len(parent["bip_39_4_word_array"]) == 4
        specs = printed_pieces(data)
        assert specs == data["printed_pieces"]
        assert specs == printed_pieces(dict(data, pieces=data["pieces"][::-1]))
        rows = json.loads((folder/"pieces.json").read_bytes())
        assert len(rows) == len(data["pieces"])
        book = folder/"assembly"
        manifest = json.loads((book/"assembly_manifest.json").read_bytes())
        verify_book(book, manifest)
        for part in manifest["parts"].values():
            assert re.fullmatch(r"https://oom\.lt/a/[0-9a-z]{5}[a-z](?:_[1-9][0-9]*)?", part["short_url"])
            assert re.fullmatch(r"https://oom\.lt/bip/[a-z]+(?:_[a-z]+){3}(?:_[1-9][0-9]*)?", part["links"]["bip"])
        for path, hash_value in manifest["source_hashes"].items():
            assert digest(ROOT/path) == hash_value, path
        with (book/"parts.csv").open(encoding="utf8") as stream:
            inventory = {r["id"]: r for r in csv.DictReader(stream)}
        readme = (folder/"README.md").read_text(encoding="utf8")
        for row, spec in zip(rows, specs, strict=True):
            total += 1
            role = row["role"]
            assert spec["role"] == role and spec["index"] == row["index"]
            assert manifest["steps"][spec["step"]-1]["loose_parts"][role] == 1
            leaf = folder/row["folder"]
            assert row == yaml.safe_load((leaf/"piece.yaml").read_bytes())
            assert row["links"] == links(parent, spec["index"])
            assert row["links"]["a"].endswith("/" + parent["md5_6_alpha"] + "_" + str(spec["index"]))
            assert row["links"]["bip"].endswith("/" + parent["bip_39_4_word_underscore"] + "_" + str(spec["index"]))
            assert inventory[leaf.relative_to(ROOT/"parts").as_posix()]["short_url"] == row["links"]["a"]
            assert readme.count("]("+row["links"]["a"]+")") == 2
            for url in row["links"].values():
                assert url not in urls
                urls.add(url)
                assert url in (leaf/"README.md").read_text(encoding="utf8")
            for ext in ("scad", "stl"):
                assert digest(leaf/f"3dpr.{ext}") == digest(folder/f"3dpr_{role}.{ext}")
            with Image.open(leaf/"3dpr.png") as im:
                assert im.getbbox() and im.width >= 640
        assert manifest["printed_piece_count"] == len(rows)
    assert total == 157 and len(urls) == 628


def test_readme_links():
    files = [ROOT/"README.md", ROOT/"BUILD_GUIDE.md", ROOT/"output/main/README.md"]
    files.extend((ROOT/"navigation_oobb").rglob("README.md"))
    for folder, _ in records():
        files.append(folder/"README.md")
        files.extend(folder.glob("part_*/README.md"))
    for path in files:
        body = path.read_text(encoding="utf8")
        for target in re.findall(r'\]\(([^)]+)\)|src="([^"]+)"', body):
            href = "".join(target).split("#")[0]
            if href and "://" not in href:
                assert (path.parent/href).exists(), (path, href)


def test_hosted_catalogue():
    from working_oomp_populate import PAGES, REPO, catalogue_entry
    catalogue = (ROOT/"README.md").read_text(encoding="utf8")
    assert catalogue.count("## 3D Print") == catalogue.count("## Assembly") == 1
    assert catalogue.index("## 3D Print") < catalogue.index("## Assembly")
    for folder, data in records():
        book = f"parts/{folder.name}/assembly/assembly_instructions"
        viewer = f"[Read online]({PAGES}/{book}.html)"
        pdf = f"[Download PDF]({REPO}/raw/refs/heads/main/{book}.pdf)"
        assert catalogue.count(viewer) == catalogue.count(pdf) == 1
        readme = (folder/"README.md").read_text(encoding="utf8")
        assert readme.startswith("# " + catalogue_entry(data)[0] + "\n")
        assert "### Print plates" in readme and "## Assembly" in readme
        assert viewer in readme and pdf in readme
        assert "](assembly/assembly_instructions.html)" not in readme
        assert all(viewer in f.read_text(encoding="utf8") for f in folder.glob("part_*/README.md"))
        with Image.open(folder/"assembly/thumbnail.png") as image:
            assert image.getbbox() and image.width <= 280 and image.height <= 210


def test_indexed_pieces_match_print_archives():
    for folder, data in records():
        index = yaml.safe_load((folder/"plates.yaml").read_bytes())
        actual = Counter()
        packed = 0
        for file in index["files"]:
            path = folder/file["file"]
            assert digest(path) == file["sha256"]
            with ZipFile(path) as archive:
                root = ElementTree.fromstring(archive.read("3D/3dmodel.model"))
                packed += len(root.findall(".//{*}build/{*}item"))
            for plate in file["plates"]:
                for obj in plate["objects"]:
                    actual[plate["catalogue_plate"], obj["name"], obj["filament"]] += 1
        names = {p["role"]: (p["side"]+" "+p["role"]).strip().title() for p in data["pieces"]}
        expected = Counter((spec["plate"], names[spec["role"]], spec["slot"])
                           for spec in data["printed_pieces"])
        assert actual == expected
        assert packed == sum(expected.values())


def test_offset_book_is_portable():
    folder, data=next((f,d) for f,d in records() if d.get("bend_offset"))
    book=folder/"assembly"
    html=(book/"assembly_instructions.html").read_text(encoding="utf8")
    assert not re.search(r'<(?:script|img|link)\\b[^>]*(?:src|href)="https?://',html)
    pages=json.loads(html.split('<script id="viewer-data" type="application/json">',1)[1].split('</script>',1)[0])
    assert pages["step_count"]==len(data["steps"])==12
    assert len(pages["slides"])==8
    assert [n for slide in pages["slides"] for n in slide["steps"]]==list(range(1,13))
    for slide in pages["slides"]:
        uri=pages["images"][slide["image"]]
        assert uri.startswith("data:image/png;base64,")
        png=book/"pages"/f'page_{slide["number"]:02d}.png'
        assert base64.b64decode(uri.split(",",1)[1],validate=True)==png.read_bytes()
        for n,note in zip(slide["steps"],slide["notes"]):
            assert note==f'{n}. {data["steps"][n-1]}'
    assert pages["slides"][-2]["label"]=="Check both axes"
