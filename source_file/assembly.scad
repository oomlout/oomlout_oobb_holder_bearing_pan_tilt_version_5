// Simplified reference hardware. All moving parts use one common axis.
module nut(x,y,z,m=3) {
    difference() {
        hex(x,y,z,m==3 ? 2.4 : m==4 ? 3.2 : 5,(m==3 ? 5.5 : m==4 ? 7 : 10)/sqrt(3));
        bore(x,y,z,6,m/2);
    }
}
module socket(x,y,z,len) {
    difference() {
        union() {
            pin(x,y,z,len,3);
            pin(x,y,z-6,6,5);
        }
        hex(x,y,z-6.1,3.3,2.89);
    }
}
// Pass a material selector for studio renders, or leave it blank for full CAD.
module show(material) {
    if (layer=="" || layer==material) color(material) children();
}
module unit(t,gap,turn,lift) {
    if (t>=1) show(teal) translate([0,0,-gap]) frame(false);
    if (t>=2) show(steel) difference() {
        pin(0,0,2.5,7,32.5,160);
        bore(0,0,2.5,7,25);
    }
    if (t>=3) {
        show(teal) translate([0,0,gap]) frame(true);
        show(steel) for(j=joins) {
            translate([j.x,j.y,11.65+2*gap]) countersunk(12);
            nut(j.x,j.y,0.75-2*gap);
        }
    }
    rotate(turn) drive(t,gap,lift);
}
// The complete screw and kick rotate with the shaft. The housing stays fixed.
module drive(t,gap,lift) {
    if (t>=4) rotate(drive_angle) translate([0,station,wheel_face]) rotate([180,0,0]) {
        show(black) translate([0,0,2.85*gap]) wheel();
        if (t>=8) show(steel) translate([0,0,wheel_depth-head_seat+5.85*gap]) {
            if (gap==0) pin(0,0,-drive_length,drive_length,2);
            else translate([0,0,-drive_length])
                // Illustrative 0.7 mm pitch. The fit checks use the full major diameter.
                linear_extrude(height=drive_length,twist=-360*drive_length/0.7,
                               slices=24*drive_length,convexity=12)
                    polygon([for(a=[0:9:351]) let(r=1.62+0.38*min(1,(180-abs(180-a))/135))
                             [r*cos(a),r*sin(a)]]);
            hex(0,0,0,2.8,7/sqrt(3));
        }
    }
    if (t>=4) {
        show(teal) translate([0,0,-3.55*gap]) retainer();
        show(steel) for(p=hub_screws) nut(p.x,p.y,0.75-retainer_depth-4.15*gap);
    }
    if (t>=5) {
        show(black) translate([0,0,-1.9*gap]) insert();
        if (!tilt) show(steel) for(p=cross_points) translate(p) rotate(p.y==0?30:0) nut(0,0,0.5-2.6*gap,6);
    }
    if (t>=6) {
        show(black) translate([0,0,2*gap]) dial();
        for(p=hub_screws) show(steel) translate([p.x,p.y,11.65+3.55*gap]) countersunk(16);
    }
    if (t>=7) rotate(drive_angle) translate([0,0,4.75*gap+lift]) {
        show(yellow) latch();
        show(steel) translate([0,station+1.35*gap,nut_z]) nut(0,0,0,4);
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
        show(teal) translate([0,0,gap]) intersection() {
            frame(true);
            rotate(drive_angle) translate([-19,18,-1]) cube([38,19,14]);
        }
    }
}
module model(t=9,gap=0,turn=0,lift=0) {
    if (!tilt) unit(t,gap,turn,lift);
    else {
        for (s=uprights) {
            translate([anchor(s)+s*(-6+(single?0:10*gap)),0,axis_z+gap])
            rotate([90,0,s*90]) unit(t,gap,s*turn,lift);
        }
        if (t>=9) {
            show(teal) translate([0,0,-gap]) base();
            show(steel) for(s=uprights,y=[-foot,foot]) {
                x=anchor(s);
                socket(x,y,6.5-3*gap,anchor_length);
                translate([x+s*10*gap,y+sign(y)*gap,base_depth+4+gap])
                    rotate(30) nut(0,0,0,6);
            }
        }
    }
}
