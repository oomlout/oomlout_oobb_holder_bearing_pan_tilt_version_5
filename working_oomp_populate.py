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
    side_width = kwargs.get("tilt_width", 5)
    across = kwargs.get("tilt_across", 7)
    narrow = kwargs.get("single_across", 5)
    tall = kwargs.get("tilt_height", 6)
    step = kwargs.get("index_degrees", 10)
    defaults = dict(
        bearing_size="6810", pitch=pitch, index_degrees=step,
        axis_z=kwargs.get("axis_z", 45), base_depth=kwargs.get("base_depth", 9),
        foot=kwargs.get("foot", 31), anchor_length=kwargs.get("anchor_length", 12),
        wheel_radius=kwargs.get("wheel_radius", 6.15), flange_radius=kwargs.get("flange_radius", 7.1),
        wheel_depth=kwargs.get("wheel_depth", 6.2), head_seat=kwargs.get("head_seat", 3.4),
        drive_length=kwargs.get("drive_length", 12), drive_angle=kwargs.get("drive_angle", 45),
        station=kwargs.get("station", 18.55), guide_radius=kwargs.get("guide_radius", 11.3),
        kick_top=kwargs.get("kick_top", 16.8), retainer_depth=kwargs.get("retainer_depth", 4.4),
        stem_radius=kwargs.get("stem_radius", 5.3), nut_z=kwargs.get("nut_z", 4.9),
        detent_radius=kwargs.get("detent_radius", 35.1), ball_r=kwargs.get("ball_r", 1.05),
        socket_r=kwargs.get("socket_r", 1.25), ledge=kwargs.get("ledge", 0.8),
        head_radius=kwargs.get("head_radius", 5.85), pad_top=kwargs.get("pad_top", 27.5),
        fit=kwargs.get("fit", 0.16), axial_play=kwargs.get("axial_play", 0.16),
        document_oobb_development=kwargs.get("document_oobb_development", True),
        development_note=kwargs.get("development_note", "Adjusted the mounting recess for clearance under the centred upright."),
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
    for side, x in (("left", -43), ("right", 43)):
        tilt.append(piece("back", 1, x, 45, side))
        tilt.append(piece("front", 1, x, -45, side))
        tilt.append(piece("retainer", 1, x, -122, side))
    tilt.append(piece("base", 2, -53, 50))
    tilt.append(piece("insert", 2, -76, -48, "left"))
    tilt.append(piece("insert", 2, -13, -48, "right"))
    tilt.append(piece("dial", 2, 50, 65, "left"))
    tilt.append(piece("dial", 2, 50, 0, "right"))

    tilt.append(piece("latch", 2, 46, -46, "left"))
    tilt.append(piece("latch", 2, 46, -76, "right"))
    tilt.append(piece("wheel", 2, -83, -111, "left"))
    tilt.append(piece("wheel", 2, -48, -111, "right"))


    single = []
    single.append(piece("back", 1, -50, 45))
    single.append(piece("front", 1, 40, 45))
    single.append(piece("base", 1, -52, -42))
    single.append(piece("insert", 1, 19, -34))
    single.append(piece("dial", 1, 80, -34))
    single.append(piece("retainer", 1, 7, -93))
    single.append(piece("latch", 1, 59, -83))
    single.append(piece("wheel", 1, 94, -84))

    steps = []
    steps.append("Place the rear housing half with its bearing seat up.")
    steps.append("Seat the 50 × 65 × 7 mm 6810 bearing.")
    steps.append("Close the housing with the dimpled face out. Fit four M3 × 12 countersunk screws and nuts per bearing.")
    steps.append("Seat three M3 nuts in the rear retainer. Feed the black wheel through the notch from the insert side with its flange against the insert.")
    steps.append("Align the M3 holes of the insert with the retainer nuts. Feed the insert through the bearing from inside.")
    steps.append("Align the front cover with the diagonal lock opening. Fit three M3 × 16 countersunk screws through to the retainer nuts.")
    steps.append("Fit the M4 nut into the outer side of the yellow stem. Slide the keyed stem into the upper-left opening on the flat face.")
    steps.append("Feed the M4 × 12 hex bolt through the flush wheel into the stem nut. Start the thread and turn the wheel until all six domes seat.")
    tilt_steps = steps.copy()
    tilt_steps.append("Face the wheels inward. Fit four M6 × 12 socket screws from below and tighten the nuts in the open side notches.")
    single_steps = steps.copy()
    single_steps.append("Seat the upright on the centre step with the yellow lock upper left on the front and the wheel on the nut face. Fit two M6 × 12 screws from underneath and tighten the nuts in the side notches.")
    pan_steps = steps.copy()
    pan_steps[4] = "Seat five M6 nuts in the flats at the bottom of the crossed rear channels before closing it against the retainer. " + steps[4]
    ddict_parts = []
    ddict_parts.append(dict(defaults, oobb_type="pan", width=width, height=height, depth=12, pieces=pan, steps=pan_steps,
                            taxonomy_5="pan", taxonomy_7=f"{width}_width", taxonomy_8=f"{height}_height", taxonomy_9="12_depth"))
    ddict_parts.append(dict(defaults, oobb_type="tilt", width=side_width, height=across, depth=tall*pitch, pieces=tilt, steps=tilt_steps,
                            taxonomy_5="tilt", taxonomy_7=f"{side_width}_width", taxonomy_8=f"{across}_height", taxonomy_9=f"{tall*pitch}_depth"))
    ddict_parts.append(dict(defaults, oobb_type="tilt", single=True, mount_seat=kwargs.get("single_mount_seat",2.1),
                            width=side_width, height=narrow, depth=tall*pitch,
                            pieces=single, steps=single_steps, taxonomy_5="tilt_single",
                            taxonomy_7=f"{side_width}_width", taxonomy_8=f"{narrow}_height", taxonomy_9=f"{tall*pitch}_depth"))
    return ddict_parts


def piece(role, plate, x, y, side=""):
    slot = 3 if role == "latch" else 2 if role in ("base", "front", "back", "retainer") else 1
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
