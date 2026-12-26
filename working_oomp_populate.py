from pathlib import Path

from oomp_populate_helper import build_oomp_id, write_extras

import yaml


REPO = "https://github.com/oomlout/oomlout_oobb_holder_bearing_pan_tilt_version_5"
PAGES = "https://oomlout.github.io/oomlout_oobb_holder_bearing_pan_tilt_version_5"
DESCRIPTION = ("These 6810 bearing mounts let you pan and tilt an OOBB payload in 10° steps. "
               "Choose a single upright or fit a payload between two uprights with 75, 105 or 165 mm of clear space. "
               "Each design includes OpenSCAD sources, printable STLs, a Bambu Studio project and illustrated assembly instructions.")
CREDITS = ("The frame and thumbwheel build on [Oom Lout](https://github.com/oomlout)'s "
           "[7 × 5 bearing holder](https://github.com/oomlout/oomlout_oobb_part_holder_bearing_version_5/tree/main/parts/oobb_part_holder_bearing_6810_bearing_size_7_width_5_height_12_depth) "
           "and [OOBB clamp](https://github.com/oomlout/oomlout_oobb_holder_clamp_version_5).")


def catalogue_entry(data, **kwargs):
    length = data["plate_width"]
    if data.get("bend_offset"):
        return "90° offset · two 5 × 5 locks", f'{data["bend_offset"]:g} mm forward · full turn for a flat attachment'
    if data.get("bend"):
        return "90° T · two 5 × 5 locks", "Two 6810 bearings · independent 10° stops · centred upright"
    if data.get("rail_row"):
        return "Pan · 5 × 6 for 2020 extrusion", f'75 × 90 mm · rail centre {data["rail_row"]:g} mm from the bearing axis'
    if data["oobb_type"] == "pan":
        title = f"Pan · {data['width']} × {data['height']}"
        detail = {5: "75 × 75 mm · four M6 corner holes",
                  6: "75 × 90 mm · one extra row at one end"}.get(
                      length, f"{length*data['pitch']} × 75 mm plate with a centred bearing")
    else:
        if data.get("single"):
            title = f"Single tilt · 5 × 5 × {length}"
            detail = "Two feet, one locking upright"
        else:
            title = f"Twin tilt · {data['width']} × 5 × {length}"
            detail = f"{data['clear_width_mm']} mm opening"
        detail += f" · {data['axis_z']} mm pivot height"
    return title, detail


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
    bend_offset = kwargs.get("bend_offset", 2*pitch)
    offset_rise = kwargs.get("offset_rise", 55.5)
    width = kwargs.get("width", 7)
    height = kwargs.get("pan_height", 5)
    side_width = height
    openings = kwargs.get("tilt_openings", (5, 7, 11))
    narrow = kwargs.get("single_across", 5)
    compact_pans = kwargs.get("compact_pans", (5, 6))
    lengths = kwargs.get("lengths", (width, width+2))
    follower_depth = kwargs.get("follower_depth", 15)
    follower_lip = (follower_depth-12)/2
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
        station=kwargs.get("station", 17.9), shoe_clearance=kwargs.get("shoe_clearance", 0.22),
        kick_depth=kick_depth, retainer_depth=kwargs.get("retainer_depth", 4.4),
        pocket_floor=pocket_floor, travel=travel, hub_radius=kwargs.get("hub_radius", 27.25),
        head_height=head_height, clip_web=clip_web, key_nut_height=kwargs.get("key_nut_height",5),
        shoe_span=kwargs.get("shoe_span",23.2), hole_land=kwargs.get("hole_land",2.1),
        post_clearance=kwargs.get("post_clearance",0.18),
        guide_clearance=kwargs.get("guide_clearance",0.03), floor_gap=kwargs.get("floor_gap",0.2),
        outer_play=kwargs.get("outer_play", 0.10),
        detent_radius=kwargs.get("detent_radius", 34.4), ball_r=ball_r,
        socket_r=socket_r, ball_h=ball_h, socket_h=socket_h,
        ball_curve=ball_curve, socket_curve=socket_curve,
        head_radius=kwargs.get("head_radius", 5.85), pad_top=kwargs.get("pad_top", round(12 + spacer_height, 3)),
        squeeze=kwargs.get("squeeze", 0.2),
        fit=kwargs.get("fit", 0.0), axial_play=kwargs.get("axial_play", 0.0),
        document_oobb_development=kwargs.get("document_oobb_development", True),
        development_note=kwargs.get("development_note", "Relieve the rear housing and inner hub joints by one print layer so the fasteners clamp both bearing rings."),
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
    tilt.append(piece("wheel", 2, 65, -70, "right"))

    single = []
    single.append(piece("back", 1, -56, 45))
    single.append(piece("front", 1, 56, 45))
    single.append(piece("nut_foot", 1, -52, -42))
    single.append(piece("bolt_foot", 1, -52, -42))
    single.append(piece("insert", 1, 19, -34))
    single.append(piece("dial", 1, 80, -34))
    single.append(piece("retainer", 1, 6, -98))
    single.append(piece("latch", 1, 65, -86))
    single.append(piece("wheel", 1, 106, -78))

    steps = []
    steps.append("Place the dimpled rear housing half with the sockets down and the bearing seat up.")
    steps.append("Seat the 50 × 65 × 7 mm 6810 bearing. Leave the small split gap open as you snug the screws evenly.")
    steps.append("Fit the smooth 6810 half with the bearing recess inward. Use four M3 × 12 countersunk screws. Insert one diagonal pair from the smooth face and the other from the dotted face. Seat the nuts in the opposite hex pockets.")
    steps.append("Seat one M3 nut in the hex pocket opposite the clip recess on the black spacer. Keep both hex guide posts clear.")
    steps.append("Feed the insert through the bearing from the indexed side and align the spacer holes.")
    steps.append("Place the black cover over the insert. Use one M3 × 16 countersunk screw opposite the clip to hold the cover to the spacer. Keep the other two screw holes clear.")
    steps.append("Seat the M6 × 25 hex bolt flush in the yellow lock. Thread a nut against its 3 mm web and back off just enough to align the flats. Slide the lock over both black posts with the bumps facing the sockets. Seat one M3 nut on each post inside the yellow cutout. Fit two M3 × 20 countersunk screws from the cover. Check the lock slides freely.")
    steps.append("Seat the second M6 nut in the outer hex pocket of the black wheel. Hold the clip down and turn the wheel clockwise until the shoulder seats against the cover and the domes engage. To release, loosen about 1.1 turns and press the recessed bolt tip inward.")
    pan_steps = steps.copy()
    pan_steps[7] = ("If adding a tilt, first check that the lock slides freely. Fit the base through the black spacer with M6 × 25 hex bolts. Hold the loose nuts by their flats. " + pan_steps[7])
    steps[5] += " Use the same pan insert. Seat payload nuts in the crossed channels before fitting the wheel, or use M6 hex heads from this side."
    tilt_steps = steps.copy()
    tilt_steps[1] = "Seat one 50 × 65 × 7 mm 6810 bearing in each frame. Snug the fasteners evenly without forcing the split gaps closed."
    tilt_steps[0] = "Place the plain left and indexed right inner frames with their bearing seats up. Only the right side has indexing sockets."
    tilt_steps[2] = "Fit two copies of the same smooth outer half, bearing recesses inward. Use four M3 × 12 countersunk screws per frame. Insert one diagonal pair from each face. Fit the nuts in the opposite hex pockets before bolting the frames to the base."
    tilt_steps[3] += " This spacer belongs only on the right."
    tilt_steps[4] += " On the left, seat the inner half of the 15 mm hub in the 12 mm housing bearing seat."
    tilt_steps[5] += " On the left, fit the other 15 mm hub half with two M3 × 12 countersunk screws and nuts from opposite faces."
    tilt_steps.append("Stand the free 6810 holder on the left and the locking frame on the right with its wheel outside. Align the flat bottom edges with the underside of the base. Use the two outer holes in the lowest row on each plate. Fit four M6 × 25 hex bolts from the outside into the nuts in the base windows.")
    single_steps = steps.copy()
    single_steps.append("Stand the locking frame on its flat short end between the two feet. Place the foot with nut windows on the yellow side and the bolt foot on the wheel side. Align the bottom faces. Hold the M6 nuts in the open through-slots and insert two M6 × 55 hex bolts horizontally from the wheel side.")
    pan_steps[4] += " Place one M6 nut on each required flat seat in the black crossed channels. Use all five for the twin base or only the two on the horizontal axis for the single base. Keep the nuts seated until the base screws are threaded."
    pan_steps[7] += " Turn the pan over with the raised black face on top."
    # Frame coordinates are relative to the bearing. On the tall uprights
    # the print centre is one pitch below the bearing centre.
    long_pan = []
    long_pan.append(piece("back", 1, -43, 75))
    long_pan.append(piece("front", 1, -43, -6))
    long_pan.append(piece("insert", 1, 68, -6))
    long_pan.append(piece("dial", 1, -80, -83))
    long_pan.append(piece("retainer", 1, -18, -83))
    long_pan.append(piece("wheel", 1, 35, -83))
    long_pan.append(piece("latch", 1, 84, -56))

    long_single = []
    for part in long_pan:
        shift = pitch if part["role"] in ("back", "front") else 0
        long_single.append(dict(part, x=part["x"]+shift))
    long_single.append(piece("nut_foot", 1, 68, 75))
    long_single.append(piece("bolt_foot", 1, 68, 75))

    long_twin = []
    long_twin.append(piece("plain_back", 1, -40+pitch, 70.5, "left"))
    long_twin.append(piece("plain_front", 1, 40+pitch, -70.5, "left"))
    long_twin.append(piece("back", 1, -70.5, -40+pitch, "right", 90))
    long_twin.append(piece("front", 1, 70.5, 40+pitch, "right", 90))
    long_twin.append(piece("base", 2, 0, 78))
    long_twin.append(piece("plain_inner", 2, -78, 3, "left"))
    long_twin.append(piece("plain_outer", 2, -14, 3, "left"))
    long_twin.append(piece("retainer", 2, 50, 3, "right"))
    long_twin.append(piece("insert", 2, -78, -60, "right"))
    long_twin.append(piece("dial", 2, -14, -60, "right"))
    # Leave the front right of bed 2 clear for the slicer's wipe tower.
    long_twin.append(piece("latch", 2, 78, -46, "right"))
    long_twin.append(piece("wheel", 2, 32, -48, "right"))

    ddict_parts = []
    for length in lengths:
        if length % 2 != 1 or length not in (width, width+2):
            raise ValueError("Print layouts require the original odd length or two more rows")
        extended = length > width
        ddict_parts.append(dict(defaults, oobb_type="pan", width=length, height=height, depth=12,
                                plate_width=length, axis_z=length*pitch/2, pieces=long_pan if extended else pan,
                                steps=pan_steps, taxonomy_5="pan", taxonomy_7=f"{length}_width",
                                taxonomy_8=f"{height}_height", taxonomy_9="12_depth"))
        upright = dict(defaults, plate_width=length, axis_z=(length-width/2)*pitch,
                       oobb_type="tilt", depth=length*pitch, taxonomy_9=f"{length*pitch}_depth")
        for opening in openings:
            gap = opening*pitch
            base_length = round(gap + defaults["pad_top"] - 12 + follower_lip, 3)
            ddict_parts.append(dict(upright, width=opening, height=side_width, clear_width_mm=gap,
                                    follower_depth=follower_depth, follower_lip=follower_lip,
                                    base_length_mm=base_length, outside_width_mm=round(base_length+24,3),
                                    pieces=long_twin if extended else tilt, steps=tilt_steps,
                                    taxonomy_5="tilt", taxonomy_7=f"{opening}_width",
                                    taxonomy_8=f"{side_width}_height"))
        ddict_parts.append(dict(upright, single=True, anchor_length=kwargs.get("single_anchor_length", 55),
                                tab_seat=kwargs.get("single_tab_seat", 6), width=side_width, height=narrow,
                                pieces=long_single if extended else single, steps=single_steps, taxonomy_5="tilt_single",
                                taxonomy_7=f"{side_width}_width", taxonomy_8=f"{narrow}_height"))
    for length in compact_pans:
        if length not in (5,6):
            raise ValueError("Compact pan height must be 5 or 6")
        layout = []
        for part in pan:
            shift = (length-5)*pitch/2 if part["role"] in ("back","front") else 0
            layout.append(dict(part, y=part["y"]+shift*(-1 if part["role"]=="front" else 1)))
        ddict_parts.append(dict(defaults, oobb_type="pan", width=5, height=length, depth=12,
                                plate_width=length, axis_z=(length-2.5)*pitch, pieces=layout,
                                steps=pan_steps, taxonomy_5="pan", taxonomy_7="5_width",
                                taxonomy_8=f"{length}_height", taxonomy_9="12_depth"))
        if length==6:
            rail_row = kwargs.get("rail_row", 48.0)
            rail_steps=pan_steps.copy()
            rail_steps[0] += f" The end row sits {rail_row:g} mm from the axis. Match the two rail ends."
            rail_steps[7] += " To mount on 2020 extrusion, centre the slot on the end row. Fit bolts from the wheel side into suitable slot nuts. Check the whole turn with the lock released."
            ddict_parts.append(dict(ddict_parts[-1], rail_row=rail_row, steps=rail_steps,
                                    taxonomy_10="2020_extrusion",
                                    development_note="Move the end row clear of a 20 mm extrusion across the full lock sweep."))
    if kwargs.get("include_bend",True):
        # Each bed holds a complete standard pan plus one connector.
        bend_parts=[]
        for number,prefix in ((1,""),(2,"upper_")):
            for part in pan:
                bend_parts.append(dict(part,role=prefix+part["role"],plate=number))
            bend_parts.append(piece(prefix+"saddle",number,69,-92,rotation=90))
        bend_steps=[]
        bend_steps.append("Place both standard 5 × 5 indexed plates with the bearing seats facing out. The final upright sits on the centreline of the lower plate.")
        bend_steps.append("Fit one 6810 bearing into each seat. The small split gaps let the screws clamp the bearing rings.")
        bend_steps.append("Fit two identical smooth 5 × 5 covers. Join each housing with four M3 × 12 screws and nuts on alternating diagonals. Snug evenly.")
        bend_steps.append("Install one M3 nut opposite each lock. Leave both pairs of black guide posts free.")
        bend_steps.append("Seat one insert through each bearing from the indexed side. Fit any payload fasteners before adding the wheels.")
        bend_steps.append("Secure each hub cover with an M3 × 16 screw opposite the lock. Check that each bearing turns freely.")
        bend_steps.append("On each yellow lock, fit a flush M6 × 25 bolt and one M6 nut against the web. Align the flats and slide onto the two posts. Leave both guide posts clear.")
        bend_steps.append("Fit M3 nuts on the posts and snug two M3 × 20 screws per lock from the cover side. Fit one M6 nut in each wheel. Screw each wheel onto its own lock bolt. Test both releases separately.")
        bend_steps.append("With the lower wheel underneath, bolt both saddles to the lower corners using four M6 × 30 bolts from above. Centre the upright between the cheeks and fit two M6 × 40 bolts through its bottom corners. Fit six M6 nuts.")
        ddict_parts.append(dict(defaults,oobb_type="bend",bend=True,width=5,height=5,depth=12,
                                plate_width=5,axis_z=2.5*pitch,bend_rise=kwargs.get("bend_rise",52.5),
                                pieces=bend_parts,steps=bend_steps,taxonomy_5="bend_t_90_degree",
                                taxonomy_7="5_width",taxonomy_8="5_height",taxonomy_9="12_depth",
                                development_note="Join two complete 5 × 5 locks on centred T saddles with independent bearings."))
        offset_parts=[]
        for part in bend_parts:
            if part["role"]=="upper_saddle":
                offset_parts.append(dict(part,mirror_y=True,side="left"))
            elif part["role"]=="saddle":
                offset_parts.append(dict(part,side="right"))
            else:
                offset_parts.append(dict(part))
        offset_steps=[]
        offset_steps.append("Build two identical hubs. Lay the indexed halves with their bearing recesses up. Each housing has 36 dimples on its outer face.")
        offset_steps.append("Seat a 6810 bearing squarely in each recess. Press against the outer ring. Check that both bearings sit level.")
        offset_steps.append("Add the smooth halves. Fit four M3 × 12 countersunk screws and nuts per housing, alternating head sides by diagonal. Tighten evenly and leave the 0.2 mm split open.")
        offset_steps.append("Turn both housings over. Push each insert through the inner ring from the dimpled side until its wide shoulder seats against the bearing.")
        offset_steps.append("Fit one M3 nut into each spacer opposite the clip opening. Align the M6 holes, then place the spacers over the inserts with the guide posts facing out.")
        offset_steps.append("Fit the two black covers from the smooth side. Tighten one M3 × 16 screw per hub into the spacer nut. Check both hubs spin freely.")
        offset_steps.append("Seat an M6 × 25 head flush in each yellow clip. Tighten a nut against the underside. Align its flats with the black socket and slide the clip over the posts.")
        offset_steps.append("Fit two M3 nuts on the posts per hub. Secure from behind with two M3 × 20 screws. Seat one M6 nut in each wheel and thread the wheel onto the lock bolt. Test both releases.")
        offset_steps.append("Set one module wheel down. Fit the right saddle from bed 1 and left saddle from bed 2. Face the short lips forward and curved reliefs inward.")
        offset_steps.append("Bolt both saddles to the base with four M6 × 30 bolts from above. Tighten the nuts underneath before the upright covers the front bolts.")
        offset_steps.append("Lower the second module into both slots with its yellow clip facing forward. Push two M6 × 30 bolts through from the front. Seat the heads in the hex pockets.")
        offset_steps.append("Fit two M6 nuts behind the upright. Tighten evenly. Release each wheel in turn and rotate the hub through all 36 positions before attaching a load.")
        ddict_parts.append(dict(ddict_parts[-1],bend_offset=bend_offset,bend_rise=offset_rise,
                                taxonomy_10=f"offset_{bend_offset:g}_mm",steps=offset_steps,pieces=offset_parts,
                                development_note="Seat the bearing inserts before fitting the spacers. Show the four stages of the offset joint."))
    return ddict_parts


