// The two cheeks straddle a standard 12 mm housing. Reliefs follow the
// entire lock sweep on both axes, including the raised yellow wings.
module saddle() {
    difference() {
        translate([22.5,-37.5,0]) cube([15,75,15]);
        pin(0,0,-eps,10+eps,37.6,144);
        for(y=[-30,30]) {
            bore(30,y,0,15,m6);
            pin(30,y,13,3,6.4);
        }
    }
    difference() {
        for(s=[-1,1]) translate([22.5,s>0?6:-17.5,15-eps]) cube([15,11.5,15+eps]);
        translate([0,18,bend_rise]) rotate([90,0,0]) pin(0,0,0,36,37.6,144);
        translate([30,18,bend_rise-30]) rotate([90,0,0]) pin(0,0,0,36,m6);
    }
}
