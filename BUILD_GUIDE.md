# OOBB 6810 pan and tilt build guide

[Design catalogue](./) · [Assembly guides](https://oomlout.github.io/oomlout_oobb_holder_bearing_pan_tilt_version_5/) · [Print index](output/main/README.md)

## Mount an iPhone 11

Use the [9 × 5 pan](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/) and [11 × 5 × 9 twin tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/). The [installation guide](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/#iphone-11-mounting-example) lists the extra hardware for the [case and front adapters](source_file/iphone11/). Use external M6 hex bolts with 10 mm flats and 4 mm head height throughout. The M3 screws are countersunk.

The 164 mm case takes a 0.5 mm shim at each attachment point, giving 2 mm between the case and follower housing. The adapters raise the phone one row above the pivot. At 50° the closest corner bolt clears the frame by 3.0 mm. The [full rotation check](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/iphone11_checks.json) gives **0.485 mm** of nominal clearance above the base plane. The closest stop is 290° (−70°), where a corner bolt passes over the base. Check actual print tolerances and cable routing before turning the phone.

## Choose a size

The longer pan adds one 15 mm row at each end. The taller tilt adds both rows at the bottom, raising the bearing axis by 30 mm. Each extended plate adds 10 M6 positions on the 15 mm grid and 26 M3 positions including the frame screws.

Twin width measures the gap between rotating mounting faces. The 15 mm follower hub sits 1.5 mm proud of its 12 mm housing on each face. The inward lip and 9.2 mm locking spacer add 10.7 mm to the base length, giving 85.7 mm for 5 units, 115.7 mm for 7 units and 175.7 mm for 11 units. All three bases work at either height.

The twin tilt locks on the right. On the left, the 105 mm version uses the frame from the 12 mm OOBB 6810 holder. The 135 mm version uses the extended frame on both sides. Both use the same 15 mm free hub. When upgrading from the flush 12 mm hub, change the base and the two free hub halves together. The previous 81 mm base is archived in the [compact tilt history](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_105_depth/history/DEVELOPMENT.md).

| [5-unit tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_135_depth/stacked.scad) | [7-unit tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_135_depth/stacked.scad) | [11-unit tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/stacked.scad) | [Single upright](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/stacked.scad) |
| --- | --- | --- | --- |
| [![Compact tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_135_depth/stacked.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_135_depth/stacked.scad) | [![7-unit tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_135_depth/stacked.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_135_depth/stacked.scad) | [![Wide tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/stacked.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/stacked.scad) | [![Single upright](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/stacked.png)](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/stacked.scad) |

## Shared bearing module

The [smooth half of the 7 × 5 pan](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/3dpr_front.stl) and all 105 mm tilt uprights use the second frame half from the standard 12 mm OOBB 6810 holder. Only the [dotted half](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/3dpr_back.stl) is specific to the lock. The 9 × 5 pan and tall tilt use the same end pattern on their respective outlines. Each twin tilt uses two identical smooth outer halves.

The four M3 × 12 countersunk screws sit 4 mm from the ends and 45 mm apart across the plate. Insert one diagonal pair from each face. If upgrading from the previous locking frame, change both halves together. The two M6 side bolts remain 60 mm apart and 7.5 mm above the bottom edge.

The smooth half has the standard 65.4 mm bearing seat. The dotted half keeps the tighter 65.2 mm seat and a solid band under the indexing sockets. The innermost M3 holes on the smooth side stop at this band.

The 36 stops are spaced 10° apart. Each 5 mm socket is 1.25 mm deep, cut from a sphere of radius 3.125 mm. Six 4.2 mm wide bumps on the yellow clip rise 1.05 mm from a sphere of radius 2.625 mm. These shallow caps preserve the wider openings with half the depth.

The yellow clip is 7 mm thick. Seat the M6 × 25 hex bolt flush in the 4 mm recess. A round M6 hole passes through the remaining 3 mm. Thread the first nut against the underside, then back it off just enough to align the flats. The full clip outline fits into the black spacer. The nut slides in the hex guide below the recess. A second nut sits inside the black wheel.

The 9.2 mm black spacer leaves 0.1 mm above the fully released clip. Allow 9.6 mm below the pan plus room to turn the wheel. Loosen it about 1.1 turns to change the angle.

[![The wheel side and the clamp side of the same upright](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/both_faces.png)](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/both_faces.scad)

[![Exploded locking bolt, sliding M6 nut, yellow clip and wheel](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/drive_exploded.png)](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/drive_exploded.scad)

[Exploded pan](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/exploded.png) · [Exploded twin tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_135_depth/exploded.png) · [Exploded single tilt](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/exploded.png)

[Black spacer and yellow clip](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/hub_rear.png) · [Hub CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/hub_rear.scad) · [Rounded stop detail](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/track_detail.png) · [Track CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/track_detail.scad) · [Lock cutaway](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/lock_section.png) · [Section CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/lock_section.scad)

[![Wheel-side bolt recesses before fitting the wheel](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/hub_front.png)](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/hub_front.scad)

The five M6 positions form two perpendicular rows of three. Each has a Ø12.8 mm counterbore in the 5.6 mm deep cross. The flat floors have Ø6.5 mm through-holes. Hold the loose nuts by their flats and tighten the M6 × 25 pan mounting hex bolts before fitting the pan wheel.

The seven M3 through holes include four row midpoints at half pitch and three corners. The twin base uses all five pan mounts. The single base uses the outer pair on either side of its upright. Set `pan_angle` and `tilt_angle` in the combined assembly to multiples of 10°. The follower hub uses two M3 × 12 countersunk screws in recessed seats, one from each face.

Align the flat bottom faces before tightening the horizontal bolts. The single tilt has one foot on each side of the upright. The slots for the side nuts open through the top and bottom of the plate. Hold the nuts in place while tightening. The twin uses four horizontal M6 × 25 hex bolts. The single uses two M6 × 55 hex bolts through the base. The 5-unit base has 21 M6 and 34 M3 holes. The 7-unit base has 31 M6 and 60 M3 holes. The 11-unit base has 51 M6 and 112 M3 holes. Together the two single-tilt feet have 14 M6 and 24 M3 holes. Each M3 bore has a continuous wall through the full plate thickness. These totals include the base mounting holes. Check clearance for the fastener heads and the payload at the intended angle.

| 5-unit base | 7-unit base | 11-unit base | Single base |
| --- | --- | --- | --- |
| [![Compact twin base](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_135_depth/base.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_135_depth/3dpr_base.scad) | [![7-unit twin base](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_135_depth/base.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_135_depth/3dpr_base.scad) | [![Wide twin base](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/base.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/3dpr_base.scad) | [![Single base](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/base.png)](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/3dpr_base.scad) |

## Project files

| Location | Contents |
| --- | --- |
| [parts_source](parts_source/) | Taxonomy records from populate |
| [parts](parts/) | One folder per design with the materialised record, complete models, print plates and illustrated steps |
| [Example piece](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/part_1/) | One numbered folder per physical print with SCAD, STL, preview, piece record and README |
| [Example assembly](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/assembly/) | Printable PDF, offline HTML, inventory, manifest, render files and step cards |
| [navigation_oobb](navigation_oobb/) | Taxonomy paths back to the design files |
| [output/main](output/main/) | Combined Bambu Studio projects, plate index and slice records |
| [source_file](source_file/) | Shared CAD, print profiles, logo and phone assets |

## Rebuild

Run `python action_make_all.py` from this folder with the OOBB v5, OOMP v5, Roboclick, SVG and project_base dependencies on the Python path. Use OpenSCAD with Manifold, Blender 5 and Bambu Studio. Python packages include PyYAML, numpy, trimesh, scipy, manifold3d, shapely, filelock, Pillow, ReportLab, svglib and PyMuPDF. Run `python working_assembly.py` to refresh the numbered pieces, books and READMEs from existing CAD. Set `BLENDER_EXE` or `BAMBU_STUDIO_EXE` if needed. The template's SolidCraft route is disabled for all ten modules. Run `python working_phone.py` to rebuild the phone example, collision check, Blender scene and main image from the local meshes.

Edit [populate](working_oomp_populate.py) and the [bearing](source_file/bearing.scad) and [assembly](source_file/assembly.scad) modules. Set a short `development_note` before regenerating. Run `python action_make_scad_no_stl.py` to capture a design step. Each change saves self-contained print, assembly and exploded SCAD files under the same revision number. Identical builds keep the current number. The separate history movie launchers are optional. Use `python -c "import action_make_all as a; a.main(make_movie=True)"` to include them with FFmpeg, resvg-py and Blender.

The CAD and instructions are AI-generated. This revision has not been printed or load tested.