# Published indexes are independent of print order and assembly order.
def printed_pieces(data):
    extended = data["plate_width"] == 9
    if data["oobb_type"] == "pan":
        order = ("back front insert dial retainer wheel latch" if extended else
                 "back front insert dial latch wheel retainer")
    elif data.get("single"):
        order = ("back front insert dial retainer wheel latch nut_foot bolt_foot" if extended else
                 "back front nut_foot bolt_foot insert dial retainer latch wheel")
    else:
        order = "plain_back plain_front back front base plain_inner plain_outer retainer insert dial latch wheel"
    labels = {
        "back": (1, "Indexed rear housing"), "plain_back": (1, "Free inner frame"),
        "front": (3, "Smooth outer half"), "plain_front": (3, "Follower outer half"),
        "retainer": (4, "Black spacer"), "insert": (5, "Bearing insert"),
        "plain_inner": (5, "Free inner hub"), "dial": (6, "Front cover"),
        "plain_outer": (6, "Free outer hub"), "latch": (7, "Yellow kick"),
        "wheel": (8, "Black thumbwheel"), "nut_foot": (9, "Nut-side foot"),
        "bolt_foot": (9, "Wheel-side foot"), "base": (9, "Crossed base"),
    }
    if data.get("bend"):
        order="back front insert dial latch wheel retainer saddle"
        labels["saddle"]=(9,"Side saddle")
        if data.get("bend_offset"):
            labels["insert"]=(4,"Bearing insert")
            labels["retainer"]=(5,"Black spacer")
        for role in order.split():
            step,label=labels[role]
            labels["upper_"+role]=(step,"Second "+label.lower())
        if data.get("bend_offset"):
            labels["saddle"]=(9,"Right offset saddle")
            labels["upper_saddle"]=(9,"Left offset saddle")
        order+=" "+" ".join("upper_"+role for role in order.split())
    lookup = {p["role"]: p for p in data["pieces"]}
    if set(order.split()) != lookup.keys() or len(lookup) != len(data["pieces"]):
        raise ValueError("Review printed indexes against the physical BOM")
    entries = []
    for index, role in enumerate(order.split(), 1):
        step, name = labels[role]
        item = lookup[role]
        entries.append(dict(index=index, role=role, name=name, step=step,
                            slot=item["slot"], plate=item["plate"]))
    return entries


