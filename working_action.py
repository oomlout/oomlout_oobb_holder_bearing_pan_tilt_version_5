"""Publish the multipart OOBB designs after the project_base SCAD stage."""
import os
import shutil
import subprocess
import sys

from working_mechanism import ROOT, records


def navigation(folder, data):
    leaf = ROOT/"navigation_oobb"
    for level in range(1,16):
        segment = data.get(f"taxonomy_{level}")
        if segment:
            leaf /= segment
    leaf.mkdir(parents=True,exist_ok=True)
    source = folder/"3dpr.stl"
    target = leaf/source.name
    shutil.copyfile(source,target)
    if target.read_bytes() != source.read_bytes():
        raise ValueError(target)
    (leaf/"oomp_id.txt").write_text(folder.name+"\n")
    link = os.path.relpath(folder,leaf).replace(os.sep,"/")
    from working_readme import book_links, catalogue_entry
    title, detail = catalogue_entry(data)
    (leaf/"README.md").write_text(
        f"# OOBB 6810 {title}\n\n{detail}\n\n[Design folder]({link}/) · {book_links(folder)}\n",
        encoding="utf-8")


def main(**kwargs):
    make_movie = kwargs.get("make_movie", False)
    render = kwargs.get("render", True)
    if not kwargs.get("generate_stl", True):
        return
    import working_validate
    import working_3mf
    import working_render
    import working_assembly
    working_validate.main(**kwargs)
    for folder,data in records(**kwargs):
        navigation(folder,data)
    working_3mf.main(**kwargs)
    if render:
        working_render.main(**kwargs)
        import working_phone
        working_phone.main(**kwargs)
    working_assembly.main(**kwargs)
    if make_movie:
        for folder,data in records(**kwargs):
            if data.get("document_oobb_development"):
                subprocess.run([sys.executable,str(folder/"history/make_animation.py"),"--build"],check=True)


if __name__=="__main__":
    main()

