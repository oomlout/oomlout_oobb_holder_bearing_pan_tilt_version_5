// Optional 3 x 11 x 6 mm plate, two recessed M6 x 25 bolts and channel nuts.
// Change upper_angle to turn the attachment and lock together.
model();
translate([0,-6-bend_offset,bend_rise]) rotate([-90,0,0]) rotate(upper_angle) {
    show(teal) difference() {
        hull() for(x=[-17,17], y=[-77,77]) pin(x,y,mount_z-6,6,5);
        for(i=[-2:2], j=[-10:10])
            // Leave a continuous rim around both counterbores.
            if((abs(i)==2 && j==0) || norm([abs(i)-2,j])*pitch/2>clearance_radius+m3)
                bore(i*pitch/2,j*pitch/2,mount_z-6,6,(i%2==0 && j%2==0)?m6:m3);
        for(x=[-pitch,pitch]) pin(x,0,mount_z-6-eps,2+eps,clearance_radius);
    }
    show(steel) for(x=[-pitch,pitch]) {
        hex_bolt(x,0,mount_z-4,25);
        translate([x,0,recess_floor]) rotate(30) nut(0,0,0,6);
    }
}
