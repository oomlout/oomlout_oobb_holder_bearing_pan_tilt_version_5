# 6810 pan and tilt build notes

Edit [one definition per design](config/part_details/). The [populate stage](working_populate.py) reads the catalogue order, mechanism parameters and plate positions. [The shared recipe](working_oomp_populate.py) resolves the geometry and checks the permanent print numbers. [Materialization](working_oomp.py) writes one full OOMP identity per assembly.

From the root run `python action_make_all.py` to rebuild CAD, standalone prints, sliced projects, fit checks, renders, illustrated guides, navigation and READMEs. The [build guide](BUILD_GUIDE.md) lists the required software and dependencies. Preserve the 12-step offset sequence, two handed saddles, two independent locks and the optional phone mounting checks.

For documentation-only changes run `python action_generate_readmes.py` with both the existing PDFs and their page previews present. Use the full build for changed geometry. Run `python -m pytest -q tests` and `python action_check_viewers.py` with Playwright Chromium installed. Repeat the browser check with `--live` after deploying.

## Per-design build notes

- [Pan · 7 × 5](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/README_AI.md) · 105 × 75 mm plate with a centred bearing
- [Twin tilt · 5 × 5 × 7](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_105_depth/README_AI.md) · 75 mm opening · 52.5 mm pivot height
- [Twin tilt · 7 × 5 × 7](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_105_depth/README_AI.md) · 105 mm opening · 52.5 mm pivot height
- [Twin tilt · 11 × 5 × 7](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_105_depth/README_AI.md) · 165 mm opening · 52.5 mm pivot height
- [Single tilt · 5 × 5 × 7](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/README_AI.md) · Two feet, one locking upright · 52.5 mm pivot height
- [Pan · 9 × 5](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/README_AI.md) · 135 × 75 mm plate with a centred bearing
- [Twin tilt · 5 × 5 × 9](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_135_depth/README_AI.md) · 75 mm opening · 82.5 mm pivot height
- [Twin tilt · 7 × 5 × 9](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_135_depth/README_AI.md) · 105 mm opening · 82.5 mm pivot height
- [Twin tilt · 11 × 5 × 9](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/README_AI.md) · 165 mm opening · 82.5 mm pivot height
- [Single tilt · 5 × 5 × 9](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/README_AI.md) · Two feet, one locking upright · 82.5 mm pivot height
- [Pan · 5 × 5](parts/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_5_height_12_depth/README_AI.md) · 75 × 75 mm · four M6 corner holes
- [Pan · 5 × 6](parts/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth/README_AI.md) · 75 × 90 mm · one extra row at one end
- [Pan · 5 × 6 for 2020 extrusion](parts/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth_2020_extrusion/README_AI.md) · 75 × 90 mm · rail centre 48 mm from the bearing axis
- [90° T · two 5 × 5 locks](parts/oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth/README_AI.md) · Two 6810 bearings · independent 10° stops · centred upright
- [90° offset · two 5 × 5 locks](parts/oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth_offset_30_mm/README_AI.md) · 30 mm forward · full turn for a flat attachment
