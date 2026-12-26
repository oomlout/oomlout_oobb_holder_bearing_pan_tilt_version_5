// Measured from the top of the horizontal housing. The hub axes meet
// above its centre. Each lock has its own angle and release setting.
lower_angle=0;
upper_angle=0;
lower_lift=0;
upper_lift=0;
module bend_model(t,gap,lift) {
    rotate([180,0,0]) unit(t,gap,-lower_angle,max(lower_lift,lift));
    translate([0,-6,bend_rise+11*gap]) rotate([-90,0,0])
        unit(t,gap,upper_angle,max(upper_lift,lift));
    if(t>=9) for(s=[-1,1]) {
        show(teal) translate([s*3*gap,0,0]) scale([s,1,1]) saddle();
        show(steel) {
            for(y=[-30,30]) {
                translate([s*30,y,13+gap]) rotate([180,0,0]) hex_bolt(0,0,0,30);
                nut(s*30,y,-17-gap,6);
            }
            translate([s*30,-17.5-gap,bend_rise-30]) rotate([-90,0,0]) hex_bolt(0,0,0,40);
            translate([s*30,17.5+gap,bend_rise-30]) rotate([-90,0,0]) nut(0,0,0,6);
        }
    }
}
