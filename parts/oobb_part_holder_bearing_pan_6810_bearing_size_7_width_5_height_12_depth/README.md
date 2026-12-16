# Pan · 7 × 5

The 105 × 75 × 12 mm housing has 14 full-pitch exterior M6 holes, including the outer pair used to mount the plate upright. Mount the tilt on the flat black spacer 21.2 mm above the underside. The black insert seats the M6 nuts. The wheel needs 9.6 mm below the housing plus room for fingers. Attach the base before fitting the pan wheel so you can hold each nut while tightening.

The crossed recess on the wheel face is 5.6 mm deep. Each position has a 12.8 mm diameter counterbore and a round 6.5 mm clearance hole. Each 5 mm thick M6 nut sits 0.6 mm below the face. The nuts can turn, so hold them by the flats during assembly.

The 9.2 mm black spacer has straight M6 holes and three hexagonal M3 nut seats. Each nut seat has two 0.2 mm overhang steps at the screw hole. The yellow clamp stands 8 mm above the housing when locked and 9.1 mm when released. The 32.8 mm black grip extends 1.8 mm past the bearing rim and rises 9.6 mm above the black cover. Two rows of three M6 holes share the centre. Four M3 holes sit at the row midpoints and three at the free corners. Use adjacent holes as alternatives where heads would overlap.

[![Assembled mechanism](assembled.png)](assembly.scad)

[Editable print project](working.3mf) · [Print source](3dpr.scad) · [Assembly](assembly.scad) · [Exploded CAD](exploded.scad) · [SCAD history](history/DEVELOPMENT.md)

## Print

Print the [complete layout](3dpr.stl) once. The 3MF uses a 0.4 mm nozzle, 0.2 mm layers and four walls. Print the wheel with the wide face down and the yellow piece with its open bolt-head pocket down. Both hex recesses use two 0.2 mm bridge layers. Check the 36 shallow spherical sockets and remove loose strands before fitting the latch.

| Piece | Copies | Individual files |
| --- | ---: | --- |
| Indexed rear housing | 1 | [SCAD](3dpr_back.scad) · [STL](3dpr_back.stl) |
| Front housing | 1 | [SCAD](3dpr_front.scad) · [STL](3dpr_front.stl) |
| Insert | 1 | [SCAD](3dpr_insert.scad) · [STL](3dpr_insert.stl) |
| Front cover | 1 | [SCAD](3dpr_dial.scad) · [STL](3dpr_dial.stl) |
| Yellow kick | 1 | [SCAD](3dpr_latch.scad) · [STL](3dpr_latch.stl) |
| Black thumbwheel | 1 | [SCAD](3dpr_wheel.scad) · [STL](3dpr_wheel.stl) |
| Black spacer | 1 | [SCAD](3dpr_retainer.scad) · [STL](3dpr_retainer.stl) |

## Hardware

- 1 × 6810 bearing, 50 × 65 × 7 mm
- 4 × M3 × 12 countersunk screws for the housing halves and any free hub
- 3 × M3 × 16 countersunk screws for the lock cover and black spacer
- 7 × M3 nuts
- 1 × M6 × 25 hex bolt, fully threaded, 1 mm pitch, head 10 mm across flats and 4 mm high
- 2 × M6 nuts, 10 mm across flats and 5 mm thick, one under the clip and one in the wheel
- 2 × M6 nuts for the single base or 5 × M6 nuts for the twin base, 10 mm across flats and 5 mm thick

## Assembly

[![Exploded mechanism](exploded.png)](exploded.scad)

1. [Step 1](step_01.scad) · Place the dimpled rear housing half with the sockets down and the bearing seat up.
2. [Step 2](step_02.scad) · Seat the 50 × 65 × 7 mm 6810 bearing.
3. [Step 3](step_03.scad) · Fit the smooth front housing half. Fit four M3 × 12 countersunk screws and nuts per bearing.
4. [Step 4](step_04.scad) · Press three M3 nuts down to the shoulders in the hex pockets on the raised face of the black spacer.
5. [Step 5](step_05.scad) · Feed the insert through the bearing from the indexed side and align the spacer holes. Place one M6 nut on each required flat seat in the black crossed channels. Use all five for the twin base or only the two on the horizontal axis for the single base. Keep the nuts seated until the base screws are threaded.
6. [Step 6](step_06.scad) · Place the black cover over the insert. Fit three M3 × 16 countersunk screws through to the black spacer. Keep the nuts seated against the flats while tightening. Before fitting the wheel, fasten the tilt base through the black spacer. Use M6 × 25 socket screws. Hold the loose nuts by their flats while tightening.
7. [Step 7](step_07.scad) · Seat the fully threaded M6 × 25 hex bolt flush in the yellow clip. Thread an M6 nut against the 3 mm web. Back off only enough to align its flats with the black hex guide (less than one sixth of a turn). Slide the nut into the guide and the clip into the outline recess, domes towards the sockets.
8. [Step 8](step_08.scad) · Seat the second M6 nut in the outer hex pocket of the black wheel. Hold the clip down and turn the wheel clockwise until the shoulder seats against the cover and the domes engage. Turn the pan over with the raised black face on top.

[![Open wheel-side bolt recesses](hub_front.png)](hub_front.scad)

[![Yellow clamp in the black spacer](hub_rear.png)](hub_rear.scad)

[![Exploded lock](drive_exploded.png)](drive_exploded.scad)

[![Section through the clip, sliding key nut and wheel nut](lock_section.png)](lock_section.scad)

## Adjust the angle

Support the load. Turn the black wheel anticlockwise about 1.1 turns, viewed from the wheel. If the clamp stays seated, gently press the recessed bolt tip towards the yellow face. The twin tilt has one wheel on the right. The left hub turns freely. Align the next 10° stop and tighten clockwise by hand.

The M6 × 25 bolt head sits flush in a 4 mm deep hex recess. The remaining 3 mm of yellow material has a round M6 clearance hole. The black spacer has an 8.4 mm deep recess matching the entire clip outline. At its floor the first M6 nut enters a sliding hex guide that continues into the insert. This nut still engages 3.7 mm of the guide when released.

The 9.6 mm wheel turns a second nut in its 5.6 mm deep hex recess. The wheel rests on the flat black cover with 0.8 mm clearance beneath the rim. The bolt tip stays 0.6 mm inside the wheel when locked, with 3.9 mm thread engagement after release.

The larger 4.2 mm bumps stand 1.05 mm high. The matching 5 mm sockets are 1.25 mm deep. Their parent sphere radii are 2.625 and 3.125 mm. Allow for light contact on release. The nominal clearances are 0.05 mm over the housing and 0.1 mm under a flat payload.

The locking 6810 insert measures 50 mm across. Its seat is 7 mm deep and 65.2 mm across. The insert and depth match the OOBB 6810 holder. The tighter housing gives 0.1 mm radial clearance. Check the fit of one set before printing multiples.

The [mesh checks](checks.json) test aligned and halfway positions. Verify bearing play, tool access and tooth engagement on a print before applying a load. Hardware in the CAD is simplified. Payload and external mounting hardware are application-specific.
