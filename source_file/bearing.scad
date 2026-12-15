// One bearing station, local Z points from the inboard wheel to the kick.
$fn=64;
eps=0.02;
teal="#00B1B7";
black="#17191B";
yellow="#FEC601";
steel="#B5BEC6";
span=width*pitch;
across=height*pitch;
seat_low=6-(7+axial_play)/2;
seat_high=12-seat_low;
cross_points=[[-pitch,0],[0,0],[pitch,0],[0,-pitch],[0,pitch]];
auxiliary=[[pitch,pitch],[pitch,-pitch],[-pitch,-pitch]];
uprights=single ? [1] : [-1,1];
function anchor(s)=single ? 0 : s*(across/2-6);
min_y=tilt ? base_depth-ledge-axis_z : -height*pitch/2;
max_y=tilt ? depth-axis_z : height*pitch/2;
wheel_face=wheel_depth-retainer_depth;
under_head=head_seat-retainer_depth;
ring_outer=detent_radius+socket_r;
pad_r=6.3;
count=360/index_degrees;
joins=tilt ? [[-32,39],[32,39],[-22,-33.05],[22,-33.05]]
           : [[-48.5,-22.5],[-48.5,22.5],[48.5,-22.5],[48.5,22.5]];
hub_screws=[[10.4,10.4],[-10.4,-10.4],[10.4,-10.4]];
assert(count==round(count) && socket_r>ball_r && ball_r>0);
assert(wheel_depth>=head_seat+2 && head_seat>=3 && wheel_face>1.4);
assert(detent_radius-socket_r>seat_r+1 && 12-socket_r>seat_high+1);
assert(station/sqrt(2)>flange_radius+5.6 && station+stem_radius+0.3<25-fit);
assert(nut_z+3.2+1.6<12 && under_head+drive_length<=12);
assert(under_head+drive_length<kick_top-1 && pad_top>kick_top+2.5);
assert(ring_outer<min(-min_y,max_y,span/2));

