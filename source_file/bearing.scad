// One bearing station, local Z points from the yellow clamp side to the black wheel side.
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
midpoints=[[pitch/2,0],[-pitch/2,0],[0,pitch/2],[0,-pitch/2]];
auxiliary=concat([[pitch,pitch],[pitch,-pitch],[-pitch,-pitch]],midpoints);
uprights=single ? [1] : [-1,1];
function anchor(s)=single ? 0 : s*(across/2-6);
plate_span=plate_width*pitch;
plate_half=plate_height*pitch/2;
foot_x=anchor_z-plate_span/2;
wheel_face=12;
nut_z=wheel_face+wheel_depth-nut_seat;
kick_back=-pocket_floor-kick_depth;
under_head=kick_back+head_height;
key_start=under_head+clip_web;
guide_start=key_start+floor_gap;
guide_end=key_start+key_nut_height+0.5;
guide_radius=nut6+guide_clearance;
ring_outer=detent_radius+socket_r;
mount_z=12-pad_top;
grip_z=wheel_face+shoulder;
count=360/index_degrees;
joins=[for(s=[-1,1]) each [[foot_x+9,s*foot],[plate_span/2-4,s*22.5]]];
hub_screws=[[10.4,10.4],[-10.4,-10.4],[10.4,-10.4]];
assert(count==round(count) && socket_r>ball_r && ball_r>0);
assert(wheel_depth>=nut_seat+1.2 && nut_seat>=5);
assert(socket_h>ball_h && ball_h>0 && socket_h<=socket_r && ball_h<=ball_r);
assert(norm([detent_radius-seat_r,seat_low+socket_curve-socket_h])>socket_curve+0.5);
assert(2*detent_radius*sin(index_degrees/2)>2*socket_r+0.8);
assert(station/sqrt(2)>wheel_radius+5.6);
assert(under_head+drive_length-travel>=nut_z+3.5);
assert(under_head+drive_length<wheel_face+wheel_depth);
assert(kick_depth==head_height+clip_web && shoe_clearance>0);
assert(guide_start<0 && guide_end<seat_high && floor_gap>0);
assert(key_nut_height-travel-floor_gap>3 && guide_radius*cos(30)<10/sqrt(3));
assert(grip_z>12.5 && grip_radius+station>32.5);
assert(travel>=ball_h && mount_z<kick_back-travel && shoulder<wheel_depth);
assert(ring_outer<min(plate_span/2,plate_half));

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
// Both housing and spacer use the same stepped M3 nut-to-shank transition.
module m3_nut_cut(x,y,low,seat,overhang) {
    hex(x,y,low-eps,seat-low+eps,nut3);
    if(overhang) bridge(x,y,seat,nut3*0.866,m3);
}
module join_cut(x,y,low,high) {
    bore(x,y,low,high-low,m3);
    m3_nut_cut(x,y,low,low+3.15,overhang=overhang);
    translate([x,y,high-1.9]) cylinder(r1=1.5,r2=3.42,h=1.92);
}
// All stations use this same horizontal 7 x 5 plate. The short edge
// at -X registers on the original tilt base when the unit stands on end.
function clear_join(p,r) = min([for(j=joins) norm(j-p)])>r+3.8;
module frame_grid() {
    for (i=[-6:6],j=[-4:4]) {
        p=[i,j]*pitch/2;
        r=(i%2==0 && j%2==0) ? m6 : m3;
        near_foot=norm([p.x-foot_x,abs(p.y)-foot])<r+m6+0.9;
        near_key=p.x<key_height-plate_span/2+r+1 && abs(p.y)<key_width/2+r+1;
        if (abs(p.x)<plate_span/2-r-1 && abs(p.y)<plate_half-r-1
            && norm(p)>ring_outer+r+0.8 && clear_join(p,r) && !near_foot && !near_key)
            bore(p.x,p.y,0,12,r);
    }
    for(s=[-1,1]) bore(foot_x,s*foot,0,12,m6);
}
// Revolve the exact cap arc, including its rim at z=0. The short skirt
// below the rim makes the domes fuse without changing the mouth diameter.
module spherical_cap(r,h,R) {
    arc=asin(r/R);
    rotate_extrude($fn=64)
        polygon(concat([[0,-eps],[r,-eps]],
            [for(i=[16:-1:0]) [R*sin(arc*i/16),h-R+R*cos(arc*i/16)]]));
}
module frame(front) {
    difference() {
        outline(-plate_half,plate_half,front?6:0,6,5,false,plate_span);
        translate([-plate_span/2-eps,-key_width/2-0.25,-eps])
            cube([key_height+0.25+eps,key_width+0.5,12+2*eps]);
        bore(0,0,0,12,29.35);
        pin(0,0,seat_low,seat_high-seat_low,seat_r,160);
        frame_grid();
        for (j=joins) join_cut(j.x,j.y,0,12);
        // Isolated spherical-cap sockets leave the rest of the lip full depth.
        if (!front) for(i=[0:count-1]) rotate(i*index_degrees)
            translate([0,detent_radius,0]) spherical_cap(socket_r,socket_h,socket_curve);
    }
}
// The first nut slides with the clip. Its flats transmit torque to the hub.
// Clearance behind the nut accommodates thread clocking and keeps the load on the domes.
module drive_cuts() {
    hex(0,station,guide_start-eps,guide_end-guide_start+eps,guide_radius);
    bore(0,station,guide_end,12-guide_end,m6);
    if(overhang) bridge(0,station,guide_end,guide_radius*cos(30),m6);
}
module shoe(z,h,extra=0) {
    hull() {
        pin(0,station,z,h,8.10+extra);
        for (i=[-2.5:1:2.5]) rotate(i*index_degrees)
            pin(0,detent_radius,z,h,ball_r+0.35+extra);
    }
}
module hub_cuts() {
    for(p=hub_screws) {
        // M3 nuts load through the exposed face. The flats hold them while tightening.
        bore(p.x,p.y,mount_z,pad_top,m3);
        m3_nut_cut(p.x,p.y,mount_z,3.15-retainer_depth,overhang=overhang);
        translate([p.x,p.y,10.1]) cylinder(r1=1.5,r2=3.42,h=1.92);
    }
    for(p=auxiliary) bore(p.x,p.y,mount_z,pad_top,m3);
    for(p=cross_points) bore(p.x,p.y,mount_z,pad_top,m6);
    rotate(drive_angle) drive_cuts();
    cross_channel(head_radius,pitch+head_radius,4,8+eps);
}
module insert() {
    difference() {
        union() {
            pin(0,0,0,seat_low,27.25,128);
            pin(0,0,seat_low-eps,seat_high-seat_low+eps,25-fit,160);
        }
        hub_cuts();
        // Top entry from the open black channels. The black spacer is common.
        for(p=cross_points) translate(p)
            rotate(p.y==0?30:0) hex(0,0,2,2+eps,nut6);
    }
}
module dial() {
    difference() {
        pin(0,0,seat_high,12-seat_high,27.25,144);
        hub_cuts();
    }
}
module retainer() {
    difference() {
        pin(0,0,mount_z,-mount_z,hub_radius,144);
        // One full shoe-shaped recess. Only the nut guide continues past its floor.
        rotate(drive_angle) shoe(mount_z-eps,guide_start-mount_z+eps,shoe_clearance);
        hub_cuts();
    }
}
// Local X points toward the screw head. The upright sits flat against the
// edge. The nut slot opens at the short side and both plate faces.
module side_anchor(side) {
    y=side*foot;
    nut_x=-6-tab_seat;
    translate([nut_x-eps,y,anchor_z]) rotate([0,90,0])
        bore(0,0,0,(single?across/2:-6)-nut_x+2*eps,m6);
    translate([nut_x-6.2,side>0?foot-6.15:-span/2-eps,-eps])
        cube([6.2,span/2-foot+6.15+eps,base_depth+2*eps]);
}
module flat_base() {
    half=across/2;
    if(single) {
        // The key bridges the two wings through the notch in the upright.
        for(s=[-1,1]) translate([s>0?6.15:-half,-span/2,0])
            cube([half-6.15,span,base_depth]);
        translate([-6.2,-key_width/2,0]) cube([12.4,key_width,key_height]);
    } else {
        translate([12-half,-span/2,0]) cube([across-24,span,base_depth]);
        for(s=uprights) translate([s>0?half-12-eps:-half,-key_width/2,0])
            cube([12+eps,key_width,key_height]);
    }
}
module base() {
    difference() {
        flat_base();
        for(s=uprights) translate([anchor(s),0,0]) rotate(s>0?0:180) {
            for(side=[-1,1]) side_anchor(side);
            // Relieve only the material within the moving parts' sweep.
            translate([-12.4,0,base_relief_z]) rotate([0,90,0])
                cylinder(h=6.5,r=base_relief_z-base_depth+ledge,$fn=192);
            if(single) translate([6,0,base_relief_z]) rotate([0,90,0])
                cylinder(h=9.2,r=station+grip_radius+0.55,$fn=192);
        }
        for(p=base_holes) bore(p.x,p.y,0,base_depth,p.z==6?m6:m3);
        if(single) for(s=[-1,1]) translate([s*pitch,0,0])
            channel(6.3,6.3,mount_seat,base_depth-mount_seat+eps,3);
        else cross_channel(6.3,pitch+6.3,2.5,base_depth-2.5+eps);
    }
}
// The outer shoe reaches past the retainer to the dimpled housing.
module latch() {
    difference() {
        union() {
            shoe(kick_back,kick_depth);
            difference() {
                hull() for(i=[-2.5:1:2.5]) rotate(i*index_degrees)
                    pin(0,detent_radius,-pocket_floor-eps,pocket_floor+eps,ball_r+0.35);
                bore(0,0,-pocket_floor-1,pocket_floor+2,30);
            }
            for (i=[-2.5:1:2.5]) rotate(i*index_degrees)
                translate([0,detent_radius,0]) spherical_cap(ball_r,ball_h,ball_curve);
        }
        // Only the hex seat and its through bore interrupt the solid clip.
        bore(0,station,kick_back,kick_depth,m6);
        hex(0,station,kick_back-eps,head_height+eps,nut6);
        translate([0,station,kick_back-eps]) rotate(30)
            cylinder(r1=nut6+0.3,r2=nut6,h=0.3+eps,$fn=6);
        if(overhang) bridge(0,station,under_head,nut6*0.866,m6);
    }
}