# OOMP identities checked against the origin/main records in the hardware repos.
HARDWARE = {
    "bearing": ("6810 bearing", "bearing", "hardware_bearing_6800_series_6810_size_50_mm_id_65_mm_od_7_mm_depth"),
    "nut3": ("M3 nut", "hardware_bolt", "hardware_nut_m3"),
    "nut6": ("M6 nut", "hardware_bolt", "hardware_nut_m6"),
    "bolt25": ("M6 x 25 hex bolt", "hardware_bolt", "hardware_set_screw_m6_25_mm_length"),
    "bolt30": ("M6 x 30 hex bolt", "hardware_bolt", "hardware_set_screw_m6_30_mm_length"),
    "bolt40": ("M6 x 40 hex bolt", "hardware_bolt", "hardware_set_screw_m6_40_mm_length"),
    "bolt55": ("M6 x 55 hex bolt", "hardware_bolt", "hardware_set_screw_m6_55_mm_length"),
    "screw12": ("M3 x 12 CSK hex", "hardware_screw", "hardware_screw_countersunk_hex_head_black_m3_diameter_12_mm_length"),
    "screw16": ("M3 x 16 CSK hex", "hardware_screw", "hardware_screw_countersunk_hex_head_black_m3_diameter_16_mm_length"),
    "screw20": ("M3 x 20 CSK hex", "hardware_screw", "hardware_screw_countersunk_hex_head_black_m3_diameter_20_mm_length"),
}