module pin(x,y,z,h,r,n=64) {
    translate([x,y,z]) cylinder(h=h,r=r,$fn=n);
}
module bore(x,y,z,h,r) {pin(x,y,z-eps,h+2*eps,r,40);}
module hex(x,y,z,h,r) {
    translate([x,y,z]) rotate(30) cylinder(r=r,h=h,$fn=6);
}
// Straight sides leave room for the flats of an M6 nut.
module channel(half,extent,z,h,r=2) {
    hull() for(i=[-1,1],j=[-1,1]) pin(i*(extent-r),j*(half-r),z,h,r,32);
}
module cross_channel(half,extent,z,h) {
    for(a=[0,90]) rotate(a) channel(half,extent,z,h);
}
module outline(lo,hi,z,h,r,square_foot=false,ws=span) {
    hull() for (s=[-1,1]) {
        pin(s*(ws/2-r),hi-r,z,h,r);
        rr=square_foot ? 0.1 : r;
        pin(s*(ws/2-rr),lo+rr,z,h,rr);
    }
}
// Two bridge layers step from a large downward-facing pocket to the shank.
module bridge(x,y,z,outer,inner) {
    translate([x,y,z-eps]) intersection() {
        cylinder(h=0.4+eps,r=outer,$fn=40);
        union() {
            translate([-outer,-inner,0]) cube([2*outer,2*inner,0.2+eps]);
            translate([-inner,-inner,0]) cube([2*inner,2*inner,0.4+eps]);
        }
    }
}
module join_cut(x,y,low,high) {
    bore(x,y,low,high-low,m3);
    pocket = 3.15;
    hex(x,y,low-eps,pocket+eps,nut3);
    bridge(x,y,low+pocket,nut3*0.866,m3);
    translate([x,y,high-1.9]) cylinder(r1=1.5,r2=3.42,h=1.92);
}
// Four short anchors load from below. The nut and the last thread sit in
// an open-sided notch above a stepped foot, separate from the bearing pocket.
module foot_cut(sign) {
    translate([sign*foot,min_y-eps,6]) rotate([-90,0,0])
        cylinder(h=4+ledge+2*eps,r=m6);
    translate([sign>0?25.65:-span/2-eps,min_y+4+ledge,-eps])
        cube([span/2-25.65+eps,6.5,12+2*eps]);
}
function clear_join(p,r) = min([for(j=joins) norm(j-p)])>r+3.8;
module frame_grid() {
    for (i=[-6:6],j=[-6:6]) {
        p=[i,j]*pitch/2;
        // Full-pitch M6 positions first. Use half-pitch holes for extra
        // mounting points where the seat, frame screws and feet leave space.
        large=(i%2==0 && j%2==0) || (tilt && j==5 && abs(i)<=3)
            || (!tilt && abs(i)==5 && abs(j)>=2);
        r=large ? m6 : m3;
        if (abs(p.x)<span/2-r-1 && p.y>=min_y+r+1 && p.y<=max_y-r-1
            && norm(p)>ring_outer+r+0.8 && clear_join(p,r)
            && !(tilt && p.y<min_y+12+r && abs(p.x)>24-r))
            bore(p.x,p.y,0,12,r);
    }
}
module frame(front) {
    difference() {
        outline(min_y,max_y,front?6:0,6,tilt?7:5,tilt);
        bore(0,0,0,12,29.35);
        pin(0,0,seat_low,seat_high-seat_low,seat_r,160);
        frame_grid();
        for (j=joins) join_cut(j.x,j.y,0,12);
        if (tilt) for (s=[-1,1]) foot_cut(s);
        // Isolated hemispherical sockets leave the rest of the lip full depth.
        if (front) for(i=[0:count-1]) rotate(i*index_degrees)
            translate([0,detent_radius,12]) sphere(r=socket_r,$fn=32);
    }
}
// A key on the inward edge of the sliding stem prevents it twisting.
module keyed_stem(z,h,clearance=0) {
    pin(0,station,z,h,stem_radius+clearance);
    translate([-2-clearance,guide_radius-clearance,z])
        cube([4+2*clearance,station-guide_radius+clearance,h]);
}
module drive_cuts() {
    bore(0,station,0,12,m4);
    bore(0,station,0,wheel_face,flange_radius+0.3);
    bridge(0,station,wheel_face,flange_radius+0.3,m4);
    keyed_stem(3.2,9,0.25);
}
module hub_cuts() {
    for(p=hub_screws) join_cut(p.x,p.y,-retainer_depth,12);
    for(p=auxiliary) bore(p.x,p.y,-retainer_depth,retainer_depth+12,m3);
    for(p=cross_points) bore(p.x,p.y,-retainer_depth,pad_top+retainer_depth,m6);
    rotate(drive_angle) drive_cuts();
    if(tilt) cross_channel(head_radius,pitch+head_radius,4,8+eps);
}
module insert() {
    difference() {
        union() {
            pin(0,0,0,seat_low,27.25,128);
            pin(0,0,seat_low-eps,seat_high-seat_low+eps,25-fit,160);
            if (!tilt) for(p=cross_points)
                pin(p.x,p.y,seat_high-eps,pad_top-seat_high+eps,pad_r);
        }
        hub_cuts();
        if (!tilt) {
            // Two continuous loading slots with a deeper hex seat at each hole.
            // The centre nut cannot spin at the intersection.
            cross_channel(5.2,pitch+6.1,-eps,4+eps);
            for (p=cross_points) translate(p) {
                rotate(p.y==0?30:0) hex(0,0,-eps,5.5+eps,nut6);
                bridge(0,0,5.5,5.1,m6);
            }
        }
    }
}
module dial() {
    difference() {
        pin(0,0,seat_high,12-seat_high,27.25,144);
        if(!tilt) for(p=cross_points)
            bore(p.x,p.y,seat_high,4,pad_r+0.25);
        hub_cuts();
    }
}
module retainer() {
    difference() {
        pin(0,0,-retainer_depth,retainer_depth,24.6,144);
        rotate(drive_angle) {
            bore(0,station,-retainer_depth,retainer_depth,wheel_radius+0.3);
            bore(0,station+10,-retainer_depth,retainer_depth,10);
        }
        hub_cuts();
    }
}
module base() {
    difference() {
        outline(-span/2,span/2,0,base_depth,4,false,across);
        for(s=uprights) {
            x=anchor(s);
            // The centre step includes the sweep of the kick over the base.
            translate([x-6.3,-span/2-eps,base_depth-ledge])
                cube([single?19.3:12.6,span+2*eps,ledge+eps]);
            // Underside bolt channels stop short of the centre mounting slot.
            if(!single) translate([x,0,0]) rotate(90)
                channel(5.55,foot+5.55,-eps,6.5+eps,4.5);
            for(y=[-foot,foot]) {
                if(single) translate([x,sign(y)*(foot-4),0]) rotate(90)
                    channel(5.55,9.55,-eps,6.5+eps,4.5);
                bore(x,y,0,base_depth,m6);
                bridge(x,y,6.5,5.55,m6);
            }
        }
        for(i=[-4:4],j=[-4:4]) {
            p=[i,j]*pitch/2;
            r=(i%2==0 && j%2==0) ? m6 : m3;
            if(min([for(q=cross_points) norm(p-q)])>r+7
               && (abs(p.x)>r+7 || abs(p.y)>pitch+r+7)
               && (!single || abs(p.x)>r+6.5))
                bore(p.x,p.y,0,base_depth,r);
        }
        if(single) channel(6.3,pitch+6.3,mount_seat,base_depth-mount_seat+eps);
        else cross_channel(6.3,pitch+6.3,2.5,base_depth-2.5+eps);
        for(p=cross_points) if(!single || p.x!=0) bore(p.x,p.y,0,base_depth,m6);
    }
}
// The stem holds the sliding nut inside the insert, including at full lift.
module latch() {
    difference() {
        union() {
            hull() {
                pin(0,station,12,kick_top-12,stem_radius+0.2);
                for (i=[-2.5:1:2.5]) rotate(i*index_degrees)
                    pin(0,detent_radius-1.05,12,kick_top-12,2.25);
            }
            keyed_stem(3.5,8.7);
            for (i=[-2.5:1:2.5]) rotate(i*index_degrees)
                translate([0,detent_radius,12]) sphere(r=ball_r,$fn=32);
        }
        bore(0,station,3.5,9.5,m4);
        hull() for(y=[station,station+7]) hex(0,y,nut_z,3.6,nut4);
        translate([0,station,nut_z]) rotate([180,0,0]) bridge(0,0,0,3.6,m4);
    }
}

// Print the wheel flat with its hex pocket open on the inboard side.
module knurled(h) {
    difference() {
        pin(0,0,0,h,wheel_radius,144);
        for (i=[0:23]) rotate((i+0.5)*15) bore(wheel_radius,0,0,h,0.48);
    }
}
module wheel() {
    difference() {
        union() {
            knurled(wheel_depth);
            pin(0,0,0,1.2,flange_radius,96);
        }
        bore(0,0,0,wheel_depth,m4);
        hex(0,0,wheel_depth-head_seat,head_seat+eps,nut4);
    }
}
module print_piece(role) {
    if (role=="latch") translate([0,22.75,kick_top]) rotate([180,0,0]) latch();
    if (role=="wheel") wheel();
    if (role=="retainer") translate([0,0,retainer_depth]) retainer();
    if (role=="back") frame(false);
    if (role=="front") translate([0,0,12]) rotate([180,0,0]) frame(true);
    if (role=="insert") insert();
    if (role=="dial") translate([0,0,-seat_high]) dial();
    if (role=="base") base();
}

