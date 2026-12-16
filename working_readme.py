"""Publish assembly steps and the exact printed quantities from populate."""
from collections import Counter
import json
from working_mechanism import ROOT, records


def guide(folder, data):
    tilt = data["oobb_type"] == "tilt"
    single = data.get("single",False)
    name = "Single tilt · 5 × 5 × 7" if single else "Twin tilt · 5 × 7 × 7" if tilt else "Pan · 7 × 5"
    count = 2 if tilt and not single else 1
    checks = json.loads((folder/"checks.json").read_bytes())
    rows = []
    for role, copies in Counter(p["role"] for p in data["pieces"]).items():
        label = {"latch":"Yellow kick", "wheel":"Black thumbwheel",
                 "nut_foot":"Foot with nut windows", "bolt_foot":"Foot on wheel side",
                 "plain_back":"Free inner frame", "plain_front":"Free outer frame",
                 "plain_inner":"Free inner hub", "plain_outer":"Free outer hub",
                 "dial":"Front cover", "back":"Indexed rear housing", "front":"Front housing", "retainer":"Black spacer"}.get(role,role.title())
        rows.append(f"| {label} | {copies} | [SCAD](3dpr_{role}.scad) · [STL](3dpr_{role}.stl) |")
    layout = ("[Bed 1](3dpr_plate_1.stl) · [Bed 2](3dpr_plate_2.stl). Print each bed once. "
              "The [complete layout](3dpr.stl) shows both beds side by side." if count==2 else
              "Print the [complete layout](3dpr.stl) once.")
    operations = []
    for i, text in enumerate(data["steps"],1):
        operations.append(f"{i}. [Step {i}](step_{i:02}.scad) · {text}")
    if single:
        operations.append("10. [Mount to pan](step_10.scad) · Centre the feet on the pan with the pan wheel removed. Fit two M6 × 25 socket screws from above, one on each side of the upright, 15 mm from the centre. Hold the nuts in the pan while tightening, then fit its wheel.")
    elif tilt:
        operations.append("10. [Mount to pan](step_10.scad) · With the pan wheel removed, align the five holes in the crossed base recess with the black pan spacer. Fit five M6 × 25 socket screws from above. Hold the nuts in the pan while tightening, then fit its wheel.")
    hardware = [
        f"- {count} × 6810 bearing, 50 × 65 × 7 mm",
        f"- {4*count+2*(count-1)} × M3 × 12 countersunk screws for the housing halves and any free hub",
        "- 3 × M3 × 16 countersunk screws for the lock cover and black spacer",
        f"- {7+6*(count-1)} × M3 nuts",
        "- 1 × M6 × 25 hex bolt, fully threaded, 1 mm pitch, head 10 mm across flats and 4 mm high",
        "- 2 × M6 nuts, 10 mm across flats and 5 mm thick, one under the clip and one in the wheel",
    ]
    if tilt:
        hardware.append(f"- {count*2} × M6 × {data['anchor_length']} socket screws and {count*2} × M6 nuts for the side joints")
        hardware.append(f"- {2 if single else 5} × M6 × 25 socket screws for mounting the base to the pan")
        description = ("The upright sits between two flat feet. Together they span 75 × 75 mm. The two long bolts pass through the wheel-side foot and the upright into nuts in the other foot. Align the three bottom faces on a flat surface before tightening."
                       if single else "The right side locks. The free left side takes an unchanged 7 × 5 OOBB 6810 holder (12 mm thick). Its bearing seat is 65.4 mm across. If you have a standard holder, omit the two free frame halves and both free hub pieces. The uprights bolt flush to the ends of an 81 × 75 mm base. The width across both housings is 105 mm and the inward mounting faces are 71.8 mm apart. Keep the payload clear of the fixed frame with a washer or a boss inside the rotating hub.")
        description += (f"\n\nThe 12 mm base has {checks['base_m6']} M6 and {checks['base_m3']} M3 through-holes, including the pan mounts. "
                        f"The M6 × {data['anchor_length']} side bolts use the outer holes in the bottom row, 60 mm apart and 7.5 mm above the bottom. "
                        "Hold the nuts in their open windows while tightening. Each bolt extends 0.5 mm beyond its nut. Use the new base parts with this bolt pattern. "
                        "The locking upright shares all seven printed parts with the pan. Its axis is 52.5 mm above the bottom and its total height is 105 mm. "
                        "For payload hardware allow 15.6 mm from the floor of the wheel-side recess to the mounting face, plus the thread engagement needed.")
    else:
        hardware.append("- 2 × M6 nuts for the single base or 5 × M6 nuts for the twin base, 10 mm across flats and 5 mm thick")
        description = (f"The 105 × 75 × 12 mm housing has {checks['exterior_m6']} full-pitch exterior M6 holes, including the outer pair used to mount the plate upright. Mount the tilt on the flat black spacer 21.2 mm above the underside. "
                       "The black insert seats the M6 nuts. The wheel needs 9.6 mm below the housing plus room for fingers. "
                       "Attach the base before fitting the pan wheel so you can hold each nut while tightening.")
    description += ("\n\nThe crossed recess on the wheel face is 5.6 mm deep. Each position has a 12.8 mm diameter counterbore and a round 6.5 mm clearance hole. Each 5 mm thick M6 nut sits 0.6 mm below the face. The nuts can turn, so hold them by the flats during assembly."
                    "\n\nThe 9.2 mm black spacer has straight M6 holes and three hexagonal M3 nut seats. Each nut seat has two 0.2 mm overhang steps at the screw hole. The yellow clamp stands 8 mm above the housing when locked and 9.1 mm when released. "
                    "The 32.8 mm black grip extends 1.8 mm past the bearing rim and rises 9.6 mm above the black cover. "
                    "Two rows of three M6 holes share the centre. Four M3 holes sit at the row midpoints and three at the free corners. "
                    "Use adjacent holes as alternatives where heads would overlap.")
    history = ("[SCAD history](history/DEVELOPMENT.md)" if data["document_oobb_development"] else "")
    drive = ("[Combined assembly](stacked.scad) · [Rendered assembly](stacked.png)" if tilt else
             "[![Open wheel-side bolt recesses](hub_front.png)](hub_front.scad)\n\n"
             "[![Yellow clamp in the black spacer](hub_rear.png)](hub_rear.scad)\n\n"
             "[![Exploded lock](drive_exploded.png)](drive_exploded.scad)\n\n"
             "[![Section through the clip, sliding key nut and wheel nut](lock_section.png)](lock_section.scad)")
    if tilt:
        drive += "\n\n[![Flat base with open nut windows](base.png)](3dpr_base.scad)"
    if single:
        drive += "\n\n[![Black wheel and yellow clamp faces](both_faces.png)](both_faces.scad)"
    text = f"""# {name}

{description}

[![Assembled mechanism](assembled.png)](assembly.scad)

[Editable print project](working.3mf) · [Print source](3dpr.scad) · [Assembly](assembly.scad) · [Exploded CAD](exploded.scad) · {history}

## Print

{layout} The 3MF uses a 0.4 mm nozzle, 0.2 mm layers and four walls. Print the wheel with the wide face down and the yellow piece with its open bolt-head pocket down. Both hex recesses use two 0.2 mm bridge layers. Check the 36 shallow spherical sockets and remove loose strands before fitting the latch.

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

Support the load. Turn the black wheel anticlockwise about 1.1 turns, viewed from the wheel. If the clamp stays seated, gently press the recessed bolt tip towards the yellow face. The twin tilt has one wheel on the right. The left hub turns freely. Align the next 10° stop and tighten clockwise by hand.

The M6 × 25 bolt head sits flush in a 4 mm deep hex recess. The remaining 3 mm of yellow material has a round M6 clearance hole. The black spacer has an 8.4 mm deep recess matching the entire clip outline. At its floor the first M6 nut enters a sliding hex guide that continues into the insert. This nut still engages 3.7 mm of the guide when released.

The 9.6 mm wheel turns a second nut in its 5.6 mm deep hex recess. The wheel rests on the flat black cover with 0.8 mm clearance beneath the rim. The bolt tip stays 0.6 mm inside the wheel when locked, with 3.9 mm thread engagement after release.

The larger 4.2 mm bumps stand 1.05 mm high. The matching 5 mm sockets are 1.25 mm deep. Their parent sphere radii are 2.625 and 3.125 mm. Allow for light contact on release. The nominal clearances are 0.05 mm over the housing and 0.1 mm under a flat payload.

The locking 6810 insert measures 50 mm across. Its seat is 7 mm deep and 65.2 mm across. The insert and depth match the OOBB 6810 holder. The tighter housing gives 0.1 mm radial clearance. Check the fit of one set before printing multiples.

The [mesh checks](checks.json) test aligned and halfway positions. Verify bearing play, tool access and tooth engagement on a print before applying a load. Hardware in the CAD is simplified. Payload and external mounting hardware are application-specific.
"""
    (folder/"README.md").write_text(text,encoding="utf-8")