// The outer hex captures a standard M6 nut. Print that face down.
module wheel() {
    bevel=0.5;
    difference() {
        union() {
            pin(0,0,0,shoulder+eps,wheel_radius,96);
            translate([0,0,shoulder])
                cylinder(r1=grip_radius-bevel,r2=grip_radius,h=bevel,$fn=168);
            pin(0,0,shoulder+bevel,wheel_depth-shoulder-2*bevel,grip_radius,168);
            translate([0,0,wheel_depth-bevel])
                cylinder(r1=grip_radius,r2=grip_radius-bevel,h=bevel,$fn=168);
        }
        for (i=[0:27]) rotate((i+0.5)*360/28)
            bore(grip_radius,0,shoulder,wheel_depth-shoulder,1.15);
        bore(0,0,0,wheel_depth,m6);
        translate([0,0,wheel_depth]) mirror([0,0,1]) {
            hex(0,0,-eps,nut_seat+eps,nut6);
            if(overhang) bridge(0,0,nut_seat,nut6*0.866,m6);
        }
    }
}
// OOBB holder v5, 6810 7x5x12 standard 3dpr geometry (50 facets).
// Retain the original alternating M3 fasteners, relief, hub and pitch grid.
// Only the five holes conflicting with the key and side bolts at -X change.
plain_frame_joins=[[48.5,22.5,1],[-48.5,22.5,-1],[-48.5,-22.5,1],[48.5,-22.5,-1]];
plain_hub_joins=[[-7.5,7.5,1],[7.5,-7.5,-1]];
function plain_phase(j)=abs(j.x)>40 && j.z>0 ? 30 : 0;
module plain_join(j) {
    translate([j.x,j.y,6]) rotate([0,j.z>0?0:180,0]) {
        pin(0,0,-7,14,m3,50);
        translate([0,0,4.1]) cylinder(h=1.9+eps,r1=1.8,r2=3.6+eps*1.8/1.9,$fn=50);
        rotate(plain_phase(j)) {
            pin(0,0,-6-eps,3+eps,nut3,6);
            if(overhang) {
                translate([-1.75,-3.25,-3-eps]) cube([3.5,6.5,.3+eps]);
                translate([-1.75,-1.75,-3-eps]) cube([3.5,3.5,.6+eps]);
            }
        }
    }
}
module plain_frame(front) {
    difference() {
        hull() for(x=[-47.5,47.5],y=[-32.5,32.5]) pin(x,y,front?6:0,6,5,50);
        pin(0,0,-1,14,29.35,50);
        pin(0,0,2.5,7,32.7,50);
        for(j=plain_frame_joins) plain_join(j);
        for(s=[-1,1]) {
            for(y=[-30:7.5:30]) pin(s*37.5,y,-1,14,m3,50);
            for(t=[-1,1]) {
                pin(s*30,t*30,-1,14,m6,50);
                pin(s*30,t*22.5,-1,14,m3,50);
                pin(s*22.5,t*30,-1,14,m3,50);
            }
            pin(45,s*7.5,-1,14,m3,50);
            pin(-45,s*15,-1,14,m6,50);
            bore(foot_x,s*foot,0,12,m6);
        }
        for(y=[-30:15:30]) pin(45,y,-1,14,m6,50);
        translate([-plate_span/2-eps,-key_width/2-0.25,-eps])
            cube([key_height+0.25+eps,key_width+0.5,12+2*eps]);
    }
}
module plain_hub(front) {
    difference() {
        union() {
            pin(0,0,front?9.5:0,2.5,28.35,50);
            pin(0,0,front?6:2.5-eps,3.5+eps,25,50);
        }
        for(j=plain_hub_joins) plain_join(j);
        for(x=[-15:15:15],y=[-15:15:15]) pin(x,y,-1,14,m6,50);
        for(s=[-1,1]) {
            for(t=[-15:15:15]) {
                pin(7.5*s,t,-1,14,m3,50);
                pin(t,7.5*s,-1,14,m3,50);
            }
            pin(s*7.5,s*7.5,-1,14,m3,50);
            pin(22.5*s,0,-1,14,m3,50);
            pin(0,22.5*s,-1,14,m3,50);
        }
    }
}
module print_piece(role) {
    if (role=="latch") translate([0,-22.75,-kick_back]) latch();
    if (role=="wheel") translate([0,0,wheel_depth]) rotate([180,0,0]) wheel();
    if (role=="retainer") rotate([180,0,0]) retainer();
    if (role=="back") frame(false);
    if (role=="front") translate([0,0,12]) rotate([180,0,0]) frame(true);
    if (role=="insert") insert();
    if (role=="dial") translate([0,0,-seat_high]) dial();
    if (role=="base") base();
    if (role=="plain_back") plain_frame(false);
    if (role=="plain_front") translate([0,0,12]) rotate([180,0,0]) plain_frame(true);
    if (role=="plain_inner") plain_hub(false);
    if (role=="plain_outer") translate([0,0,12]) rotate([180,0,0]) plain_hub(true);
}

