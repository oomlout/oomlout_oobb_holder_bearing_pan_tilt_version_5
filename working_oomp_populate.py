from pathlib import Path

from oomp_populate_helper import build_oomp_id, write_extras

import yaml


def manual_part(option, index):
    from webserver.config_app import TAXONOMY_FIELD_COUNT, taxonomy_key
    from webserver.services.taxonomy_builder import slugify
    part = dict(option)
    keys = [taxonomy_key(level) for level in range(1, TAXONOMY_FIELD_COUNT + 1)]
    # Taxonomy segments become folder names in write_extras.
    for key in keys:
        if part.get(key):
            part[key] = slugify(part[key])

    if not any(part.get(key) for key in keys):
        if part.get("type_name") == "hole_cover":
            segments = ["oobb", "part", "hole_cover"]
            for field in ("diameter", "depth", "hole_top_diameter"):
                if part.get(field) is not None:
                    segments.append(f"{slugify(part[field])}_mm_{field}")
        else:
            segments = ["manual", f"entry_{index}"]
        part.update(zip(keys, segments))

    if part.get("type_name") == "hole_cover":
        part.setdefault("oobb_type", "hole_cover")
    return part


def mechanisms(**kwargs):
    pitch = kwargs.get("pitch", 15)
    width = kwargs.get("width", 7)
    height = kwargs.get("pan_height", 5)
    side_width = height
    across = kwargs.get("tilt_across", 7)
    narrow = kwargs.get("single_across", 5)
    tall = width
    step = kwargs.get("index_degrees", 10)
    ball_r = kwargs.get("ball_r", 2.10)
    socket_r = kwargs.get("socket_r", 2.50)
    # Specify the opening radius and rise independently. R is the parent
    # sphere radius of the spherical cap, not its footprint on the plate.
    ball_h = kwargs.get("ball_h", ball_r/2)
    socket_h = kwargs.get("socket_h", socket_r/2)
    ball_curve = (ball_r**2 + ball_h**2)/(2*ball_h)
    socket_curve = (socket_r**2 + socket_h**2)/(2*socket_h)
    travel = kwargs.get("travel", round(ball_h + 0.05, 3))
    pocket_floor = kwargs.get("pocket_floor", 1.0)
    head_height = kwargs.get("head_height", 4.0)
    clip_web = kwargs.get("clip_web", 3.0)
    kick_depth = head_height + clip_web
    spacer_height = kwargs.get("spacer_height", round(pocket_floor + kick_depth + travel + 0.1, 3))
    defaults = dict(
        bearing_size="6810", pitch=pitch, index_degrees=step,
        plate_width=width, plate_height=height, axis_z=width*pitch/2,
        base_depth=kwargs.get("base_depth", 12),
        foot=kwargs.get("foot", 2*pitch), anchor_z=kwargs.get("anchor_z", pitch/2),
        mount_seat=kwargs.get("mount_seat", 4), mount_length=kwargs.get("mount_length", 25),
        recess_depth=kwargs.get("recess_depth", 5.6), clearance_radius=kwargs.get("clearance_radius", 6.4),
        tab_seat=kwargs.get("tab_seat", 7.5), anchor_length=kwargs.get("anchor_length", 25),
        wheel_radius=kwargs.get("wheel_radius", 6.0), grip_radius=kwargs.get("grip_radius", 16.4),
        shoulder=kwargs.get("shoulder", 0.8), overhang=kwargs.get("overhang", True),
        wheel_depth=kwargs.get("wheel_depth", 9.6), nut_seat=kwargs.get("nut_seat", 5.6),
        drive_length=kwargs.get("drive_length", 25), drive_angle=kwargs.get("drive_angle", 45),
        station=kwargs.get("station", 17.9), shoe_clearance=kwargs.get("shoe_clearance", 0.80),
        kick_depth=kick_depth, retainer_depth=kwargs.get("retainer_depth", 4.4),
        pocket_floor=pocket_floor, travel=travel, hub_radius=kwargs.get("hub_radius", 27.25),
        head_height=head_height, clip_web=clip_web, key_nut_height=kwargs.get("key_nut_height",5),
        guide_clearance=kwargs.get("guide_clearance",0.14), floor_gap=kwargs.get("floor_gap",0.2),
        outer_play=kwargs.get("outer_play", 0.10),
        detent_radius=kwargs.get("detent_radius", 34.4), ball_r=ball_r,
        socket_r=socket_r, ball_h=ball_h, socket_h=socket_h,
        ball_curve=ball_curve, socket_curve=socket_curve,
        head_radius=kwargs.get("head_radius", 5.85), pad_top=kwargs.get("pad_top", round(12 + spacer_height, 3)),
        fit=kwargs.get("fit", 0.0), axial_play=kwargs.get("axial_play", 0.0),
        document_oobb_development=kwargs.get("document_oobb_development", True),
        development_note=kwargs.get("development_note", "Keep the full exterior M6 grid by centring the M3 frame screws half a pitch above the new flat joint."),
        run_scad=True, run_solidcraft=False, taxonomy_1="oobb", taxonomy_2="part",
        taxonomy_3="holder", taxonomy_4="bearing",
        taxonomy_6="6810_bearing_size",
    )
    pan = []
    pan.append(piece("back", 1, -56, 36))
    pan.append(piece("front", 1, 56, 36))
    pan.append(piece("insert", 1, -79, -40))
    pan.append(piece("dial", 1, -14, -40))

    pan.append(piece("latch", 1, 43, -40))
    pan.append(piece("wheel", 1, 91, -40))

    pan.append(piece("retainer", 1, 0, -106))

    tilt = []
    tilt.append(piece("plain_back", 1, -56, 42, "left"))
    tilt.append(piece("plain_front", 1, -56, -42, "left"))
    tilt.append(piece("back", 1, 56, 42, "right"))
    tilt.append(piece("front", 1, 56, -42, "right"))
    tilt.append(piece("base", 1, 0, -120))
    tilt.append(piece("plain_inner", 2, -68, 35, "left"))
    tilt.append(piece("plain_outer", 2, -68, -35, "left"))
    tilt.append(piece("retainer", 2, 0, 35, "right"))
    tilt.append(piece("insert", 2, 0, -35, "right"))
    tilt.append(piece("dial", 2, 67, 35, "right"))
    tilt.append(piece("latch", 2, 65, -23, "right"))
    tilt.append(piece("wheel", 2, 65, -64, "right"))

    single = []
    single.append(piece("back", 1, -56, 45))
    single.append(piece("front", 1, 56, 45))
    single.append(piece("nut_foot", 1, -52, -42))
    single.append(piece("bolt_foot", 1, -52, -42))
    single.append(piece("insert", 1, 19, -34))
    single.append(piece("dial", 1, 80, -34))
    single.append(piece("retainer", 1, 16, -98))
    single.append(piece("latch", 1, 59, -83))
    single.append(piece("wheel", 1, 96, -78))

    steps = []
    steps.append("Place the dimpled rear housing half with the sockets down and the bearing seat up.")
    steps.append("Seat the 50 × 65 × 7 mm 6810 bearing.")
    steps.append("Fit the smooth front housing half. Fit four M3 × 12 countersunk screws and nuts per bearing.")
    steps.append("Press three M3 nuts down to the shoulders in the hex pockets on the raised face of the black spacer.")
    steps.append("Feed the insert through the bearing from the indexed side and align the spacer holes.")
    steps.append("Place the black cover over the insert. Fit three M3 × 16 countersunk screws through to the black spacer. Keep the nuts seated against the flats while tightening.")
    steps.append("Seat the fully threaded M6 × 25 hex bolt flush in the yellow clip. Thread an M6 nut against the 3 mm web. Back off only enough to align its flats with the black hex guide (less than one sixth of a turn). Slide the nut into the guide and the clip into the outline recess, domes towards the sockets.")
    steps.append("Seat the second M6 nut in the outer hex pocket of the black wheel. Hold the clip down and turn the wheel clockwise until the shoulder seats against the cover and the domes engage.")
    pan_steps = steps.copy()
    pan_steps[5] += " Before fitting the wheel, fasten the tilt base through the black spacer. Use M6 × 25 socket screws. Hold the loose nuts by their flats while tightening."
    steps[5] += " Use the same pan insert. Seat payload nuts in the crossed channels before fitting the wheel, or use M6 hex heads from this side."
    tilt_steps = steps.copy()
    tilt_steps[1] = "Seat one 50 × 65 × 7 mm 6810 bearing in each frame."
    tilt_steps[0] = "Place the plain left and indexed right inner frames with their bearing seats up. Only the right side has indexing sockets."
    tilt_steps[2] = "Fit the matching outer frames. Use four M3 × 12 countersunk screws and nuts per frame. Alternate the head faces on the plain holder."
    tilt_steps[3] += " This spacer belongs only on the right."
    tilt_steps[4] += " On the left, seat the inner half of the standard hub in the bearing."
    tilt_steps[5] += " On the left, fit the other standard hub half with two M3 × 12 countersunk screws and nuts from opposite faces."
    tilt_steps.append("Stand the free 6810 holder on the left and the locking pan unit on the right with its wheel outside. Align the flat bottom edges with the underside of the base. Use the two outer holes in the lowest row on each plate. Fit four M6 × 25 socket screws from the outside into the nuts in the base windows.")
    single_steps = steps.copy()
    single_steps.append("Stand one 7 × 5 pan unit on its flat short end between the two feet. Place the foot with nut windows on the yellow side and the bolt foot on the wheel side. Align the bottom faces. Hold the M6 nuts in the open through-slots and insert two M6 × 55 socket screws horizontally from the wheel side.")
    pan_steps[4] += " Place one M6 nut on each required flat seat in the black crossed channels. Use all five for the twin base or only the two on the horizontal axis for the single base. Keep the nuts seated until the base screws are threaded."
    pan_steps[7] += " Turn the pan over with the raised black face on top."
    ddict_parts = []
    ddict_parts.append(dict(defaults, oobb_type="pan", width=width, height=height, depth=12, pieces=pan, steps=pan_steps,
                            taxonomy_5="pan", taxonomy_7=f"{width}_width", taxonomy_8=f"{height}_height", taxonomy_9="12_depth"))
    ddict_parts.append(dict(defaults, oobb_type="tilt", width=side_width, height=across, depth=tall*pitch, pieces=tilt, steps=tilt_steps,
                            taxonomy_5="tilt", taxonomy_7=f"{side_width}_width", taxonomy_8=f"{across}_height", taxonomy_9=f"{tall*pitch}_depth"))
    ddict_parts.append(dict(defaults, oobb_type="tilt", single=True, anchor_length=kwargs.get("single_anchor_length", 55), tab_seat=kwargs.get("single_tab_seat", 6),
                            width=side_width, height=narrow, depth=tall*pitch,
                            pieces=single, steps=single_steps, taxonomy_5="tilt_single",
                            taxonomy_7=f"{side_width}_width", taxonomy_8=f"{narrow}_height", taxonomy_9=f"{tall*pitch}_depth"))
    return ddict_parts


def piece(role, plate, x, y, side=""):
    slot = 3 if role == "latch" else 2 if role in ("base", "nut_foot", "bolt_foot", "front", "back", "plain_front", "plain_back") else 1
    return dict(role=role, plate=plate, x=x, y=y, side=side, slot=slot)


def main(**kwargs):
    parts = mechanisms(**kwargs)
    manual = Path("working_manual.yaml")
    options = []
    if manual.exists() and yaml.safe_load(manual.read_bytes()) not in (None, {}, {"options": []}):
        from webserver.services.source_writer import load_manual_options
        options = load_manual_options(manual)
    for index, option in enumerate(options, start=1):
        parts.append(manual_part(option, index))

    for part in parts:
        if part.get("oobb_type"):
            details = {"run_scad": True, "run_solidcraft": False}
            details.update({key: value for key, value in part.items() if key != "oobb_details"})
            details.update(part.get("oobb_details", {}))
            part["oobb_details"] = details

    import working_oomp_populate_extra_detail
    working_oomp_populate_extra_detail.main(extras=parts)
    write_extras(parts)


if __name__ == "__main__":
    main()
