# OOBB development

Use [3dpr.scad](../3dpr.scad) for the current design. Numbered files are historical and can contain known defects.

The date records when the snapshot was saved. Reconstructed entries describe earlier work.

Run [make_animation.py](make_animation.py) to regenerate the STL and PNG views and the three separate Blender scenes and movies for the print layout, assembled design and exploded design.

| Print | Assembly | Exploded | Origin | Change |
| --- | --- | --- | --- | --- |
| [3dpr_1.scad](3dpr/3dpr_1.scad) | [Generated](assembled/assembled_1.scad) | [Generated](exploded/exploded_1.scad) | Generated | Twin widths measure the usable payload opening between rotating faces. Include the locking spacer in the base length. |
| [3dpr_2.scad](3dpr/3dpr_2.scad) | [Generated](assembled/assembled_2.scad) | [Generated](exploded/exploded_2.scad) | Generated | External M6 hex heads. Longer pan ends grow equally, taller tilt frames grow below the bearing. |
| [3dpr_3.scad](3dpr/3dpr_3.scad) | [Generated](assembled/assembled_3.scad) | [Generated](exploded/exploded_3.scad) | Generated | Fit the 15 mm free hub in the 12 mm casing and lengthen the base to preserve the opening. |
| [3dpr_4.scad](3dpr/3dpr_4.scad) | [Generated](assembled/assembled_4.scad) | [Generated](exploded/exploded_4.scad) | Generated | Use the standard 6810 smooth half and alternating diagonal M3 fixings. Keep the tighter seat on the dotted half. |
| [3dpr_5.scad](3dpr/3dpr_5.scad) | [Generated](assembled/assembled_5.scad) | [Generated](exploded/exploded_5.scad) | Generated | Raise the black outer cap above the 4.8 mm thumbwheel. Move the drive outward and open five straight M6 bores. |
| [3dpr_6.scad](3dpr/3dpr_6.scad) | [Generated](assembled/assembled_6.scad) | [Generated](exploded/exploded_6.scad) | Generated | Restore the recessed M6 seats and full thumbwheel. Hold the close-fitting yellow lock with two curved flexures on the M3 hub screws. |
| [3dpr_7.scad](3dpr/3dpr_7.scad) | [Generated](assembled/assembled_7.scad) | [Generated](exploded/exploded_7.scad) | Generated | Carry the full 7 mm yellow lock around the OOBB holes to both M3 nut guides. Cut a matching pocket in the black spacer. |
| [3dpr_8.scad](3dpr/3dpr_8.scad) | [Generated](assembled/assembled_8.scad) | [Generated](exploded/exploded_8.scad) | Generated | Extend the solid yellow lock to the hub rim, carry the corner M3 bores through it and widen the black M6 lands to 2.1 mm. |
| [3dpr_9.scad](3dpr/3dpr_9.scad) | [Generated](assembled/assembled_9.scad) | [Generated](exploded/exploded_9.scad) | Generated | Relieve the rear housing and inner hub joints by one print layer so the fasteners clamp both bearing rings. |

See [development.json](development.json) for UTC capture times and SHA-256 hashes.
