// Coordinates in the handset frame. Long axis +X, screen towards +Z.
module part_from_case(file) {
    import(str(asset_dir,"/",file,".stl"),convexity=12);
}
module m6_hex_bolt(length) {
    union() {
        cylinder(r=3,h=length-5,$fn=48);
        translate([0,0,length-5.01])
            linear_extrude(height=5.01,twist=-360*5.01,slices=140,convexity=12)
                polygon([for(a=[0:9:351]) let(r=2.45+0.55*min(1,(180-abs(180-a))/135))
                         [r*cos(a),r*sin(a)]]);
        translate([0,0,-4]) cylinder(r=10/sqrt(3),h=4,$fn=6);
    }
}
module m6_fastener() {
    difference() {
        cylinder(r=10/sqrt(3),h=5,$fn=6);
        translate([0,0,-0.01]) cylinder(r=3,h=5.02,$fn=48);
    }
}
module payload() {
    if (layer=="" || layer=="case") color("#00B1B7") {
        part_from_case("rear");
        part_from_case("front");
    }
    if (layer=="" || layer=="phone") color("#19202B")
        translate([0,0,1.84]) part_from_case("phone");
    if (layer=="" || layer=="buttons") color("#17191B") {
        for(file=["power","volume_up","volume_down"]) part_from_case(file);
        for(x=[-67.5,67.5],y=[-45,45]) translate([x,y,12]) part_from_case("m3_countersunk_12");
    }
    if (layer=="" || layer=="rear_nuts") color("#B5BEC6")
        for(x=[-67.5,67.5],y=[-45,45]) translate([x,y,0]) part_from_case("m3_nut");
    for(s=[-1,1]) {
        if(layer=="" || layer=="adapters") color("#FEC601")
            translate([75*s,0,12]) rotate(90) part_from_case("plate90");
        if(layer=="" || layer=="corner_bolts") color("#B5BEC6") {
            for(y=[-45,45]) translate([75*s,y,0]) {
                translate([0,0,26]) difference() {
                    cylinder(h=1.6,r=6,$fn=64);
                    translate([0,0,-.01]) cylinder(h=1.62,r=3.25,$fn=48);
                }
                translate([0,0,27.6]) rotate([180,0,0]) m6_hex_bolt(35);
                translate([0,0,-5]) rotate(30) m6_fastener();
            }
        }
        // Two transverse bores per rail, 30 mm apart. The centre of the
        // phone sits one pitch above the axis measured along the screen.
        for(y=[-30,0]) translate([0,y,19]) rotate([0,90*s,0]) {
            if(layer=="" || layer=="shims") color("#B5BEC6")
                translate([0,0,82]) difference() {
                    cylinder(h=0.5,r=6,$fn=64);
                    translate([0,0,-0.1]) cylinder(h=.7,r=3.25,$fn=48);
                }
            if(layer=="" || layer=="hub_bolts") color("#B5BEC6") {
                translate([0,0,82.5+(s>0?grip_length:follower_depth)]) rotate([180,0,0]) m6_hex_bolt(s>0?40:35);
                translate([0,0,63]) m6_fastener();
            }
        }
    }
}
rotate(pan_angle) translate([payload_x,0,axis_height])
    rotate([tilt_angle,0,0]) translate([0,15,-19]) payload();
