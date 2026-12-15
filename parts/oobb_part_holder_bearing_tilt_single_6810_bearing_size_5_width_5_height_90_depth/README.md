# Single tilt · 5 × 5 × 6

A single 75 mm wide upright sits on the centreline of a 75 × 75 × 9 mm base. The two pan fasteners remain accessible from above. Use socket heads no taller than 6 mm. With the heads seated, the kick clears them by 0.6 mm at its closest indexed position. The tilt axis is 45 mm above the bottom of the base and the overall height is 90 mm. The upright feet sit in a 0.8 mm step. The bolt tips extend 0.5 mm beyond the nuts in the open notches. Check the 0.5 mm gap above the base at the bottom of the swing.

Each upright has four additional M6 holes around the housing. Fit the payload screws through the two 11.7 mm wide rounded channels on the front face. Allow 8.4 mm under the head plus the thread engagement your payload needs. Leave the thumbwheel accessible on the nut side.

Viewed from the front at zero, the yellow lock sits 45° left of vertical. The recessed wheel sits behind it on the nut face. Two perpendicular rows of three M6 holes share the centre. The other three corners carry M3 through holes. All use the 15 mm grid.

[![Assembled mechanism](assembled.png)](assembly.scad)

[Editable print project](working.3mf) · [Print source](3dpr.scad) · [Assembly](assembly.scad) · [Exploded CAD](exploded.scad) · [SCAD history](history/DEVELOPMENT.md)

## Print

Print the [complete layout](3dpr.stl) once. The 3MF uses a 0.4 mm nozzle, 0.2 mm layers and four walls. Check the 36 hemispherical sockets and remove loose strands before fitting the latch.

| Piece | Copies | Individual files |
| --- | ---: | --- |
| Back | 1 | [SCAD](3dpr_back.scad) · [STL](3dpr_back.stl) |
| Indexed housing | 1 | [SCAD](3dpr_front.scad) · [STL](3dpr_front.stl) |
| Base | 1 | [SCAD](3dpr_base.scad) · [STL](3dpr_base.stl) |
| Insert | 1 | [SCAD](3dpr_insert.scad) · [STL](3dpr_insert.stl) |
| Front cover | 1 | [SCAD](3dpr_dial.scad) · [STL](3dpr_dial.stl) |
| Teal drive retainer | 1 | [SCAD](3dpr_retainer.scad) · [STL](3dpr_retainer.stl) |
| Yellow kick | 1 | [SCAD](3dpr_latch.scad) · [STL](3dpr_latch.stl) |
| Black thumbwheel | 1 | [SCAD](3dpr_wheel.scad) · [STL](3dpr_wheel.stl) |

## Hardware

- 1 × 6810 bearing, 50 × 65 × 7 mm
- 4 × M3 × 12 countersunk screws for the housing
- 3 × M3 × 16 countersunk screws for the front cover and retainer
- 7 × M3 nuts
- 1 × M4 × 12 fully threaded hex bolt for each lock, 0.7 mm pitch, head 7 mm across flats and 2.8 mm high
- 1 × M4 nut, 7 mm across flats and 3.2 mm thick, one per sliding stem
- 2 × M6 × 12 socket screws and 2 × M6 nuts for the feet
- 2 × M6 × 30 socket screws for mounting the base to the pan

## Assembly

[![Exploded mechanism](exploded.png)](exploded.scad)

1. [Step 1](step_01.scad) · Place the rear housing half with its bearing seat up.
2. [Step 2](step_02.scad) · Seat the 50 × 65 × 7 mm 6810 bearing.
3. [Step 3](step_03.scad) · Close the housing with the dimpled face out. Fit four M3 × 12 countersunk screws and nuts per bearing.
4. [Step 4](step_04.scad) · Seat three M3 nuts in the rear retainer. Feed the black wheel through the notch from the insert side with its flange against the insert.
5. [Step 5](step_05.scad) · Align the M3 holes of the insert with the retainer nuts. Feed the insert through the bearing from inside.
6. [Step 6](step_06.scad) · Align the front cover with the diagonal lock opening. Fit three M3 × 16 countersunk screws through to the retainer nuts.
7. [Step 7](step_07.scad) · Fit the M4 nut into the outer side of the yellow stem. Slide the keyed stem into the upper-left opening on the flat face.
8. [Step 8](step_08.scad) · Feed the M4 × 12 hex bolt through the flush wheel into the stem nut. Start the thread and turn the wheel until all six domes seat.
9. [Step 9](step_09.scad) · Seat the upright on the centre step with the yellow lock upper left on the front and the wheel on the nut face. Fit two M6 × 12 screws from underneath and tighten the nuts in the side notches.
10. [Mount to pan](step_10.scad) · Centre the base over the five pads. Fit two M6 × 30 socket screws from above, one on each side of the upright, 15 mm from the centre.

[Combined assembly](stacked.scad) · [Rendered assembly](stacked.png)

## Adjust the angle

Support the moving part. Reach through the notch and turn the black wheel anticlockwise about 2.3 turns, pressing the hex head gently towards the kick. Check that all six domes clear their sockets. Release both sides of the twin tilt before moving it. Align the next 10° stop and tighten clockwise by hand.

The wheel flange sits between the rear retainer and the insert. A single M4 nut slides with the yellow stem inside the insert. During release the nut reaches 9.7 mm from the rear of the 12 mm housing. The screw tip reaches 11 mm. Avoid unscrewing it completely because the kick and bolt can come free.

The 36 hemispherical sockets sit on a 35.1 mm radius. Each 1.25 mm radius socket accepts a 1.05 mm radius dome. This leaves a 1.35 mm gap to the outside of the 6810 bearing. The full housing face remains between adjacent sockets. Check the fit on a print before relying on the rounded stops under load.

The [mesh checks](checks.json) test aligned and halfway positions. Verify bearing play, tool access and tooth engagement on a print before applying a load. Hardware in the CAD is simplified. Payload and external mounting hardware are application-specific.
