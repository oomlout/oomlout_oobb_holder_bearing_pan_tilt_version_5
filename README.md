# OOBB 6810 pan and tilt

Choose a single bearing centred on the pan or a pair of bearings facing each other. Both tilt options use the same 7 × 5 pan. The tilt axis is 45 mm above the bottom of each base.

[![Single upright on pan](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_90_depth/stacked.png)](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_90_depth/stacked.scad)

[Four-plate print project](output/main/working.3mf) · [Single assembly](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_90_depth/stacked.scad) · [Twin assembly](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_90_depth/stacked.scad)

Print plate 1 for the pan. Add plate 4 for the single upright or plates 2 and 3 for the twin version.

| Module | Printed pieces | Files |
| --- | ---: | --- |
| [Pan and assembly steps](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/README.md) | 7 | [3MF](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/working.3mf) · [STL](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/3dpr.stl) |
| [Twin tilt and assembly steps](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_90_depth/README.md) | 15 | [3MF](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_90_depth/working.3mf) · [STL 1](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_90_depth/3dpr_plate_1.stl) · [STL 2](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_90_depth/3dpr_plate_2.stl) |
| [Single tilt and assembly steps](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_90_depth/README.md) | 8 | [3MF](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_90_depth/working.3mf) · [STL](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_90_depth/3dpr.stl) |

[![Twin tilt on pan](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_90_depth/stacked.png)](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_90_depth/stacked.scad)

Each bearing has 36 hemispherical stops at 10° intervals. The yellow lock sits upper left on the front face. Its six domes sit symmetrically around the 45° drive. An M4 × 12 bolt and one M4 nut fit inside the centre insert. Reach the black wheel from the nut side.

[![Exploded single-nut drive and yellow kick](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/drive_exploded.png)](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/drive_exploded.scad)

[Exploded pan](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/exploded.png) · [Exploded twin tilt](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_7_height_90_depth/exploded.png) · [Exploded single tilt](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_90_depth/exploded.png)

[Flush wheel](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/hub_rear.png) · [Hub CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/hub_rear.scad) · [Rounded stop detail](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/track_detail.png) · [Track CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/track_detail.scad) · [Lock cutaway](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/lock_section.png) · [Section CAD](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/lock_section.scad)

The five M6 positions form two perpendicular rows of three. Three extra M3 holes use the remaining corners. The twin base uses all five pan mounts. The single base uses the outer pair on either side of its upright. Set `pan_angle` and `tilt_angle` in the combined assembly to multiples of 10°. The twin mounting faces are 72.2 mm apart. Leave room to turn the wheels through their edge notches and to press each bolt head when loosening. The pan retainer projects 4.4 mm below the housing.

## Rebuild

Run `python action_make_all.py` from this folder with the OOBB v5, OOMP v5, Roboclick, SVG and project_base dependencies on the Python path. Use OpenSCAD with Manifold, Blender 5 and Bambu Studio. Python packages include PyYAML, numpy, trimesh, scipy, manifold3d, shapely, filelock and Pillow. Set `BLENDER_EXE` or `BAMBU_STUDIO_EXE` if needed. The template's SolidCraft route is disabled for all three modules.

Edit [populate](working_oomp_populate.py) and the [bearing](source_file/bearing.scad) and [assembly](source_file/assembly.scad) modules. Set a short `development_note` before regenerating. Run `python action_make_scad_no_stl.py` to capture a design step. Each change saves self-contained print, assembly and exploded SCAD files under the same revision number. Identical builds keep the current number. The separate history movie launchers are optional. Use `python -c "import action_make_all as a; a.main(make_movie=True)"` to include them with FFmpeg, resvg-py and Blender.

The CAD and instructions are AI-generated. No physical prototype or load test has been completed.
