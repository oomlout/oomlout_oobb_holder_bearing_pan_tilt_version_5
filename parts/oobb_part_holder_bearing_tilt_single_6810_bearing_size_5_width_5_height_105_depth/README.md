# Single tilt · 5 × 5 × 7

One upright fits over the 15 mm centre key that joins the two wings of the 75 × 75 mm base. Use socket heads up to 6 mm tall for the two pan screws. The 12 mm plate has 14 M6 and 26 M3 through-holes, including the pan mounts. The M6 × 55 screws enter from the side, 6 mm above the bottom. The open nut slots run through both faces of the plate. Hold the nuts while tightening. The tips extend 0.5 mm past the nuts. The locking upright uses the same seven printed parts as the pan. The bearing centre is 52.5 mm above the bottom. The overall height is 105 mm. Reuse the earlier 90 mm version’s base. Fit payload hardware before installing the wheel. The black channels on the locking side accept M6 nuts or hex heads. On the locking side allow 11.2 mm from the bottom of each hex seat to the mounting face, plus the thread engagement your payload needs.

The 9.2 mm black spacer has straight M6 holes and three hexagonal M3 nut seats. Each nut seat has two 0.2 mm overhang steps at the screw hole. The yellow clamp stands 8 mm above the housing when locked and 9.1 mm when released. The 32.8 mm black grip extends 1.8 mm past the bearing rim and rises 9.6 mm above the black cover. Two rows of three M6 holes share the centre. Four M3 holes sit at the row midpoints and three at the free corners. Use adjacent holes as alternatives where heads would overlap.

[![Assembled mechanism](assembled.png)](assembly.scad)

[Editable print project](working.3mf) · [Print source](3dpr.scad) · [Assembly](assembly.scad) · [Exploded CAD](exploded.scad) · [SCAD history](history/DEVELOPMENT.md)

## Print

Print the [complete layout](3dpr.stl) once. The 3MF uses a 0.4 mm nozzle, 0.2 mm layers and four walls. Print the wheel with the wide face down and the yellow piece with its open bolt-head pocket down. Both hex recesses use two 0.2 mm bridge layers. Check the 36 shallow spherical sockets and remove loose strands before fitting the latch.

| Piece | Copies | Individual files |
| --- | ---: | --- |
| Indexed rear housing | 1 | [SCAD](3dpr_back.scad) · [STL](3dpr_back.stl) |
| Front housing | 1 | [SCAD](3dpr_front.scad) · [STL](3dpr_front.stl) |
| Base | 1 | [SCAD](3dpr_base.scad) · [STL](3dpr_base.stl) |
| Insert | 1 | [SCAD](3dpr_insert.scad) · [STL](3dpr_insert.stl) |
| Front cover | 1 | [SCAD](3dpr_dial.scad) · [STL](3dpr_dial.stl) |
| Black spacer | 1 | [SCAD](3dpr_retainer.scad) · [STL](3dpr_retainer.stl) |
| Yellow kick | 1 | [SCAD](3dpr_latch.scad) · [STL](3dpr_latch.stl) |
| Black thumbwheel | 1 | [SCAD](3dpr_wheel.scad) · [STL](3dpr_wheel.stl) |

## Hardware

- 1 × 6810 bearing, 50 × 65 × 7 mm
- 4 × M3 × 12 countersunk screws for the housing halves and any free hub
- 3 × M3 × 16 countersunk screws for the lock cover and black spacer
- 7 × M3 nuts
- 1 × M6 × 25 hex bolt, fully threaded, 1 mm pitch, head 10 mm across flats and 4 mm high
- 2 × M6 nuts, 10 mm across flats and 5 mm thick, one under the clip and one in the wheel
- 2 × M6 × 55 socket screws and 2 × M6 nuts for the side joints
- 2 × M6 × 20 socket screws for mounting the base to the pan

## Assembly

[![Exploded mechanism](exploded.png)](exploded.scad)

1. [Step 1](step_01.scad) · Place the dimpled rear housing half with the sockets down and the bearing seat up.
2. [Step 2](step_02.scad) · Seat the 50 × 65 × 7 mm 6810 bearing.
3. [Step 3](step_03.scad) · Fit the smooth front housing half. Fit four M3 × 12 countersunk screws and nuts per bearing.
4. [Step 4](step_04.scad) · Press three M3 nuts down to the shoulders in the hex pockets on the raised face of the black spacer.
5. [Step 5](step_05.scad) · Feed the insert through the bearing from the indexed side and align the spacer holes.
6. [Step 6](step_06.scad) · Place the black cover over the insert. Fit three M3 × 16 countersunk screws through to the black spacer. Keep the nuts seated against the flats while tightening. Use the same pan insert. Seat payload nuts in the crossed channels before fitting the wheel, or use M6 hex heads from this side.
7. [Step 7](step_07.scad) · Seat the fully threaded M6 × 25 hex bolt flush in the yellow clip. Thread an M6 nut against the 3 mm web. Back off only enough to align its flats with the black hex guide (less than one sixth of a turn). Slide the nut into the guide and the clip into the outline recess, domes towards the sockets.
8. [Step 8](step_08.scad) · Seat the second M6 nut in the outer hex pocket of the black wheel. Hold the clip down and turn the wheel clockwise until the shoulder seats against the cover and the domes engage.
9. [Step 9](step_09.scad) · Stand one 7 × 5 pan unit on its notched short end. Lower it over the central 15 mm key between the two halves of the base. Hold the M6 nuts in the open through-slots and insert two M6 × 55 socket screws horizontally from the wheel side.
10. [Mount to pan](step_10.scad) · Centre the base over the five mounting points. Fit two M6 × 20 socket screws from above, one on each side of the upright, 15 mm from the centre.

[Combined assembly](stacked.scad) · [Rendered assembly](stacked.png)

[![Base, side windows and centre key](base.png)](3dpr_base.scad)

[![Black wheel and yellow clamp faces](both_faces.png)](both_faces.scad)

## Adjust the angle

Support the load. Turn the black wheel anticlockwise about 1.1 turns, viewed from the wheel. If the clamp stays seated, gently press the recessed bolt tip towards the yellow face. The twin tilt has one wheel on the right. The left hub turns freely. Align the next 10° stop and tighten clockwise by hand.

The M6 × 25 bolt head sits flush in a 4 mm deep hex recess. The remaining 3 mm of yellow material has a round M6 clearance hole. The black spacer has an 8.4 mm deep recess matching the entire clip outline. At its floor the first M6 nut enters a sliding hex guide that continues into the insert. This nut still engages 3.7 mm of the guide when released.

The 9.6 mm wheel turns a second nut in its 5.6 mm deep hex recess. The wheel rests on the flat black cover with 0.8 mm clearance beneath the rim. The bolt tip stays 0.6 mm inside the wheel when locked, with 3.9 mm thread engagement after release.

The larger 4.2 mm bumps stand 1.05 mm high. The matching 5 mm sockets are 1.25 mm deep. Their parent sphere radii are 2.625 and 3.125 mm. Allow for light contact on release. The nominal clearances are 0.05 mm over the housing and 0.1 mm under a flat payload.

The locking 6810 insert measures 50 mm across. Its seat is 7 mm deep and 65.2 mm across. The insert and depth match the OOBB 6810 holder. The tighter housing gives 0.1 mm radial clearance. Check the fit of one set before printing multiples.

The [mesh checks](checks.json) test aligned and halfway positions. Verify bearing play, tool access and tooth engagement on a print before applying a load. Hardware in the CAD is simplified. Payload and external mounting hardware are application-specific.
