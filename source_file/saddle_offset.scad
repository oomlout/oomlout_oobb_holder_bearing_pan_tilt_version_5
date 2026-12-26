// The housing drops in after the two vertical bolts are seated.
// A shallow front lip keys the bolt flat towards the rotating shoe.
module saddle() {
    seat=bend_rise-37.5;
    front=-bend_offset-6;
    rear=front+12;
    assert(seat>=18 && front<=-36 && rear>=-24);
    difference() {
        translate([22.5,front-3,0]) cube([15,37.5-front+3,seat]);
        pin(0,0,-eps,10+eps,37.6,144);
        for(y=[-30,30]) {
            bore(30,y,0,seat,m6);
            pin(30,y,13,seat-13+eps,clearance_radius);
        }
    }
    difference() {
        translate([22.5,front-3,seat-eps]) cube([15,3,15+eps]);
        translate([0,front+eps,bend_rise]) rotate([90,0,0]) pin(0,0,0,3+2*eps,37.6,144);
        translate([30,front+eps,bend_rise-30]) rotate([90,0,0]) rotate(-45)
            hex(0,0,0,3+2*eps,nut6);
    }
    difference() {
        translate([22.5,rear,seat-eps]) cube([15,13,15+eps]);
        translate([0,rear+14,bend_rise]) rotate([90,0,0]) pin(0,0,0,15,37.6,144);
        translate([30,rear+14,bend_rise-30]) rotate([90,0,0]) pin(0,0,0,15,m6);
    }
}
