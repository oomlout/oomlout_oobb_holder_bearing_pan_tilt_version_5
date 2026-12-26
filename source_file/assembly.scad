pan_fixings=cross_points;
// Simplified reference hardware. All moving parts use one common axis.
module nut(x,y,z,m=3) {
    difference() {
        hex(x,y,z,m==3 ? 2.4 : 5,(m==3 ? 5.5 : 10)/sqrt(3));
        bore(x,y,z,6,m/2);
    }
}
module hex_bolt(x,y,z,len) {
    pin(x,y,z,len,3);
    hex(x,y,z-4,4,10/sqrt(3));
}
// Pass a material selector for studio renders, or leave it blank for full CAD.
module show(material) {
    if (layer=="" || layer==material) color(material) children();
}
module unit(t,gap,turn,lift) {
    rotate(tilt?90:0) station_body(t,gap,turn,lift);
}
module station_body(t,gap,turn,lift) {
    if (t>=1) show(teal) translate([0,0,-gap]) frame(false,true);
    if (t>=2) show(steel) difference() {
        pin(0,0,2.5,7,32.5,160);
        pin(0,0,2.5-eps,7+2*eps,25,160);
    }
    if (t>=3) {
        show(teal) translate([0,0,gap]) frame(true);
        rotate(frame_turn) plain_hardware(frame_joins,2*gap);
    }
    rotate(turn-(tilt?90:0)) drive(t,gap,lift);
}
// The complete screw and kick rotate with the shaft. The housing stays fixed.
module drive(t,gap,lift) {
    if (t>=8) rotate(drive_angle) {
        show(black) translate([0,station,wheel_face+4.55*gap]) wheel();
        show(steel) translate([0,station,nut_z+5.85*gap]) nut(0,0,0,6);
    }
    if (t>=4) {
        show(black) translate([0,0,-3.55*gap]) retainer();
        show(steel) for(p=hub_screws) if(p.x*p.y<0) nut(p.x,p.y,0.75-retainer_depth-4.15*gap);
    }
    if (t>=5) {
        show(black) translate([0,0,-1.9*gap]) insert();
        if (!tilt && !bend) show(steel) for(p=pan_fixings) translate(p) rotate(p.y==0?30:0) nut(0,0,recess_floor+1.05*gap,6);
    }
    if (t>=6) {
        show(black) translate([0,0,2.55*gap]) dial();
        for(p=hub_screws) if(p.x*p.y<0) show(steel) translate([p.x,p.y,11.65+3.55*gap]) countersunk(16);
    }
    if (t>=7) {
        if(!bend || t>=8) for(p=hub_screws) if(p.x*p.y>0) show(steel) translate([p.x,p.y,11.65+3.55*gap]) countersunk(20);
        if(!bend || t>=8) rotate(drive_angle) for(s=[-1,1]) show(steel) nut(s*post_x,0,post_seat-2.4-6.15*gap);
        rotate(drive_angle) show(yellow) translate([0,0,-5.25*gap]) latch(lift);
    }
    if (t>=7) rotate(drive_angle) translate([0,0,-5.25*gap-lift]) {
        show(steel) nut(0,station,key_start+0.78*gap,6);
        show(steel) translate([0,station,kick_back-2.45*gap]) {
            hex(0,0,0,head_height,10/sqrt(3));
            translate([0,0,head_height])
                if (gap==0) pin(0,0,0,drive_length,3);
                else linear_extrude(height=drive_length,twist=-360*drive_length,
                                    slices=24*drive_length,convexity=12)
                    polygon([for(a=[0:9:351]) let(r=2.45+0.55*min(1,(180-abs(180-a))/135))
                             [r*cos(a),r*sin(a)]]);
        }
    }
}
module countersunk(len) {
    difference() {
        union() {
            pin(0,0,-len,len-1.45,1.5);
            translate([0,0,-1.5]) cylinder(h=1.5,r1=1.5,r2=3);
        }
        hex(0,0,-1.1,1.2,1.16);
    }
}
module drive_detail(gap=15) {
    rotate([0,90,0]) translate([0,-station,0]) rotate(-drive_angle) {
        drive(9,gap,0);
        show(teal) translate([0,0,-gap]) intersection() {
            frame(false,true);
            rotate(drive_angle) translate([-19,18,-1]) cube([38,19,14]);
        }
    }
}
module plain_hardware(points,gap) {
    show(steel) for(j=points) translate([j.x,j.y,6]) rotate([0,j.z>0?0:180,0]) {
        translate([0,0,6+gap]) countersunk(12);
        rotate(plain_phase(j)-30) nut(0,0,-5.4-gap);
    }
}
module plain_unit(t,gap,turn) {
    rotate(90) {
        if(t>=1) show(teal) translate([0,0,-gap]) frame(false);
        if(t>=2) show(steel) difference() {
            pin(0,0,2.5,7,32.5,160);
            pin(0,0,2.5-eps,7+2*eps,25,160);
        }
        if(t>=3) {
            show(teal) translate([0,0,gap]) frame(true);
            rotate(frame_turn) plain_hardware(frame_joins,2*gap);
        }
        rotate(turn-90) {
            if(t>=5) show(black) translate([0,0,-1.9*gap]) plain_hub(false);
            if(t>=6) {
                show(black) translate([0,0,1.9*gap]) plain_hub(true);
                plain_hardware(plain_hub_joins,3*gap);
            }
        }
    }
}
include <bend.scad>
module model(t=9,gap=0,turn=0,lift=0) {
    if(bend) bend_model(t,gap,lift);
    else if (!tilt) translate([0,0,12]) rotate([180,0,0]) unit(t,gap,-turn,lift);
    else {
        for (s=uprights) {
            translate([anchor(s)+s*(-6+(single?0:10*gap)),0,axis_z+gap])
            rotate([90,0,s*90])
                if(s<0) plain_unit(t,gap,s*turn);
                else unit(t,gap,s*turn,lift);
        }
        if (t>=9) {
            if(single) for(side=[-1,1]) show(teal) translate([side*gap,0,-gap]) base(side);
            else show(teal) translate([0,0,-gap]) base();
            show(steel) for(s=uprights,y=[-foot,foot]) {
                x=anchor(s);
                translate([x+s*((single?across/2:6)+(single?5:13)*gap),y,anchor_z+gap])
                    rotate([0,-s*90,0]) hex_bolt(0,0,0,anchor_length);
                translate([x-s*(6+tab_seat+5),y+sign(y)*gap,anchor_z-gap])
                    rotate([0,s*90,0]) nut(0,0,0,6);
            }
        }
    }
}

// 20 x 20 T-slot section for checking the mounting envelope, outside the BOM.
module rail_example() {
    show(steel) translate([0,rail_row,22]) rotate([0,90,0]) difference() {
        translate([-10,-10,-70]) cube([20,20,140]);
        pin(0,0,-71,142,2.5);
        for(a=[0:90:270]) rotate(a) {
            translate([-3,6,-71]) cube([6,5,142]);
            translate([-5.5,4,-71]) cube([11,3.8,142]);
        }
    }
}
