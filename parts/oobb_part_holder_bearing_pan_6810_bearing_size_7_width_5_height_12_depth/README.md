# Pan · 7 × 5

The 105 × 75 × 12 mm housing has 22 exterior M6 holes. The five raised pads finish 27.5 mm above its underside. The two rounded nut channels meet at the centre. Push each nut into the deeper hex seat so it cannot turn. The rear retainer projects 4.4 mm below the housing. Leave access underneath to turn the wheel.

Viewed from the front at zero, the yellow lock sits 45° left of vertical. The recessed wheel sits behind it on the nut face. Two perpendicular rows of three M6 holes share the centre. The other three corners carry M3 through holes. All use the 15 mm grid.

[![Assembled mechanism](assembled.png)](assembly.scad)

[Editable print project](working.3mf) · [Print source](3dpr.scad) · [Assembly](assembly.scad) · [Exploded CAD](exploded.scad) · [SCAD history](history/DEVELOPMENT.md)

## Print

Print the [complete layout](3dpr.stl) once. The 3MF uses a 0.4 mm nozzle, 0.2 mm layers and four walls. Check the 36 hemispherical sockets and remove loose strands before fitting the latch.

| Piece | Copies | Individual files |
| --- | ---: | --- |
| Back | 1 | [SCAD](3dpr_back.scad) · [STL](3dpr_back.stl) |
| Indexed housing | 1 | [SCAD](3dpr_front.scad) · [STL](3dpr_front.stl) |
| Insert | 1 | [SCAD](3dpr_insert.scad) · [STL](3dpr_insert.stl) |
| Front cover | 1 | [SCAD](3dpr_dial.scad) · [STL](3dpr_dial.stl) |
| Yellow kick | 1 | [SCAD](3dpr_latch.scad) · [STL](3dpr_latch.stl) |
| Black thumbwheel | 1 | [SCAD](3dpr_wheel.scad) · [STL](3dpr_wheel.stl) |
| Teal drive retainer | 1 | [SCAD](3dpr_retainer.scad) · [STL](3dpr_retainer.stl) |

## Hardware

- 1 × 6810 bearing, 50 × 65 × 7 mm
- 4 × M3 × 12 countersunk screws for the housing
- 3 × M3 × 16 countersunk screws for the front cover and retainer
- 7 × M3 nuts
- 1 × M4 × 12 fully threaded hex bolt for each lock, 0.7 mm pitch, head 7 mm across flats and 2.8 mm high
- 1 × M4 nut, 7 mm across flats and 3.2 mm thick, one per sliding stem
- 5 × M6 nuts, 10 mm across flats and 5 mm thick, for the tilt base

## Assembly

[![Exploded mechanism](exploded.png)](exploded.scad)

1. [Step 1](step_01.scad) · Place the rear housing half with its bearing seat up.
2. [Step 2](step_02.scad) · Seat the 50 × 65 × 7 mm 6810 bearing.
3. [Step 3](step_03.scad) · Close the housing with the dimpled face out. Fit four M3 × 12 countersunk screws and nuts per bearing.
4. [Step 4](step_04.scad) · Seat three M3 nuts in the rear retainer. Feed the black wheel through the notch from the insert side with its flange against the insert.
5. [Step 5](step_05.scad) · Seat five M6 nuts in the flats at the bottom of the crossed rear channels before closing it against the retainer. Align the M3 holes of the insert with the retainer nuts. Feed the insert through the bearing from inside.
6. [Step 6](step_06.scad) · Align the front cover with the diagonal lock opening. Fit three M3 × 16 countersunk screws through to the retainer nuts.
7. [Step 7](step_07.scad) · Fit the M4 nut into the outer side of the yellow stem. Slide the keyed stem into the upper-left opening on the flat face.
8. [Step 8](step_08.scad) · Feed the M4 × 12 hex bolt through the flush wheel into the stem nut. Start the thread and turn the wheel until all six domes seat.

[![Rear of the hub with flush wheel](hub_rear.png)](hub_rear.scad)

[![Exploded lock](drive_exploded.png)](drive_exploded.scad)

[![Section through the single nut and open wheel](lock_section.png)](lock_section.scad)

## Adjust the angle

Support the moving part. Reach through the notch and turn the black wheel anticlockwise about 2.3 turns, pressing the hex head gently towards the kick. Check that all six domes clear their sockets. Release both sides of the twin tilt before moving it. Align the next 10° stop and tighten clockwise by hand.

The wheel flange sits between the rear retainer and the insert. A single M4 nut slides with the yellow stem inside the insert. During release the nut reaches 9.7 mm from the rear of the 12 mm housing. The screw tip reaches 11 mm. Avoid unscrewing it completely because the kick and bolt can come free.

The 36 hemispherical sockets sit on a 35.1 mm radius. Each 1.25 mm radius socket accepts a 1.05 mm radius dome. This leaves a 1.35 mm gap to the outside of the 6810 bearing. The full housing face remains between adjacent sockets. Check the fit on a print before relying on the rounded stops under load.

The [mesh checks](checks.json) test aligned and halfway positions. Verify bearing play, tool access and tooth engagement on a print before applying a load. Hardware in the CAD is simplified. Payload and external mounting hardware are application-specific.
