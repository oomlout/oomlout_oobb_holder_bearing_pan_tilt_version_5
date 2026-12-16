# Twin tilt · 5 × 7 × 7

The right side locks. The free left side takes an unchanged 7 × 5 OOBB 6810 holder (12 mm thick). Its bearing seat is 65.4 mm across. If you have a standard holder, omit the two free frame halves and both free hub pieces. The uprights bolt flush to the ends of an 81 × 75 mm base. The width across both housings is 105 mm and the inward mounting faces are 71.8 mm apart. Keep the payload clear of the fixed frame with a washer or a boss inside the rotating hub.

The 12 mm base has 21 M6 and 38 M3 through-holes, including the pan mounts. The M6 × 25 side bolts use the outer holes in the bottom row, 60 mm apart and 7.5 mm above the bottom. Hold the nuts in their open windows while tightening. Each bolt extends 0.5 mm beyond its nut. Use the new base parts with this bolt pattern. The locking upright shares all seven printed parts with the pan. Its axis is 52.5 mm above the bottom and its total height is 105 mm. For payload hardware allow 15.6 mm from the floor of the wheel-side recess to the mounting face, plus the thread engagement needed.

The crossed recess on the wheel face is 5.6 mm deep. Each position has a 12.8 mm diameter counterbore and a round 6.5 mm clearance hole. Each 5 mm thick M6 nut sits 0.6 mm below the face. The nuts can turn, so hold them by the flats during assembly.

The 9.2 mm black spacer has straight M6 holes and three hexagonal M3 nut seats. Each nut seat has two 0.2 mm overhang steps at the screw hole. The yellow clamp stands 8 mm above the housing when locked and 9.1 mm when released. The 32.8 mm black grip extends 1.8 mm past the bearing rim and rises 9.6 mm above the black cover. Two rows of three M6 holes share the centre. Four M3 holes sit at the row midpoints and three at the free corners. Use adjacent holes as alternatives where heads would overlap.

[![Assembled mechanism](assembled.png)](assembly.scad)

[Editable print project](working.3mf) · [Print source](3dpr.scad) · [Assembly](assembly.scad) · [Exploded CAD](exploded.scad) · [SCAD history](history/DEVELOPMENT.md)

## Print

[Bed 1](3dpr_plate_1.stl) · [Bed 2](3dpr_plate_2.stl). Print each bed once. The [complete layout](3dpr.stl) shows both beds side by side. The 3MF uses a 0.4 mm nozzle, 0.2 mm layers and four walls. Print the wheel with the wide face down and the yellow piece with its open bolt-head pocket down. Both hex recesses use two 0.2 mm bridge layers. Check the 36 shallow spherical sockets and remove loose strands before fitting the latch.

| Piece | Copies | Individual files |
| --- | ---: | --- |
| Free inner frame | 1 | [SCAD](3dpr_plain_back.scad) · [STL](3dpr_plain_back.stl) |
| Free outer frame | 1 | [SCAD](3dpr_plain_front.scad) · [STL](3dpr_plain_front.stl) |
| Indexed rear housing | 1 | [SCAD](3dpr_back.scad) · [STL](3dpr_back.stl) |
| Front housing | 1 | [SCAD](3dpr_front.scad) · [STL](3dpr_front.stl) |
| Base | 1 | [SCAD](3dpr_base.scad) · [STL](3dpr_base.stl) |
| Free inner hub | 1 | [SCAD](3dpr_plain_inner.scad) · [STL](3dpr_plain_inner.stl) |
| Free outer hub | 1 | [SCAD](3dpr_plain_outer.scad) · [STL](3dpr_plain_outer.stl) |
| Black spacer | 1 | [SCAD](3dpr_retainer.scad) · [STL](3dpr_retainer.stl) |
| Insert | 1 | [SCAD](3dpr_insert.scad) · [STL](3dpr_insert.stl) |
| Front cover | 1 | [SCAD](3dpr_dial.scad) · [STL](3dpr_dial.stl) |
| Yellow kick | 1 | [SCAD](3dpr_latch.scad) · [STL](3dpr_latch.stl) |
| Black thumbwheel | 1 | [SCAD](3dpr_wheel.scad) · [STL](3dpr_wheel.stl) |

## Hardware

