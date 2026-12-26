"""Stage the generated, self-contained assembly books for GitHub Pages."""
from html import escape
from pathlib import Path
from shutil import copyfile
from subprocess import check_output


def main(**kwargs):
    site = Path(kwargs.get("site", "_assembly_site"))
    repo = "https://github.com/oomlout/oomlout_oobb_holder_bearing_pan_tilt_version_5"
    files = check_output(["git", "ls-files", "-z", "parts/*/assembly/assembly_instructions.html"])
    cards = []
    for entry in files.decode().split("\0"):
        if not entry:
            continue
        viewer = Path(entry)
        folder = viewer.parent.parent
        preview = viewer.with_name("thumbnail.png")
        for source in (viewer, viewer.with_suffix(".pdf"), preview):
            if source.is_symlink() or not source.is_file():
                raise ValueError(source)
            dest = site/source
            dest.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source, dest)
        lines = (folder/"README.md").read_text(encoding="utf8").splitlines()
        title, detail = escape(lines[0].removeprefix("# ")), escape(lines[2])
        path = escape(viewer.as_posix())
        pdf = escape(viewer.with_suffix(".pdf").as_posix())
        card = f"""<article>
<a class="book" href="{path}"><img src="{escape(preview.as_posix())}" alt="">
<h2>{title}</h2><p>{detail}</p><strong>Read online →</strong></a>
<footer><a href="{repo}/tree/main/{escape(folder.as_posix())}">Print files</a>
<a href="{path}" download>Offline HTML</a>
<a href="{pdf}" download>PDF</a></footer></article>"""
        cards.append((title, card))
    if not cards:
        raise SystemExit("No tracked assembly guides")
    body = "".join(card for _, card in sorted(cards, key=lambda item: (
        item[0].split(" · ")[0], len(item[0]), item[0])))
    (site/"index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OOBB 6810 pan and tilt | Assembly guides</title>
<style>
*{{box-sizing:border-box}}
body{{max-width:1120px;margin:auto;padding:32px 20px 60px;background:#f6f8f8;color:#172629;font:16px/1.5 system-ui,sans-serif}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(290px,100%),1fr));gap:20px}}
article{{display:flex;flex-direction:column;background:white;border:1px solid #d2dedc;border-radius:12px}}
a{{color:#00655f;text-underline-offset:3px}}
h1{{margin:12px 0 0;line-height:1.15}}h2{{font-size:1.18rem;margin:12px 0 0}}
p{{margin:6px 0 20px}}.book{{display:flex;flex-direction:column;flex:1;color:inherit;text-decoration:none;padding:20px}}
img{{width:100%;object-fit:contain;height:175px}}strong{{margin-top:auto;color:#00655f}}
.book:hover strong{{text-decoration:underline}}footer{{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;padding:14px 20px;border-top:1px solid #e1e8e7;font-size:.92rem}}
</style></head><body><header><a href="{repo}">OOBB 6810 pan and tilt on GitHub</a>
<h1>Assembly guides</h1>
<p>Choose a mount to open its illustrated guide. Twin tilt width is the clear space between the rotating faces.</p></header>
<main>{body}</main></body></html>""", encoding="utf8")


if __name__ == "__main__":
    main()
