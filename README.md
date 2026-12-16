# OOBB 6810 pan and tilt

The horizontal pan and the locking tilt upright share seven printed parts. The twin tilt locks on the right. A standard 7 × 5 OOBB 6810 holder fits unchanged on the left. Both tilt versions bolt flat through the two outer holes in the lowest row. The tilt axis is 52.5 mm above the bottom and the upright is 105 mm tall. The new bolt pattern requires the updated base parts.

[![Single upright on pan](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/stacked.png)](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/stacked.scad)

[Four-plate print project](output/main/working.3mf) · [Single assembly](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/stacked.scad) · [Twin assembly](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/stacked.scad)

Print plate 1 for the pan. Add plate 4 for the single upright or plates 2 and 3 for the twin version. Plate 2 contains the teal frames and base. Plate 3 contains the black rotating parts and one yellow clip. If you already have the standard holder, omit the four parts labelled Plain on plates 2 and 3. Plate 4 includes two separate feet.

| Module | Printed pieces | Files |
| --- | ---: | --- |
| [Pan and assembly steps](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/README.md) | 7 | [3MF](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/working.3mf) · [STL](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/3dpr.stl) |
| [Twin tilt and assembly steps](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/README.md) | 12 | [3MF](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/working.3mf) · [STL 1](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/3dpr_plate_1.stl) · [STL 2](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/3dpr_plate_2.stl) |
| [Single tilt and assembly steps](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/README.md) | 9 | [3MF](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/working.3mf) · [STL](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/3dpr.stl) |

[![Twin tilt on pan](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/stacked.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/stacked.scad)

## Shared bearing module

On the locking side, the 50 mm insert and 7 mm seat depth follow the standard OOBB 6810 holder. The housing bore is 65.2 mm, giving 0.1 mm radial clearance. The two side bolts are 60 mm apart and 7.5 mm above the bottom edge.

The 36 stops are spaced 10° apart. Each 5 mm socket is 1.25 mm deep, cut from a sphere of radius 3.125 mm. Six 4.2 mm wide bumps on the yellow clip rise 1.05 mm from a sphere of radius 2.625 mm. These shallow caps preserve the wider openings with half the depth.

The yellow clip is 7 mm thick. Seat the M6 × 25 hex bolt flush in the 4 mm recess. A round M6 hole passes through the remaining 3 mm. Thread the first nut against the underside, then back it off just enough to align the flats. The full clip outline fits into the black spacer. The nut slides in the hex guide below the recess. A second nut sits inside the black wheel.

The 9.2 mm black spacer leaves 0.1 mm above the fully released clip. Allow 9.6 mm below the pan plus room to turn the wheel. Loosen it about 1.1 turns to change the angle.

[![The wheel side and the clamp side of the same upright](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/both_faces.png)](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/both_faces.scad)

[![Exploded locking bolt, sliding M6 nut, yellow clip and wheel](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/drive_exploded.png)](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/drive_exploded.scad)

[Exploded pan](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/exploded.png) · [Exploded twin tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/exploded.png) · [Exploded single tilt](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/exploded.png)

[Black spacer and yellow clip](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/hub_rear.png) · [Hub CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/hub_rear.scad) · [Rounded stop detail](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/track_detail.png) · [Track CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/track_detail.scad) · [Lock cutaway](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/lock_section.png) · [Section CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/lock_section.scad)

[![Wheel-side bolt recesses before fitting the wheel](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/hub_front.png)](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/hub_front.scad)

The five M6 positions form two perpendicular rows of three. Each has a Ø12.8 mm counterbore in the 5.6 mm deep cross. The flat floors have Ø6.5 mm through-holes. Hold the loose nuts by their flats and tighten the M6 × 25 pan mounting screws before fitting the pan wheel.

The seven M3 through holes include four row midpoints at half pitch and three corners. The twin base uses all five pan mounts. The single base uses the outer pair on either side of its upright. Set `pan_angle` and `tilt_angle` in the combined assembly to multiples of 10°. The twin mounting faces are 71.8 mm apart. On the free side keep the payload clear of the frame with a washer or a boss that fits inside the rotating hub.

Align the flat bottom faces before tightening the horizontal bolts. The single tilt has one foot on each side of the upright. The slots for the side nuts open through the top and bottom of the plate. Hold the nuts in place while tightening. The twin uses four horizontal M6 × 25 screws. The single uses two M6 × 55 screws through the base. The twin plate has 21 M6 and 38 M3 holes. Together the two single-tilt feet have 14 M6 and 24 M3 holes. Each M3 bore has a continuous wall through the full plate thickness. These totals include the base mounting holes. Check clearance for the fastener heads and the payload at the intended angle.

| Twin base | Single base |
| --- | --- |
| [![Twin base](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/base.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_105_depth/3dpr_base.scad) | [![Single base](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/base.png)](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/3dpr_base.scad) |

## Rebuild

Run `python action_make_all.py` from this folder with the OOBB v5, OOMP v5, Roboclick, SVG and project_base dependencies on the Python path. Use OpenSCAD with Manifold, Blender 5 and Bambu Studio. Python packages include PyYAML, numpy, trimesh, scipy, manifold3d, shapely, filelock and Pillow. Set `BLENDER_EXE` or `BAMBU_STUDIO_EXE` if needed. The template's SolidCraft route is disabled for all three modules.

Edit [populate](working_oomp_populate.py) and the [bearing](source_file/bearing.scad) and [assembly](source_file/assembly.scad) modules. Set a short `development_note` before regenerating. Run `python action_make_scad_no_stl.py` to capture a design step. Each change saves self-contained print, assembly and exploded SCAD files under the same revision number. Identical builds keep the current number. The separate history movie launchers are optional. Use `python -c "import action_make_all as a; a.main(make_movie=True)"` to include them with FFmpeg, resvg-py and Blender.

The CAD and instructions are AI-generated. This revision has not been printed or load tested.
