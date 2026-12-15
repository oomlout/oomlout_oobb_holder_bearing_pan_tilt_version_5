# OOBB development

Use [3dpr.scad](../3dpr.scad) for the current design. Numbered files are historical and can contain known defects.

The date records when the snapshot was saved. Reconstructed entries describe earlier work.

Run [make_animation.py](make_animation.py) to regenerate the STL and PNG views and the three separate Blender scenes and movies for the print layout, assembled design and exploded design.

| Print | Assembly | Exploded | Origin | Change |
| --- | --- | --- | --- | --- |
| [3dpr_1.scad](3dpr/3dpr_1.scad) | [Generated](assembled/assembled_1.scad) | [Generated](exploded/exploded_1.scad) | Generated | Split 6810 carriers and keyed through hubs. |
| [3dpr_2.scad](3dpr/3dpr_2.scad) | [Generated](assembled/assembled_2.scad) | [Generated](exploded/exploded_2.scad) | Generated | Added the 72-position face lock, guided three-tooth latch and knurled M6 wheel. |
| [3dpr_3.scad](3dpr/3dpr_3.scad) | [Generated](assembled/assembled_3.scad) | [Generated](exploded/exploded_3.scad) | Generated | Recessed the pan underside, thickened the tilt socket walls and added pocket bridges. |
| [3dpr_4.scad](3dpr/3dpr_4.scad) | [Generated](assembled/assembled_4.scad) | [Generated](exploded/exploded_4.scad) | Generated | Reversed the drive, enclosed the jam nuts and added a black 12 mm capped wheel and twin-guide yellow kick. |
| [3dpr_5.scad](3dpr/3dpr_5.scad) | [Generated](assembled/assembled_5.scad) | [Generated](exploded/exploded_5.scad) | Generated | Separated the fasteners and jam nuts in the exploded view and showed the M6 thread and retainer loading order. |
| [3dpr_6.scad](3dpr/3dpr_6.scad) | [Generated](assembled/assembled_6.scad) | [Generated](exploded/exploded_6.scad) | Generated | Moved indexing into the housing and the drive into the hub. Lowered the tilt axis and opened the short bolt seats. |
| [3dpr_7.scad](3dpr/3dpr_7.scad) | [Generated](assembled/assembled_7.scad) | [Generated](exploded/exploded_7.scad) | Generated | Separated the wider yellow kicks on the second tilt bed and cleared the purge tower. |
| [3dpr_8.scad](3dpr/3dpr_8.scad) | [Generated](assembled/assembled_8.scad) | [Generated](exploded/exploded_8.scad) | Generated | Moved the nut slot between the guides to support both pins during printing. |
| [3dpr_9.scad](3dpr/3dpr_9.scad) | [Generated](assembled/assembled_9.scad) | [Generated](exploded/exploded_9.scad) | Generated | Recessed all 72 stops beyond the 6810 seat. One nut in the kick secures an open thumbwheel. |
| [3dpr_10.scad](3dpr/3dpr_10.scad) | [Generated](assembled/assembled_10.scad) | [Generated](exploded/exploded_10.scad) | Generated | Recessed the wheel, bolt and sliding nut inside the hub. Moved the 36 hemispherical stops out to a 35.1 mm radius. |
| [3dpr_11.scad](3dpr/3dpr_11.scad) | [Generated](assembled/assembled_11.scad) | [Generated](exploded/exploded_11.scad) | Generated | Moved the lock to 45 degrees. Added crossed M6 channels, M3 mounting holes, perimeter holes and a centred single upright option. |
| [3dpr_12.scad](3dpr/3dpr_12.scad) | [Generated](assembled/assembled_12.scad) | [Generated](exploded/exploded_12.scad) | Generated | Adjusted the mounting recess for clearance under the centred upright. |

See [development.json](development.json) for UTC capture times and SHA-256 hashes.