def main(**kwargs):
    paths = {}
    counts = {}
    for folder,data in records(**kwargs):
        guide(folder,data)
        key = "single" if data.get("single") else data["oobb_type"]
        paths[key] = folder.relative_to(ROOT).as_posix()
        counts[key] = json.loads((folder/"checks.json").read_bytes())
    if len(paths) != 3:
        return
    pan,tilt,single = paths["pan"],paths["tilt"],paths["single"]
    (ROOT/"README.md").write_text(f"""# OOBB 6810 pan and tilt

The horizontal pan and the locking tilt upright share seven printed parts. The twin tilt locks on the right. A standard 7 × 5 OOBB 6810 holder fits unchanged on the left. Both tilt versions bolt flat through the two outer holes in the lowest row. The tilt axis is 52.5 mm above the bottom and the upright is 105 mm tall. The new bolt pattern requires the updated base parts.

[![Single upright on pan]({single}/stacked.png)]({single}/stacked.scad)

[Four-plate print project](output/main/working.3mf) · [Single assembly]({single}/stacked.scad) · [Twin assembly]({tilt}/stacked.scad)

Print plate 1 for the pan. Add plate 4 for the single upright or plates 2 and 3 for the twin version. Plate 2 contains the teal frames and base. Plate 3 contains the black rotating parts and one yellow clip. If you already have the standard holder, omit the four parts labelled Plain on plates 2 and 3. Plate 4 includes two separate feet.

| Module | Printed pieces | Files |
| --- | ---: | --- |
| [Pan and assembly steps]({pan}/README.md) | 7 | [3MF]({pan}/working.3mf) · [STL]({pan}/3dpr.stl) |
| [Twin tilt and assembly steps]({tilt}/README.md) | 12 | [3MF]({tilt}/working.3mf) · [STL 1]({tilt}/3dpr_plate_1.stl) · [STL 2]({tilt}/3dpr_plate_2.stl) |
| [Single tilt and assembly steps]({single}/README.md) | 9 | [3MF]({single}/working.3mf) · [STL]({single}/3dpr.stl) |

[![Twin tilt on pan]({tilt}/stacked.png)]({tilt}/stacked.scad)

## Shared bearing module

On the locking side, the 50 mm insert and 7 mm seat depth follow the standard OOBB 6810 holder. The housing bore is 65.2 mm, giving 0.1 mm radial clearance. The two side bolts are 60 mm apart and 7.5 mm above the bottom edge.

The 36 stops are spaced 10° apart. Each 5 mm socket is 1.25 mm deep, cut from a sphere of radius 3.125 mm. Six 4.2 mm wide bumps on the yellow clip rise 1.05 mm from a sphere of radius 2.625 mm. These shallow caps preserve the wider openings with half the depth.

The yellow clip is 7 mm thick. Seat the M6 × 25 hex bolt flush in the 4 mm recess. A round M6 hole passes through the remaining 3 mm. Thread the first nut against the underside, then back it off just enough to align the flats. The full clip outline fits into the black spacer. The nut slides in the hex guide below the recess. A second nut sits inside the black wheel.

The 9.2 mm black spacer leaves 0.1 mm above the fully released clip. Allow 9.6 mm below the pan plus room to turn the wheel. Loosen it about 1.1 turns to change the angle.

[![The wheel side and the clamp side of the same upright]({single}/both_faces.png)]({single}/both_faces.scad)

[![Exploded locking bolt, sliding M6 nut, yellow clip and wheel]({pan}/drive_exploded.png)]({pan}/drive_exploded.scad)

[Exploded pan]({pan}/exploded.png) · [Exploded twin tilt]({tilt}/exploded.png) · [Exploded single tilt]({single}/exploded.png)

[Black spacer and yellow clip]({pan}/hub_rear.png) · [Hub CAD]({pan}/hub_rear.scad) · [Rounded stop detail]({pan}/track_detail.png) · [Track CAD]({pan}/track_detail.scad) · [Lock cutaway]({pan}/lock_section.png) · [Section CAD]({pan}/lock_section.scad)

[![Wheel-side bolt recesses before fitting the wheel]({pan}/hub_front.png)]({pan}/hub_front.scad)

The five M6 positions form two perpendicular rows of three. Each has a Ø12.8 mm counterbore in the 5.6 mm deep cross. The flat floors have Ø6.5 mm through-holes. Hold the loose nuts by their flats and tighten the M6 × 25 pan mounting screws before fitting the pan wheel.

The seven M3 through holes include four row midpoints at half pitch and three corners. The twin base uses all five pan mounts. The single base uses the outer pair on either side of its upright. Set `pan_angle` and `tilt_angle` in the combined assembly to multiples of 10°. The twin mounting faces are 71.8 mm apart. On the free side keep the payload clear of the frame with a washer or a boss that fits inside the rotating hub.

Align the flat bottom faces before tightening the horizontal bolts. The single tilt has one foot on each side of the upright. The slots for the side nuts open through the top and bottom of the plate. Hold the nuts in place while tightening. The twin uses four horizontal M6 × 25 screws. The single uses two M6 × 55 screws through the base. The twin plate has {counts["tilt"]["base_m6"]} M6 and {counts["tilt"]["base_m3"]} M3 holes. Together the two single-tilt feet have {counts["single"]["base_m6"]} M6 and {counts["single"]["base_m3"]} M3 holes. Each M3 bore has a continuous wall through the full plate thickness. These totals include the base mounting holes. Check clearance for the fastener heads and the payload at the intended angle.

| Twin base | Single base |
| --- | --- |
| [![Twin base]({tilt}/base.png)]({tilt}/3dpr_base.scad) | [![Single base]({single}/base.png)]({single}/3dpr_base.scad) |

## Rebuild

Run `python action_make_all.py` from this folder with the OOBB v5, OOMP v5, Roboclick, SVG and project_base dependencies on the Python path. Use OpenSCAD with Manifold, Blender 5 and Bambu Studio. Python packages include PyYAML, numpy, trimesh, scipy, manifold3d, shapely, filelock and Pillow. Set `BLENDER_EXE` or `BAMBU_STUDIO_EXE` if needed. The template's SolidCraft route is disabled for all three modules.

Edit [populate](working_oomp_populate.py) and the [bearing](source_file/bearing.scad) and [assembly](source_file/assembly.scad) modules. Set a short `development_note` before regenerating. Run `python action_make_scad_no_stl.py` to capture a design step. Each change saves self-contained print, assembly and exploded SCAD files under the same revision number. Identical builds keep the current number. The separate history movie launchers are optional. Use `python -c "import action_make_all as a; a.main(make_movie=True)"` to include them with FFmpeg, resvg-py and Blender.

The CAD and instructions are AI-generated. This revision has not been printed or load tested.
""",encoding="utf-8")


if __name__=="__main__":
    main()