- 2 × 6810 bearing, 50 × 65 × 7 mm
- 10 × M3 × 12 countersunk screws for the housing halves and any free hub
- 3 × M3 × 16 countersunk screws for the lock cover and black spacer
- 13 × M3 nuts
- 1 × M6 × 25 hex bolt, fully threaded, 1 mm pitch, head 10 mm across flats and 4 mm high
- 2 × M6 nuts, 10 mm across flats and 5 mm thick, one under the clip and one in the wheel
- 4 × M6 × 25 socket screws and 4 × M6 nuts for the side joints
- 5 × M6 × 25 socket screws for mounting the base to the pan

## Assembly

[![Exploded mechanism](exploded.png)](exploded.scad)

1. [Step 1](step_01.scad) · Place the plain left and indexed right inner frames with their bearing seats up. Only the right side has indexing sockets.
2. [Step 2](step_02.scad) · Seat one 50 × 65 × 7 mm 6810 bearing in each frame.
3. [Step 3](step_03.scad) · Fit the matching outer frames. Use four M3 × 12 countersunk screws and nuts per frame. Alternate the head faces on the plain holder.
4. [Step 4](step_04.scad) · Press three M3 nuts down to the shoulders in the hex pockets on the raised face of the black spacer. This spacer belongs only on the right.
5. [Step 5](step_05.scad) · Feed the insert through the bearing from the indexed side and align the spacer holes. On the left, seat the inner half of the standard hub in the bearing.
6. [Step 6](step_06.scad) · Place the black cover over the insert. Fit three M3 × 16 countersunk screws through to the black spacer. Keep the nuts seated against the flats while tightening. Use the same pan insert. Seat payload nuts in the crossed channels before fitting the wheel, or use M6 hex heads from this side. On the left, fit the other standard hub half with two M3 × 12 countersunk screws and nuts from opposite faces.
7. [Step 7](step_07.scad) · Seat the fully threaded M6 × 25 hex bolt flush in the yellow clip. Thread an M6 nut against the 3 mm web. Back off only enough to align its flats with the black hex guide (less than one sixth of a turn). Slide the nut into the guide and the clip into the outline recess, domes towards the sockets.
8. [Step 8](step_08.scad) · Seat the second M6 nut in the outer hex pocket of the black wheel. Hold the clip down and turn the wheel clockwise until the shoulder seats against the cover and the domes engage.
9. [Step 9](step_09.scad) · Stand the free 6810 holder on the left and the locking pan unit on the right with its wheel outside. Align the flat bottom edges with the underside of the base. Use the two outer holes in the lowest row on each plate. Fit four M6 × 25 socket screws from the outside into the nuts in the base windows.
10. [Mount to pan](step_10.scad) · With the pan wheel removed, align the five holes in the crossed base recess with the black pan spacer. Fit five M6 × 25 socket screws from above. Hold the nuts in the pan while tightening, then fit its wheel.

[Combined assembly](stacked.scad) · [Rendered assembly](stacked.png)

[![Flat base with open nut windows](base.png)](3dpr_base.scad)

## Adjust the angle

Support the load. Turn the black wheel anticlockwise about 1.1 turns, viewed from the wheel. If the clamp stays seated, gently press the recessed bolt tip towards the yellow face. The twin tilt has one wheel on the right. The left hub turns freely. Align the next 10° stop and tighten clockwise by hand.

The M6 × 25 bolt head sits flush in a 4 mm deep hex recess. The remaining 3 mm of yellow material has a round M6 clearance hole. The black spacer has an 8.4 mm deep recess matching the entire clip outline. At its floor the first M6 nut enters a sliding hex guide that continues into the insert. This nut still engages 3.7 mm of the guide when released.

The 9.6 mm wheel turns a second nut in its 5.6 mm deep hex recess. The wheel rests on the flat black cover with 0.8 mm clearance beneath the rim. The bolt tip stays 0.6 mm inside the wheel when locked, with 3.9 mm thread engagement after release.

The larger 4.2 mm bumps stand 1.05 mm high. The matching 5 mm sockets are 1.25 mm deep. Their parent sphere radii are 2.625 and 3.125 mm. Allow for light contact on release. The nominal clearances are 0.05 mm over the housing and 0.1 mm under a flat payload.

The locking 6810 insert measures 50 mm across. Its seat is 7 mm deep and 65.2 mm across. The insert and depth match the OOBB 6810 holder. The tighter housing gives 0.1 mm radial clearance. Check the fit of one set before printing multiples.

The [mesh checks](checks.json) test aligned and halfway positions. Verify bearing play, tool access and tooth engagement on a print before applying a load. Hardware in the CAD is simplified. Payload and external mounting hardware are application-specific.
