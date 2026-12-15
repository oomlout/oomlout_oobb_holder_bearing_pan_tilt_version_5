"""Publish assembly steps and the exact printed quantities from populate."""
from collections import Counter
from working_mechanism import ROOT, records


def guide(folder, data):
    tilt = data["oobb_type"] == "tilt"
    single = data.get("single",False)
    name = "Single tilt · 5 × 5 × 6" if single else "Twin tilt · 5 × 7 × 6" if tilt else "Pan · 7 × 5"
    count = 2 if tilt and not single else 1
    rows = []
    for role, copies in Counter(p["role"] for p in data["pieces"]).items():
        label = {"latch":"Yellow kick", "wheel":"Black thumbwheel",
                 "dial":"Front cover", "front":"Indexed housing", "retainer":"Teal drive retainer"}.get(role,role.title())
        rows.append(f"| {label} | {copies} | [SCAD](3dpr_{role}.scad) · [STL](3dpr_{role}.stl) |")
    layout = ("[Bed 1](3dpr_plate_1.stl) · [Bed 2](3dpr_plate_2.stl). Print each bed once. "
              "The [complete layout](3dpr.stl) shows both beds side by side." if count==2 else
              "Print the [complete layout](3dpr.stl) once.")
    operations = []
    for i, text in enumerate(data["steps"],1):
        operations.append(f"{i}. [Step {i}](step_{i:02}.scad) · {text}")
    if single:
        operations.append("10. [Mount to pan](step_10.scad) · Centre the base over the five pads. Fit two M6 × 30 socket screws from above, one on each side of the upright, 15 mm from the centre.")
    elif tilt:
        operations.append("10. [Mount to pan](step_10.scad) · Align the five holes in the crossed base recess with the pan pads. Fit five M6 × 30 socket screws from above.")
    hardware = [
        f"- {count} × 6810 bearing, 50 × 65 × 7 mm",
        f"- {4*count} × M3 × 12 countersunk screws for the housing",
        f"- {3*count} × M3 × 16 countersunk screws for the front cover and retainer",
        f"- {7*count} × M3 nuts",
        f"- {count} × M4 × 12 fully threaded hex bolt for each lock, 0.7 mm pitch, head 7 mm across flats and 2.8 mm high",
        f"- {count} × M4 nut, 7 mm across flats and 3.2 mm thick, one per sliding stem",
    ]
    if tilt:
        hardware.append(f"- {count*2} × M6 × 12 socket screws and {count*2} × M6 nuts for the feet")
        hardware.append(f"- {2 if single else 5} × M6 × 30 socket screws for mounting the base to the pan")
        description = ("A single 75 mm wide upright sits on the centreline of a 75 × 75 × 9 mm base. The two pan fasteners remain accessible from above. "
                       "Use socket heads no taller than 6 mm. With the heads seated, the kick clears them by 0.6 mm at its closest indexed position."
                       if single else "Two 75 mm wide uprights sit on a 105 × 75 × 9 mm base. The twin mounting faces are 72.2 mm apart. Fit the wheels facing inward.")
        description += (" The tilt axis is 45 mm above the bottom of the base and the overall height is 90 mm. "
                        "The upright feet sit in a 0.8 mm step. The bolt tips extend 0.5 mm beyond the nuts in the open notches. "
                        "Check the 0.5 mm gap above the base at the bottom of the swing.\n\n"
                        "Each upright has four additional M6 holes around the housing. Fit the payload screws through the two 11.7 mm wide rounded channels on the front face. "
                        "Allow 8.4 mm under the head plus the thread engagement your payload needs. Leave the thumbwheel accessible on the nut side.")
    else:
        hardware.append("- 5 × M6 nuts, 10 mm across flats and 5 mm thick, for the tilt base")
        description = ("The 105 × 75 × 12 mm housing has 22 exterior M6 holes. The five raised pads finish 27.5 mm above its underside. "
                       "The two rounded nut channels meet at the centre. Push each nut into the deeper hex seat so it cannot turn. "
                       "The rear retainer projects 4.4 mm below the housing. Leave access underneath to turn the wheel.")
    description += ("\n\nViewed from the front at zero, the yellow lock sits 45° left of vertical. The recessed wheel sits behind it on the nut face. "
                    "Two perpendicular rows of three M6 holes share the centre. The other three corners carry M3 through holes. All use the 15 mm grid.")
    history = ("[SCAD history](history/DEVELOPMENT.md)" if data["document_oobb_development"] else "")
    drive = ("[Combined assembly](stacked.scad) · [Rendered assembly](stacked.png)" if tilt else
             "[![Rear of the hub with flush wheel](hub_rear.png)](hub_rear.scad)\n\n"
             "[![Exploded lock](drive_exploded.png)](drive_exploded.scad)\n\n"
             "[![Section through the single nut and open wheel](lock_section.png)](lock_section.scad)")
    text = f"""# {name}

{description}

[![Assembled mechanism](assembled.png)](assembly.scad)

[Editable print project](working.3mf) · [Print source](3dpr.scad) · [Assembly](assembly.scad) · [Exploded CAD](exploded.scad) · {history}

## Print

{layout} The 3MF uses a 0.4 mm nozzle, 0.2 mm layers and four walls. Check the 36 hemispherical sockets and remove loose strands before fitting the latch.

| Piece | Copies | Individual files |
| --- | ---: | --- |
{chr(10).join(rows)}

## Hardware

{chr(10).join(hardware)}

## Assembly

[![Exploded mechanism](exploded.png)](exploded.scad)

{chr(10).join(operations)}

{drive}

## Adjust the angle

Support the moving part. Reach through the notch and turn the black wheel anticlockwise about 2.3 turns, pressing the hex head gently towards the kick. Check that all six domes clear their sockets. Release both sides of the twin tilt before moving it. Align the next 10° stop and tighten clockwise by hand.

The wheel flange sits between the rear retainer and the insert. A single M4 nut slides with the yellow stem inside the insert. During release the nut reaches 9.7 mm from the rear of the 12 mm housing. The screw tip reaches 11 mm. Avoid unscrewing it completely because the kick and bolt can come free.

The 36 hemispherical sockets sit on a 35.1 mm radius. Each 1.25 mm radius socket accepts a 1.05 mm radius dome. This leaves a 1.35 mm gap to the outside of the 6810 bearing. The full housing face remains between adjacent sockets. Check the fit on a print before relying on the rounded stops under load.

The [mesh checks](checks.json) test aligned and halfway positions. Verify bearing play, tool access and tooth engagement on a print before applying a load. Hardware in the CAD is simplified. Payload and external mounting hardware are application-specific.
"""
    (folder/"README.md").write_text(text,encoding="utf-8")


