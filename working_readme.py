"""Publish assembly steps and the exact printed quantities from populate."""
import json
import sys

from working_mechanism import ROOT, records
from working_oomp_populate import CREDITS, DESCRIPTION, PAGES, REPO, catalogue_entry, printed_pieces

sys.path.insert(0, str(ROOT/"components/print_profiles"))
from print_project_readmes import render_part_print_summary


def book_links(folder, separator=" · "):
    book = f"parts/{folder.name}/assembly/assembly_instructions"
    return (f"[Read online]({PAGES}/{book}.html){separator}"
            f"[Download PDF]({REPO}/raw/refs/heads/main/{book}.pdf)")


def guide(folder, data):
    tilt = data["oobb_type"] == "tilt"
    single = data.get("single",False)
    length = data["plate_width"]
    title, detail = catalogue_entry(data)
    count = 2 if tilt and not single else 1
    checks = json.loads((folder/"checks.json").read_bytes())
    rows = []
    pieces = json.loads((folder/"pieces.json").read_bytes())
    steps = {}
    for row, spec in zip(pieces, printed_pieces(data), strict=True):
        if (row["role"], row["index"]) != (spec["role"], spec["index"]):
            raise ValueError("Rebuild indexed pieces before the README")
        leaf = row["folder"]
        name = row["name"]
        code = row["links"]["a"]
        short = f"[{code.removeprefix('https://')}]({code})"
        steps.setdefault(spec["step"], []).append(f"[{name}]({leaf}/) ({short})")
        rows.append(f'| [<img src="{leaf}/3dpr.png" width="72" alt="{name}">]({leaf}/) '
                    f'| [{row["index"]}. {name}]({leaf}/) | {row["plate"]} | {short} '
                    f'| [SCAD]({leaf}/3dpr.scad) / [STL]({leaf}/3dpr.stl) |')
    layout = ("[Bed 1](3dpr_plate_1.stl) · [Bed 2](3dpr_plate_2.stl). Print each bed once. "
              "The [complete layout](3dpr.stl) shows both beds side by side." if count==2 else
              "Print the [complete layout](3dpr.stl) once.")
    operations = []
    for i, text in enumerate(data["steps"],1):
        additions = ", ".join(steps.get(i, []))
        items = f"\n\n   **Printed pieces** {additions}" if additions else ""
        operations.append(f"{i}. [Step {i}](step_{i:02}.scad) · {text}{items}\n\n"
                          f"   [![Step {i}](assembly/thumbnails/step_{i:02}.png)](assembly/cards/step_{i:02}.png)\n")
    if tilt:
        operations.append("### Optional pan mounting\n")
    if single:
        operations.append("[Mount to pan](step_10.scad) · Centre the feet on the pan with the pan wheel removed. Fit two M6 × 25 hex bolts from above, one on each side of the upright, 15 mm from the centre. Hold the nuts in the pan while tightening, then fit its wheel.")
    elif tilt:
        operations.append("[Mount to pan](step_10.scad) · With the pan wheel removed, align the five holes in the crossed base recess with the black pan spacer. Fit five M6 × 25 hex bolts from above. Hold the nuts in the pan while tightening, then fit its wheel.")
    hardware = [
        f"- {count} × 6810 bearing, 50 × 65 × 7 mm",
        f"- {4*count+2*(count-1)} × M3 × 12 countersunk screws for the housing halves and any free hub",
        "- 3 × M3 × 16 countersunk screws for the lock cover and black spacer",
        f"- {7+6*(count-1)} × M3 nuts",
        "- 1 × M6 × 25 hex bolt, fully threaded, 1 mm pitch, head 10 mm across flats and 4 mm high",
        "- 2 × M6 nuts, 10 mm across flats and 5 mm thick, one under the clip and one in the wheel",
    ]
    if tilt:
        hardware.append(f"- {count*2} × M6 × {data['anchor_length']} hex bolts and {count*2} × M6 nuts for the side joints")
        hardware.append(f"- {2 if single else 5} × M6 × 25 hex bolts for optional pan mounting, with matching nuts from the pan kit")
        free_side = ("On the left you can reuse the two frame halves from a 12 mm thick 7 × 5 OOBB 6810 holder. Use the hub from the 15 mm version."
                     if length==7 else "Use the tall frame halves on both sides. The left side uses the 15 mm OOBB 6810 hub.")
        frame = ("The locking upright shares all seven printed parts with the 7 × 5 pan." if length==7 else
                 "The frame extends two rows below the bearing. Keep the long end down. Only the five moving parts match the pan.")
        description = ("The upright sits between two flat feet. Together they span 75 × 75 mm. The two long bolts pass through the wheel-side foot and the upright into nuts in the other foot. Align the three bottom faces on a flat surface before tightening."
                       if single else f"The right side locks. {free_side} The 12 mm follower housing has a 65.4 mm bearing seat. The two 7.5 mm hub halves stand 1.5 mm proud on each face. The recessed seats accept M3 × 12 countersunk screws. The uprights bolt flush to the ends of a {data['base_length_mm']} × 75 mm base. The width across both housings is {data['outside_width_mm']} mm. The usable space between the rotating mounting faces is {data['clear_width_mm']} mm ({data['width']} OOBB units).")
        description += (f"\n\nThe 12 mm base has {checks['base_m6']} M6 and {checks['base_m3']} M3 through-holes, including the pan mounts. "
                        f"The M6 × {data['anchor_length']} side bolts use the outer holes in the bottom row, 60 mm apart and 7.5 mm above the bottom. "
                        "Hold the nuts in their open windows while tightening. Each bolt extends 0.5 mm beyond its nut. Use the new base parts with this bolt pattern. "
                        f"{frame} The axis is {data['axis_z']} mm above the bottom and the total height is {data['depth']} mm. "
                        "For payload hardware allow 15.6 mm from the floor of the wheel-side recess to the mounting face, plus the thread engagement needed.")
    else:
        hardware.append("- 2 × M6 nuts for the single base or 5 × M6 nuts for the twin base, 10 mm across flats and 5 mm thick")
        description = (f"The {length*data['pitch']} × 75 × 12 mm housing has {checks['exterior_m6']} full-pitch exterior M6 holes, including the outer pair used to mount the plate upright. Mount the tilt on the flat black spacer 21.2 mm above the underside. "
                       "The black insert seats the M6 nuts. The wheel needs 9.6 mm below the housing plus room for fingers. "
                       "Attach the base before fitting the pan wheel so you can hold each nut while tightening.")
    if length==9:
        location = "below the bearing" if tilt else "split between the two ends"
        description += (f"\n\nThe two added rows are {location}. Each extended frame has 10 new full-pitch M6 positions "
                        "and 26 M3 positions, including the frame screws.")
    if length==7:
        reuse = ("The [smooth outer half](3dpr_front.stl) matches the second frame in the standard 7 × 5 × 12 mm OOBB 6810 print layout. "
                 "Reuse that half with the [dotted half](3dpr_back.stl).")
    else:
        reuse = ("Use the [smooth outer half](3dpr_front.stl) and [dotted half](3dpr_back.stl) for this outline. "
                 "The taller tilt has an offset bearing and the longer pan has a centred bearing.")
    if count==2:
        reuse += " The front and plain_front files are identical. Use two copies in total, one on each upright."
    description += f"\n\n{reuse} The four M3 screws sit 4 mm from the ends and 45 mm apart across the plate. Fit the heads on alternating diagonals."
    description += ("\n\nThe crossed recess on the wheel face is 5.6 mm deep. Each position has a 12.8 mm diameter counterbore and a round 6.5 mm clearance hole. Each 5 mm thick M6 nut sits 0.6 mm below the face. The nuts can turn, so hold them by the flats during assembly."
                    "\n\nThe 9.2 mm black spacer has straight M6 holes and three hexagonal M3 nut seats. Each nut seat has two 0.2 mm overhang steps at the screw hole. The yellow clamp stands 8 mm above the housing when locked and 9.1 mm when released. "
                    "The 32.8 mm black grip extends 1.8 mm past the bearing rim and rises 9.6 mm above the black cover. "
                    "Two perpendicular rows of three M6 holes share the centre. Four M3 holes sit at the row midpoints and three at the free corners. "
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
    if data.get("clear_width_mm")==165:
        phone = json.loads((folder/"iphone11_checks.json").read_bytes())
        sweep = (f"The minimum modelled clearance above the base plane is {phone['swept_base_clearance_mm']} mm. The closest 10° stop is {phone['closest_stop_degrees']}°."
                 if length==9 else "This shorter version cannot clear the base across the full rotation. Use the tall version for more travel.")
        drive += f"""

## iPhone 11 mounting example

[![iPhone 11 in its OOBB case on the 11-unit tilt](iphone11.png)](iphone11.blend)

[Blender scene](iphone11.blend) · [Mounted CAD](iphone11.scad) · [Fit check](iphone11_checks.json) · [Case and adapter sources](../../source_file/iphone11/README.md)

The case and the two 1 × 7 right-angle plates are separate from this tilt print. Keep the holder's original M3 hardware. The example adds six M6 × 35 hex bolts, two M6 × 40 hex bolts, eight M6 nuts, four 1.6 mm washers and four 0.5 mm shims. Use 12 mm outside diameter washers and shims.

1. Bolt the two adapters to the front of the case, one down each short edge. Use M6 × 35 hex bolts and 1.6 mm washers at the four corners with the nuts behind the case.
2. Set the pivot one row below the centre of the phone. Use the transverse adapter holes at 0 and −30 mm relative to the case centre. They line up with the two hub holes 15 mm either side of the pivot. Put a 0.5 mm shim at each joint. This leaves {phone['case_to_free_frame_mm']:g} mm between the case and the follower housing.
3. Fit the upright bolts from outside before attaching the thumbwheel. Use two M6 × 35 hex bolts on the free side and two M6 × 40 hex bolts on the locking side. Seat the nuts against the inner faces of the adapters.
4. Set the illustrated {phone['angle_degrees']}° angle from horizontal. The nearest corner bolt clears the frame by {phone['corner_bolt_gap_mm']} mm at this angle. {sweep} Check the printed assembly and cable clearance before moving to another stop.
"""
    follower = "The right wheel locks the tilt. The left hub turns freely. " if count == 2 else ""
    print_plates = render_part_print_summary(folder, folder, ROOT)
    offline = f"{REPO}/raw/refs/heads/main/parts/{folder.name}/assembly/assembly_instructions.html"
    text = f"""# {title}

{detail}

[All designs](../../) · {book_links(folder)} · [Download offline HTML]({offline})

AI-generated CAD images and instructions. Errors possible. Check the bearing fit and the lock travel before mounting a load.

[![Assembled mechanism](assembled.png)](assembly.scad)

[Editable print project](working.3mf) · [Print source](3dpr.scad) · [Assembly](assembly.scad) · [Exploded CAD](exploded.scad) · {history}

## Parts

[Complete print project](working.3mf) · [Printed piece records](pieces.json)

{print_plates}

### Individual files

{layout} The 3MF uses a 0.4 mm nozzle, 0.2 mm layers and four walls. Print the wheel with the wide face down and the yellow piece with its open bolt-head pocket down. Both hex recesses use two 0.2 mm bridge layers. Check the 36 shallow spherical sockets and remove loose strands before fitting the latch.

Print one of each row. The picture and name open the piece folder. It includes BIP39, MD5 and OOMP links.

| Preview | Piece | Plate | Short link | Files |
| --- | --- | ---: | --- | --- |
{chr(10).join(rows)}

## Hardware

Use external M6 hex heads 10 mm across flats and 4 mm high. Where the head is recessed, hold it in place and turn the nut. Check tool access before mounting the payload.

{chr(10).join(hardware)}

## Assembly

{book_links(folder)} · [Parts and hardware inventory (CSV)](assembly/parts.csv)

Lay out the pieces as shown below. Check that the M3 nuts sit flat in their pockets and the bearing turns freely. Keep the black wheel off until you can reach all the mounting bolts. Select any step image for a larger view.

[![Exploded mechanism](exploded.png)](exploded.scad)

{chr(10).join(operations)}

## Fit and mounting details

{description}

{drive}

## Adjust the angle

Support the load. Turn the black wheel anticlockwise about 1.1 turns, viewed from the wheel. If the clamp stays seated, gently press the recessed bolt tip towards the yellow face. {follower}Align the next 10° stop and tighten clockwise by hand.

The M6 × 25 bolt head sits flush in a 4 mm deep hex recess. The remaining 3 mm of yellow material has a round M6 clearance hole. The black spacer has an 8.4 mm deep recess matching the entire clip outline. At its floor the first M6 nut enters a sliding hex guide that continues into the insert. This nut still engages 3.7 mm of the guide when released.

The 9.6 mm wheel turns a second nut in its 5.6 mm deep hex recess. The wheel rests on the flat black cover with 0.8 mm clearance beneath the rim. The bolt tip stays 0.6 mm inside the wheel when locked, with 3.9 mm thread engagement after release.

The larger 4.2 mm bumps stand 1.05 mm high. The matching 5 mm sockets are 1.25 mm deep. Their parent sphere radii are 2.625 and 3.125 mm. Allow for light contact on release. The nominal clearances are 0.05 mm over the housing and 0.1 mm under a flat payload.

The 50 mm insert fits the 6810 bearing. The 7 mm deep bearing seat measures 65.4 mm across on the smooth half and 65.2 mm across on the dotted half. The M3 holes closest to the bearing on the smooth half stop at the dotted half to keep the indexing sockets intact. Check the fit of one set before printing multiples.

The [mesh checks](checks.json) test aligned and halfway positions. Verify bearing play, tool access and tooth engagement on a print before applying a load. Hardware in the CAD is simplified. Payload and external mounting hardware are application-specific.
"""
    (folder/"README.md").write_text(text,encoding="utf-8")


def main(**kwargs):
    paths = {}
    rows = []
    counts = {}
    for folder,data in records(**kwargs):
        guide(folder,data)
        key = "single" if data.get("single") else {75:"tilt",105:"middle",165:"wide"}.get(data.get("clear_width_mm"),data["oobb_type"])
        path = folder.relative_to(ROOT).as_posix()
        length = data["plate_width"]
        paths[length,key] = path
        counts[key] = json.loads((folder/"checks.json").read_bytes())
        title, detail = catalogue_entry(data)
        rows.append(f'| [<img src="{path}/assembly/thumbnail.png" width="130" alt="{title}">]({path}/) '
                    f'| [{title}]({path}/)<br>{detail} | [Parts and build notes]({path}/) '
                    f'| {book_links(folder, " | ")} |')
    if len(paths) != 10:
        return
    pan,tilt,middle,wide,single = (paths[9,key] for key in ("pan","tilt","middle","wide","single"))
    phone = json.loads((ROOT/wide/"iphone11_checks.json").read_bytes())
    (ROOT/"README.md").write_text(f"""# OOBB 6810 pan and tilt

{DESCRIPTION}

{CREDITS}

> This is an entirely AI-generated coding project. The source code is largely unreadable by humans, but usable generated files are included. It is published so others can use their own AI tools to understand, modify and regenerate the design.

AI-generated CAD images and instructions. Errors possible. The latest revision has not been printed or load tested.

[![iPhone 11 in its OOBB case on the tall 11-unit tilt and 9 × 5 pan]({wide}/iphone11.png)]({wide}/)

[Phone installation]({wide}/#iphone-11-mounting-example) · [Case and adapter sources](source_file/iphone11/) · [Blender scene]({wide}/iphone11.blend) · [Dimensions, lock details and rebuild guide](BUILD_GUIDE.md)

## 3D Print

For the pictured mount, print the [9 × 5 pan]({pan}/) and both plates of the [11 × 5 × 9 twin tilt]({wide}/). The iPhone 11 case and two 1 × 7 right-angle adapters are separate. For a replacement piece, open the design folder and choose **Parts**.

The [combined print project](output/main/) covers all ten designs. Use the [plate index](output/main/README.md) to find your design in [plates 1–9](output/main/working.3mf) or [plates 10–16](output/main/working_2.3mf).

## Assembly

Choose a design below or browse the [illustrated assembly guides]({PAGES}/).

| Preview | Version and dimensions | Design folder | Assembly guide | Printable guide |
| --- | --- | --- | --- | --- |
{chr(10).join(rows)}
""", encoding="utf-8")
    (ROOT/"BUILD_GUIDE.md").write_text(f"""# OOBB 6810 pan and tilt build guide

[Design catalogue](./) · [Assembly guides]({PAGES}/) · [Print index](output/main/README.md)

## Mount an iPhone 11

Use the [9 × 5 pan]({pan}/) and [11 × 5 × 9 twin tilt]({wide}/). The [installation guide]({wide}/#iphone-11-mounting-example) lists the extra hardware for the [case and front adapters](source_file/iphone11/). Use external M6 hex bolts with 10 mm flats and 4 mm head height throughout. The M3 screws are countersunk.

The 164 mm case takes a 0.5 mm shim at each attachment point, giving {phone['case_to_free_frame_mm']:g} mm between the case and follower housing. The adapters raise the phone one row above the pivot. At {phone['angle_degrees']}° the closest corner bolt clears the frame by {phone['corner_bolt_gap_mm']} mm. The [full rotation check]({wide}/iphone11_checks.json) gives **{phone['swept_base_clearance_mm']} mm** of nominal clearance above the base plane. The closest stop is {phone['closest_stop_degrees']}° (−{360-phone['closest_stop_degrees']}°), where a corner bolt passes over the base. Check actual print tolerances and cable routing before turning the phone.

## Choose a size

The longer pan adds one 15 mm row at each end. The taller tilt adds both rows at the bottom, raising the bearing axis by 30 mm. Each extended plate adds 10 M6 positions on the 15 mm grid and 26 M3 positions including the frame screws.

Twin width measures the gap between rotating mounting faces. The 15 mm follower hub sits 1.5 mm proud of its 12 mm housing on each face. The inward lip and 9.2 mm locking spacer add 10.7 mm to the base length, giving {counts["tilt"]["base_length_mm"]} mm for 5 units, {counts["middle"]["base_length_mm"]} mm for 7 units and {counts["wide"]["base_length_mm"]} mm for 11 units. All three bases work at either height.

The twin tilt locks on the right. On the left, the 105 mm version uses the frame from the 12 mm OOBB 6810 holder. The 135 mm version uses the extended frame on both sides. Both use the same 15 mm free hub. When upgrading from the flush 12 mm hub, change the base and the two free hub halves together. The previous 81 mm base is archived in the [compact tilt history]({paths[7,"tilt"]}/history/DEVELOPMENT.md).

| [5-unit tilt]({tilt}/stacked.scad) | [7-unit tilt]({middle}/stacked.scad) | [11-unit tilt]({wide}/stacked.scad) | [Single upright]({single}/stacked.scad) |
| --- | --- | --- | --- |
| [![Compact tilt]({tilt}/stacked.png)]({tilt}/stacked.scad) | [![7-unit tilt]({middle}/stacked.png)]({middle}/stacked.scad) | [![Wide tilt]({wide}/stacked.png)]({wide}/stacked.scad) | [![Single upright]({single}/stacked.png)]({single}/stacked.scad) |

## Shared bearing module

The [smooth half of the 7 × 5 pan]({paths[7,"pan"]}/3dpr_front.stl) and all 105 mm tilt uprights use the second frame half from the standard 12 mm OOBB 6810 holder. Only the [dotted half]({paths[7,"pan"]}/3dpr_back.stl) is specific to the lock. The 9 × 5 pan and tall tilt use the same end pattern on their respective outlines. Each twin tilt uses two identical smooth outer halves.

The four M3 × 12 countersunk screws sit 4 mm from the ends and 45 mm apart across the plate. Insert one diagonal pair from each face. If upgrading from the previous locking frame, change both halves together. The two M6 side bolts remain 60 mm apart and 7.5 mm above the bottom edge.

The smooth half has the standard 65.4 mm bearing seat. The dotted half keeps the tighter 65.2 mm seat and a solid band under the indexing sockets. The innermost M3 holes on the smooth side stop at this band.

The 36 stops are spaced 10° apart. Each 5 mm socket is 1.25 mm deep, cut from a sphere of radius 3.125 mm. Six 4.2 mm wide bumps on the yellow clip rise 1.05 mm from a sphere of radius 2.625 mm. These shallow caps preserve the wider openings with half the depth.

The yellow clip is 7 mm thick. Seat the M6 × 25 hex bolt flush in the 4 mm recess. A round M6 hole passes through the remaining 3 mm. Thread the first nut against the underside, then back it off just enough to align the flats. The full clip outline fits into the black spacer. The nut slides in the hex guide below the recess. A second nut sits inside the black wheel.

The 9.2 mm black spacer leaves 0.1 mm above the fully released clip. Allow 9.6 mm below the pan plus room to turn the wheel. Loosen it about 1.1 turns to change the angle.

[![The wheel side and the clamp side of the same upright]({single}/both_faces.png)]({single}/both_faces.scad)

[![Exploded locking bolt, sliding M6 nut, yellow clip and wheel]({pan}/drive_exploded.png)]({pan}/drive_exploded.scad)

[Exploded pan]({pan}/exploded.png) · [Exploded twin tilt]({tilt}/exploded.png) · [Exploded single tilt]({single}/exploded.png)

[Black spacer and yellow clip]({pan}/hub_rear.png) · [Hub CAD]({pan}/hub_rear.scad) · [Rounded stop detail]({pan}/track_detail.png) · [Track CAD]({pan}/track_detail.scad) · [Lock cutaway]({pan}/lock_section.png) · [Section CAD]({pan}/lock_section.scad)

[![Wheel-side bolt recesses before fitting the wheel]({pan}/hub_front.png)]({pan}/hub_front.scad)

The five M6 positions form two perpendicular rows of three. Each has a Ø12.8 mm counterbore in the 5.6 mm deep cross. The flat floors have Ø6.5 mm through-holes. Hold the loose nuts by their flats and tighten the M6 × 25 pan mounting hex bolts before fitting the pan wheel.

The seven M3 through holes include four row midpoints at half pitch and three corners. The twin base uses all five pan mounts. The single base uses the outer pair on either side of its upright. Set `pan_angle` and `tilt_angle` in the combined assembly to multiples of 10°. The follower hub uses two M3 × 12 countersunk screws in recessed seats, one from each face.

Align the flat bottom faces before tightening the horizontal bolts. The single tilt has one foot on each side of the upright. The slots for the side nuts open through the top and bottom of the plate. Hold the nuts in place while tightening. The twin uses four horizontal M6 × 25 hex bolts. The single uses two M6 × 55 hex bolts through the base. The 5-unit base has {counts["tilt"]["base_m6"]} M6 and {counts["tilt"]["base_m3"]} M3 holes. The 7-unit base has {counts["middle"]["base_m6"]} M6 and {counts["middle"]["base_m3"]} M3 holes. The 11-unit base has {counts["wide"]["base_m6"]} M6 and {counts["wide"]["base_m3"]} M3 holes. Together the two single-tilt feet have {counts["single"]["base_m6"]} M6 and {counts["single"]["base_m3"]} M3 holes. Each M3 bore has a continuous wall through the full plate thickness. These totals include the base mounting holes. Check clearance for the fastener heads and the payload at the intended angle.

| 5-unit base | 7-unit base | 11-unit base | Single base |
| --- | --- | --- | --- |
| [![Compact twin base]({tilt}/base.png)]({tilt}/3dpr_base.scad) | [![7-unit twin base]({middle}/base.png)]({middle}/3dpr_base.scad) | [![Wide twin base]({wide}/base.png)]({wide}/3dpr_base.scad) | [![Single base]({single}/base.png)]({single}/3dpr_base.scad) |

## Project files

| Location | Contents |
| --- | --- |
| [parts_source](parts_source/) | Taxonomy records from populate |
| [parts](parts/) | One folder per design with the materialised record, complete models, print plates and illustrated steps |
| [Example piece]({pan}/part_1/) | One numbered folder per physical print with SCAD, STL, preview, piece record and README |
| [Example assembly]({wide}/assembly/) | Printable PDF, offline HTML, inventory, manifest, render files and step cards |
| [navigation_oobb](navigation_oobb/) | Taxonomy paths back to the design files |
| [output/main](output/main/) | Combined Bambu Studio projects, plate index and slice records |
| [source_file](source_file/) | Shared CAD, print profiles, logo and phone assets |

## Rebuild

Run `python action_make_all.py` from this folder with the OOBB v5, OOMP v5, Roboclick, SVG and project_base dependencies on the Python path. Use OpenSCAD with Manifold, Blender 5 and Bambu Studio. Python packages include PyYAML, numpy, trimesh, scipy, manifold3d, shapely, filelock, Pillow, ReportLab, svglib and PyMuPDF. Run `python working_assembly.py` to refresh the numbered pieces, books and READMEs from existing CAD. Set `BLENDER_EXE` or `BAMBU_STUDIO_EXE` if needed. The template's SolidCraft route is disabled for all ten modules. Run `python working_phone.py` to rebuild the phone example, collision check, Blender scene and main image from the local meshes.

Edit [populate](working_oomp_populate.py) and the [bearing](source_file/bearing.scad) and [assembly](source_file/assembly.scad) modules. Set a short `development_note` before regenerating. Run `python action_make_scad_no_stl.py` to capture a design step. Each change saves self-contained print, assembly and exploded SCAD files under the same revision number. Identical builds keep the current number. The separate history movie launchers are optional. Use `python -c "import action_make_all as a; a.main(make_movie=True)"` to include them with FFmpeg, resvg-py and Blender.

The CAD and instructions are AI-generated. This revision has not been printed or load tested.
""",encoding="utf-8")


if __name__=="__main__":
    main()


