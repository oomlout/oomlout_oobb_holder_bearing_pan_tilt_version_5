// The upper lock faces the front edge. Each release operates independently.
lower_angle=0;
upper_angle=0;
lower_lift=0;
upper_lift=0;
module bend_model(t,gap,lift) {
    // Assemble the two independent stations before joining their housings.
    if(t<9) for(s=[-1,1]) translate([s*43,0,0]) {
        if(t==4) {
            // Seat the flanged insert before the spacer covers its shoulder.
            unit(3,0,0,0);
            show(black) insert();
        } else unit(t,0,0,0);
    }
    if(t>=9) rotate([180,0,0]) unit(t,gap,-lower_angle,max(lower_lift,lift));
    front=-6-bend_offset;
    if(t>=11) translate([0,front,bend_rise+11*gap]) rotate([-90,0,0])
        unit(t,gap,upper_angle,max(upper_lift,lift));
    if(t>=9) for(s=[-1,1]) {
        show(teal) translate([s*3*gap,0,0]) scale([s,1,1]) saddle();
        show(steel) {
            if(t>=10) for(y=[-30,30]) {
                translate([s*30,y,13+gap]) rotate([180,0,0]) hex_bolt(0,0,0,30);
                nut(s*30,y,-17-gap,6);
            }
            if(t>=11) translate([s*30,front-gap,bend_rise-30]) rotate([-90,0,0]) rotate(s*45) hex_bolt(0,0,0,30);
            if(t>=12) translate([s*30,front+25+gap,bend_rise-30]) rotate([-90,0,0]) nut(0,0,0,6);
        }
    }
}
