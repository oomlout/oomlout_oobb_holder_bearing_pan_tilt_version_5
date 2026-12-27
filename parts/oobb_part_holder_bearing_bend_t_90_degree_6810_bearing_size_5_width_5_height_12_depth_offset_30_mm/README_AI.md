# 90° offset · two 5 × 5 locks

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth_offset_30_mm/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth_offset_30_mm/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth_offset_30_mm`

Input | Value
---|---
`mechanism` | `bend_t_90_degree`
`length` | `5`
`width` | `5`
`height` | `5`
`parameters.index_degrees` | `10`
`parameters.squeeze` | `0.2`
`parameters.fit` | `0.0`
`parameters.axial_play` | `0.0`
`parameters.development_note` | `Seat the bearing inserts before fitting the spacers. Show the four stages of the offset joint.`
`parameters.offset_rise` | `55.5`
`parameters.bend_offset` | `30`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth_offset_30_mm"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = [
    '3dpr.scad',
    'part_1/3dpr.scad',
    'part_2/3dpr.scad',
    'part_3/3dpr.scad',
    'part_4/3dpr.scad',
    'part_5/3dpr.scad',
    'part_6/3dpr.scad',
    'part_7/3dpr.scad',
    'part_8/3dpr.scad',
    'part_9/3dpr.scad',
    'part_10/3dpr.scad',
    'part_11/3dpr.scad',
    'part_12/3dpr.scad',
    'part_13/3dpr.scad',
    'part_14/3dpr.scad',
    'part_15/3dpr.scad',
    'part_16/3dpr.scad',
]
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

After editing the definition, run this in the project Python environment. A selected build can also refresh shared outputs.

~~~python
from action_make_all import main
main(filter='oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth_offset_30_mm')
~~~

**Check the result** — Check the hub, 6810 seats and stop positions in checks.json where supplied. Dry-fit the lock and verify travel at both limits.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Fit checks](checks.json) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 16 indexed pieces](part_1/)
<!-- workshop:end -->

30 mm forward · full turn for a flat attachment

[Editable definition](../../config/part_details/oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth_offset_30_mm/working.yaml) · [Resolved geometry](working.yaml) · [Clearance checks](checks.json) · [Build instructions](../../README_AI.md)

The second axis is 30 mm forward. Keep the right saddle on plate 1 and the mirrored left saddle on plate 2. The inserts enter before the spacers. Keep the payload outside the hardware count and check both wheels independently.

The 10° index uses a 1.1 mm release travel. The nominal split is 0.2 mm. Confirm the bearing fit on a print.

The [plate index](plates.yaml) covers 2 plates and 16 printed pieces. Keep these piece numbers independent of plate order. The [guide](assembly/assembly_manifest.json) has 12 steps. See the [hardware inventory](assembly/parts.csv).

| Piece | Function | Plate | First step |
| --- | --- | ---: | ---: |
| [P1](part_1/) | Indexed rear housing | 1 | 1 |
| [P2](part_2/) | Smooth outer half | 1 | 3 |
| [P3](part_3/) | Bearing insert | 1 | 4 |
| [P4](part_4/) | Front cover | 1 | 6 |
| [P5](part_5/) | Yellow kick | 1 | 7 |
| [P6](part_6/) | Black thumbwheel | 1 | 8 |
| [P7](part_7/) | Black spacer | 1 | 5 |
| [P8](part_8/) | Right offset saddle | 1 | 9 |
| [P9](part_9/) | Second indexed rear housing | 2 | 1 |
| [P10](part_10/) | Second smooth outer half | 2 | 3 |
| [P11](part_11/) | Second bearing insert | 2 | 4 |
| [P12](part_12/) | Second front cover | 2 | 6 |
| [P13](part_13/) | Second yellow kick | 2 | 7 |
| [P14](part_14/) | Second black thumbwheel | 2 | 8 |
| [P15](part_15/) | Second black spacer | 2 | 5 |
| [P16](part_16/) | Left offset saddle | 2 | 9 |