def main(**kwargs):
    paths = {}
    for folder,data in records(**kwargs):
        guide(folder,data)
        paths["single" if data.get("single") else data["oobb_type"]] = folder.relative_to(ROOT).as_posix()
    if len(paths) != 3:
        return
    pan,tilt,single = paths["pan"],paths["tilt"],paths["single"]
    (ROOT/"README.md").write_text(f"""# OOBB 6810 pan and tilt

Choose a single bearing centred on the pan or a pair of bearings facing each other. Both tilt options use the same 7 × 5 pan. The tilt axis is 45 mm above the bottom of each base.

[![Single upright on pan]({single}/stacked.png)]({single}/stacked.scad)

[Four-plate print project](output/main/working.3mf) · [Single assembly]({single}/stacked.scad) · [Twin assembly]({tilt}/stacked.scad)

Print plate 1 for the pan. Add plate 4 for the single upright or plates 2 and 3 for the twin version.

| Module | Printed pieces | Files |
| --- | ---: | --- |
| [Pan and assembly steps]({pan}/README.md) | 7 | [3MF]({pan}/working.3mf) · [STL]({pan}/3dpr.stl) |
| [Twin tilt and assembly steps]({tilt}/README.md) | 15 | [3MF]({tilt}/working.3mf) · [STL 1]({tilt}/3dpr_plate_1.stl) · [STL 2]({tilt}/3dpr_plate_2.stl) |
| [Single tilt and assembly steps]({single}/README.md) | 8 | [3MF]({single}/working.3mf) · [STL]({single}/3dpr.stl) |

[![Twin tilt on pan]({tilt}/stacked.png)]({tilt}/stacked.scad)

Each bearing has 36 hemispherical stops at 10° intervals. The yellow lock sits upper left on the front face. Its six domes sit symmetrically around the 45° drive. An M4 × 12 bolt and one M4 nut fit inside the centre insert. Reach the black wheel from the nut side.

[![Exploded single-nut drive and yellow kick]({pan}/drive_exploded.png)]({pan}/drive_exploded.scad)

[Exploded pan]({pan}/exploded.png) · [Exploded twin tilt]({tilt}/exploded.png) · [Exploded single tilt]({single}/exploded.png)

[Flush wheel]({pan}/hub_rear.png) · [Hub CAD]({pan}/hub_rear.scad) · [Rounded stop detail]({pan}/track_detail.png) · [Track CAD]({pan}/track_detail.scad) · [Lock cutaway]({pan}/lock_section.png) · [Section CAD]({pan}/lock_section.scad)

The five M6 positions form two perpendicular rows of three. Three extra M3 holes use the remaining corners. The twin base uses all five pan mounts. The single base uses the outer pair on either side of its upright. Set `pan_angle` and `tilt_angle` in the combined assembly to multiples of 10°. The twin mounting faces are 72.2 mm apart. Leave room to turn the wheels through their edge notches and to press each bolt head when loosening. The pan retainer projects 4.4 mm below the housing.

## Rebuild

Run `python action_make_all.py` from this folder with the OOBB v5, OOMP v5, Roboclick, SVG and project_base dependencies on the Python path. Use OpenSCAD with Manifold, Blender 5 and Bambu Studio. Python packages include PyYAML, numpy, trimesh, scipy, manifold3d, shapely, filelock and Pillow. Set `BLENDER_EXE` or `BAMBU_STUDIO_EXE` if needed. The template's SolidCraft route is disabled for all three modules.

Edit [populate](working_oomp_populate.py) and the [bearing](source_file/bearing.scad) and [assembly](source_file/assembly.scad) modules. Set a short `development_note` before regenerating. Run `python action_make_scad_no_stl.py` to capture a design step. Each change saves self-contained print, assembly and exploded SCAD files under the same revision number. Identical builds keep the current number. The separate history movie launchers are optional. Use `python -c "import action_make_all as a; a.main(make_movie=True)"` to include them with FFmpeg, resvg-py and Blender.

The CAD and instructions are AI-generated. No physical prototype or load test has been completed.
""",encoding="utf-8")


if __name__=="__main__":
    main()


