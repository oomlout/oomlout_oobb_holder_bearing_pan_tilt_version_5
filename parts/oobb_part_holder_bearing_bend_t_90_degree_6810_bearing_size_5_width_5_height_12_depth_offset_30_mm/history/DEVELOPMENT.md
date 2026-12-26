# OOBB development

Use [3dpr.scad](../3dpr.scad) for the current design. Numbered files are historical and can contain known defects.

The date records when the snapshot was saved. Reconstructed entries describe earlier work.

Run [make_animation.py](make_animation.py) to regenerate the STL and PNG views and the three separate Blender scenes and movies for the print layout, assembled design and exploded design.

| Print | Assembly | Exploded | Origin | Change |
| --- | --- | --- | --- | --- |
| [3dpr_1.scad](3dpr/3dpr_1.scad) | [Generated](assembled/assembled_1.scad) | [Generated](exploded/exploded_1.scad) | Generated | Move the upright to the front edge. Key the two bolt heads clear of the rotating lock. |
| [3dpr_2.scad](3dpr/3dpr_2.scad) | [Generated](assembled/assembled_2.scad) | [Generated](exploded/exploded_2.scad) | Generated | Print a handed saddle on each bed with both front hex pockets facing the payload. |
| [3dpr_3.scad](3dpr/3dpr_3.scad) | [Generated](assembled/assembled_3.scad) | [Generated](exploded/exploded_3.scad) | Generated | Show both hubs before joining them and separate saddle placement, base bolts, upright and rear nuts. |
| [3dpr_4.scad](3dpr/3dpr_4.scad) | [Generated](assembled/assembled_4.scad) | [Generated](exploded/exploded_4.scad) | Generated | Seat the bearing inserts before fitting the spacers. Show the four stages of the offset joint. |

See [development.json](development.json) for UTC capture times and SHA-256 hashes.
