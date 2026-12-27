# Pan · 5 × 6 for 2020 extrusion

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth_2020_extrusion/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth_2020_extrusion/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth_2020_extrusion`

Input | Value
---|---
`mechanism` | `pan`
`length` | `6`
`width` | `5`
`height` | `6`
`parameters.index_degrees` | `10`
`parameters.squeeze` | `0.2`
`parameters.fit` | `0.0`
`parameters.axial_play` | `0.0`
`parameters.development_note` | `Move the end row clear of a 20 mm extrusion across the full lock sweep.`
`parameters.rail_row` | `48.0`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth_2020_extrusion"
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
main(filter='oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth_2020_extrusion')
~~~

**Check the result** — Check the hub, 6810 seats and stop positions in checks.json where supplied. Dry-fit the lock and verify travel at both limits.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Fit checks](checks.json) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 7 indexed pieces](part_1/)
<!-- workshop:end -->

75 × 90 mm · rail centre 48 mm from the bearing axis

[Editable definition](../../config/part_details/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth_2020_extrusion/working.yaml) · [Resolved geometry](working.yaml) · [Clearance checks](checks.json) · [Build instructions](../../README_AI.md)

The 2020 slot centre is 48 mm from the bearing axis. Check clearance through a full turn.

The 10° index uses a 1.1 mm release travel. The nominal split is 0.2 mm. Confirm the bearing fit on a print.

The [plate index](plates.yaml) covers 1 plate and 7 printed pieces. Keep these piece numbers independent of plate order. The [guide](assembly/assembly_manifest.json) has 8 steps. See the [hardware inventory](assembly/parts.csv).

| Piece | Function | Plate | First step |
| --- | --- | ---: | ---: |
| [P1](part_1/) | Indexed rear housing | 1 | 1 |
| [P2](part_2/) | Smooth outer half | 1 | 3 |
| [P3](part_3/) | Bearing insert | 1 | 5 |
| [P4](part_4/) | Front cover | 1 | 6 |
| [P5](part_5/) | Yellow kick | 1 | 7 |
| [P6](part_6/) | Black thumbwheel | 1 | 8 |
| [P7](part_7/) | Black spacer | 1 | 4 |