def assembly_steps(data):
    tilt = data["oobb_type"] == "tilt"
    twin = tilt and not data.get("single")
    count = 2 if twin else 1
    hardware = {
        2: dict(bearing=count), 3: dict(screw12=4*count, nut3=4*count),
        4: dict(nut3=1), 6: dict(screw16=1), 7: dict(bolt25=1, nut6=1, screw20=2, nut3=2), 8: dict(nut6=1),
    }
    if data.get("bend"):
        for supplies in hardware.values():
            for name in supplies:
                supplies[name] *= 2
        for role in ("nut3","screw20"):
            hardware[8][role]=hardware[7].pop(role)
        if data.get("bend_offset"):
            hardware[5]=hardware.pop(4)
            hardware[10]=dict(bolt30=4,nut6=4)
            hardware[11]=dict(bolt30=2)
            hardware[12]=dict(nut6=2)
        else:
            hardware[9]=dict(bolt30=4,bolt40=2,nut6=6)
    elif not tilt:
        hardware[5] = dict(nut6=5)
    elif twin:
        hardware[6].update(screw12=2, nut3=2)
        hardware[9] = dict(bolt25=4, nut6=4)
    else:
        hardware[9] = dict(bolt55=2, nut6=2)
    titles = ("Rear housings", "Bearings", "Outer halves", "Spacer", "Insert",
              "Covers", "Kick", "Thumbwheel", "Base")
    if data.get("bend_offset"):
        titles=("Indexed halves","Bearings","Housing screws","Inserts","Spacer nuts","Hub covers",
                "Yellow clips","Thumbwheels","Saddle pair","Base bolts","Upright","Rear nuts")
    elif data.get("bend"):
        titles=(*titles[:-1],"T joint")
    steps = []
    for i, action in enumerate(data["steps"], 1):
        items = {p["role"]: 1 for p in printed_pieces(data) if p["step"] == i}
        items.update(hardware.get(i, {}))
        steps.append(dict(key=f"step_{i:02}", title=titles[i-1], action=action, loose_parts=items))
    return steps


def piece(role, plate, x, y, side="", rotation=0):
    slot = 3 if role == "latch" else 2 if role in ("saddle","upper_saddle","base", "nut_foot", "bolt_foot", "front", "back", "plain_front", "plain_back") else 1
    return dict(role=role, plate=plate, x=x, y=y, side=side, slot=slot, rotation=rotation)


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
            if "pieces" in details:
                details["printed_pieces"] = printed_pieces(details)
            part["oobb_details"] = details

    import working_oomp_populate_extra_detail
    working_oomp_populate_extra_detail.main(extras=parts)
    write_extras(parts)


if __name__ == "__main__":
    main()
