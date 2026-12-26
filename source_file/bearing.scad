// One bearing station, local Z points from the yellow clamp side to the black wheel side.
$fn=64;
eps=0.02;
teal="#00B1B7";
black="#17191B";
yellow="#FEC601";
steel="#B5BEC6";
// Twin width counts 15 mm pitches between the rotating mounting faces.
// Both the free hub lip and the locking spacer project into the gap.
span=(tilt ? height : width)*pitch;
opening=width*pitch;
across=tilt && !single ? opening+follower_lip+(pad_top-12)+24 : height*pitch;
seat_low=6-(7+axial_play)/2;
seat_high=12-seat_low;
cross_points=[[-pitch,0],[0,0],[pitch,0],[0,-pitch],[0,pitch]];
midpoints=[[pitch/2,0],[-pitch/2,0],[0,pitch/2],[0,-pitch/2]];
auxiliary=concat([[pitch,pitch],[pitch,-pitch],[-pitch,-pitch]],midpoints);
uprights=single ? [1] : [-1,1];
function anchor(s)=single ? 0 : s*(across/2-6);
plate_span=plate_width*pitch;
plate_half=plate_height*pitch/2;
// Local X runs from the foot to the top when mounted vertically.
plate_min=-axis_z;
plate_max=plate_min+plate_span;
wheel_face=12;
recess_floor=wheel_face-recess_depth;
assert(squeeze>=0 && squeeze<=0.4);
assert(recess_depth>=5 && recess_floor>0 && clearance_radius>head_radius);
assert(mount_length-mount_seat-pad_top<=0 && mount_length-mount_seat-pad_top+recess_depth>=5);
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
// Standard 6810 pattern. Positive Z marks the countersink side.
// Measure off the ends so the same template works with an offset axis.
frame_joins=[[plate_max-4,22.5,1],[plate_min+4,22.5,-1],
             [plate_min+4,-22.5,1],[plate_max-4,-22.5,-1]];
hub_screws=[[10.4,10.4],[-10.4,-10.4],[10.4,-10.4]];
frame_turn=plate_width==6 ? 90 : 0;
post_x=norm(hub_screws[0]);
post_seat=kick_back+2.6;
post_r=nut3-post_clearance/cos(30);
diagonal_pitch=pitch/sqrt(2);
assert(drive_angle==45 && post_seat+floor_gap<guide_start);
assert(post_r*cos(30)>m3+0.8 && post_seat-kick_back>=2.4);
assert(11.65-20>mount_z && 11.65-20<post_seat-2.4);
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
assert(!rail_row || (rail_row-10>detent_radius+ball_r+0.35 && axis_z-rail_row>=m6+1));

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
// The spacer has its own shorter bridge steps.
module m3_nut_cut(x,y,low,seat,overhang) {
    hex(x,y,low-eps,seat-low+eps,nut3);
    if(overhang) bridge(x,y,seat,nut3*0.866,m3);
}
// Full-pitch M6 holes and half-pitch M3 holes on the standard holder.
// The indexed half alone needs a solid band under the detents.
module frame_grid(indexed) {
    keepout=indexed ? ring_outer : 32.7;
    for (i=[round(2*plate_min/pitch)+1:round(2*plate_max/pitch)-1],j=[-4:4]) {
        p=[rail_row>0 && i==-6 ? -rail_row : i*pitch/2,j*pitch/2];
        r=(i%2==0 && j%2==0) ? m6 : m3;
        near_join=min([for(q=frame_joins) norm([q.x,q.y]-p)]) < r+3.8;
        compact_row=plate_width==6 && p.x<=-2.5*pitch;
        available=plate_width>6 || compact_row || (r==m6 && abs(p.x)==2*pitch && abs(p.y)==2*pitch);
        if (available && norm(p)>keepout+r+0.8 && !near_join) pin(p.x,p.y,-1,14,r,50);
    }
}
// Revolve the exact cap arc, including its rim at z=0. The short skirt
// below the rim makes the domes fuse without changing the mouth diameter.
module spherical_cap(r,h,R) {
    arc=asin(r/R);
    rotate_extrude($fn=64)
        polygon(concat([[0,-eps],[r,-eps]],
            [for(i=[16:-1:0]) [R*sin(arc*i/16),h-R+R*cos(arc*i/16)]]));
}
// The wheel side and the free side use the same 12 mm holder halves.
// Only the dotted half has a tighter bearing seat and indexing sockets.
module frame(front,indexed=false) {
    assert(!indexed || !front);
    rotate(frame_turn) difference() {
        hull() for(x=[plate_min+5,plate_max-5],y=[-32.5,32.5])
            pin(x,y,front?6:0,front?6:6-squeeze,5,50);
        pin(0,0,-1,14,29.35,50);
        if(indexed) pin(0,0,seat_low,seat_high-seat_low,seat_r,160);
        else pin(0,0,2.5,7,32.7,50);
        for(j=frame_joins) plain_join(j);
        frame_grid(indexed);
        if(indexed) for(i=[0:count-1]) rotate(i*index_degrees)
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
// Both full-depth wings follow the hub rim past the M3 posts. The two
// corner mounting holes pass through the wings and the pocket floor.
module shoe(z,h,extra=0) {
    d=diagonal_pitch;
    difference() {
        union() {
            hull() {
                pin(0,station,z,h,8.10+extra);
                pin(0,11,z,h,5.8+extra);
                for(s=[-1,1]) pin(s*shoe_span/2,21.6,z,h,4.5+extra);
                for(i=[-2.5:1:2.5]) rotate(i*index_degrees)
                    pin(0,detent_radius,z,h,ball_r+0.35+extra);
            }
            // Cut across the rim so neither colour ends in a thin sliver.
            for(s=[-1,1]) scale([s,1,1]) intersection() {
                pin(0,0,z,h,hub_radius+extra,144);
                hull() {
                    for(x=[13.4,hub_radius]) pin(x,-1.5,z,h,6.6+extra);
                    pin(hub_radius,19,z,h,6.6+extra);
                    pin(shoe_span/2,21.6,z,h,4.5+extra);
                    pin(6,14,z,h,4.5+extra);
                }
            }
        }
        for(s=[-1,1]) scale([s,1,1]) {
            // Leave the full M6 cross in the black spacer.
            land=hole_land+shoe_clearance-extra;
            for(t=[-1,1]) hull() {
                pin(d,t*d,z-eps,h+2*eps,m6+land);
                pin(0,0,z-eps,h+2*eps,m6+land);
            }
            if(extra==0) {
                hex(post_x,0,z-eps,h+2*eps,nut3);
                pin(2*d,0,z-eps,h+2*eps,m3+shoe_clearance);
            }
        }
    }
}
module hub_cuts() {
    for(p=hub_screws) {
        // M3 nuts load through the exposed face. The flats hold them while tightening.
        bore(p.x,p.y,mount_z,pad_top,m3);
        if(p.x*p.y<0) m3_nut_cut(p.x,p.y,mount_z,3.15-retainer_depth,overhang=overhang);
        translate([p.x,p.y,10.1]) cylinder(r1=1.5,r2=3.42,h=1.92);
    }
    for(p=auxiliary) bore(p.x,p.y,mount_z,pad_top,m3);
    for(p=cross_points) bore(p.x,p.y,mount_z,pad_top,m6);
    rotate(drive_angle) drive_cuts();
    // The cross and all five counterbores share a flat floor. Only the
    // round M6 shank bores continue through the stock below the seats.
    cross_channel(head_radius,pitch+head_radius,recess_floor,recess_depth+eps);
    for(p=cross_points)
        pin(p.x,p.y,recess_floor,recess_depth+eps,clearance_radius);
}
module insert() {
    difference() {
        union() {
            pin(0,0,0,seat_low,27.25,128);
            pin(0,0,seat_low-eps,seat_high-seat_low+eps-squeeze,25-fit,160);
        }
        hub_cuts();
    }
}
module dial() {
    difference() {
        pin(0,0,seat_high,12-seat_high,27.25,144);
        hub_cuts();
    }
}
// The M3 screws clamp their nuts against fixed hex posts. The yellow
// shoe slides over both posts and nuts without bending or pinching.
module retainer() {
    difference() {
        union() {
            difference() {
                pin(0,0,mount_z,-mount_z,hub_radius,144);
                rotate(drive_angle) shoe(mount_z-eps,guide_start-mount_z+eps,shoe_clearance);
            }
            rotate(drive_angle) for(s=[-1,1]) scale([s,1,1]) {
                hex(post_x,0,post_seat,guide_start-post_seat+eps,post_r);
            }
        }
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
// The twin plate fits between uprights. On the single, two independent
// feet clamp the flat faces of the upright with the same through bolts.
module base(side=0) {
    half=across/2;
    difference() {
        if(single) {
            for(s=[-1,1]) if(side==0 || side==s)
                translate([s>0?6:-half,-span/2,0]) cube([half-6,span,base_depth]);
        } else {
            translate([12-half,-span/2,0]) cube([across-24,span,base_depth]);
        }
        for(s=uprights) translate([anchor(s),0,0]) rotate(s>0?0:180)
            for(b=[-1,1]) side_anchor(b);
        for(p=base_holes) bore(p.x,p.y,0,base_depth,p.z==6?m6:m3);
        if(single) for(s=[-1,1]) translate([s*pitch,0,0])
            channel(6.3,6.3,mount_seat,base_depth-mount_seat+eps,3);
        else cross_channel(6.3,pitch+6.3,mount_seat,base_depth-mount_seat+eps);
    }
}
// The outer shoe reaches past the retainer to the dimpled housing.
module latch(lift=0) {
    translate([0,0,-lift]) lock_shoe();
}
module lock_shoe() {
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
        // Seat the M6 bolt flush and retain the web under its head.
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
// The 15 mm hub has 4 mm flanges and recessed 12 mm joining screws.
plain_hub_joins=[[-7.5,7.5,1],[7.5,-7.5,-1]];
function plain_phase(j)=abs(j.x)>40 && j.z>0 ? 30 : 0;
module plain_join(j,lip=0) {
    translate([j.x,j.y,6]) rotate([0,j.z>0?0:180,0]) {
        pin(0,0,-7-lip,14+2*lip,m3,50);
        if(lip>0) pin(0,0,6,lip+eps,3.6,50);
        translate([0,0,4.1]) cylinder(h=1.9,r1=1.8,r2=3.6,$fn=50);
        rotate(plain_phase(j)) {
            pin(0,0,-6-eps-lip,3+eps+lip,nut3,6);
            if(overhang) {
                translate([-1.75,-3.25,-3-eps]) cube([3.5,6.5,.3+eps]);
                translate([-1.75,-1.75,-3-eps]) cube([3.5,3.5,.6+eps]);
            }
        }
    }
}
module plain_hub(front) {
    difference() {
        union() {
            pin(0,0,front?9.5:-follower_lip,2.5+follower_lip,28.35,50);
            pin(0,0,front?6:2.5-eps,front?3.5+eps:3.5+eps-squeeze,25,50);
        }
        for(j=plain_hub_joins) plain_join(j,follower_lip);
        for(x=[-15:15:15],y=[-15:15:15]) pin(x,y,-1-follower_lip,14+2*follower_lip,m6,50);
        for(s=[-1,1]) {
            for(t=[-15:15:15]) {
                pin(7.5*s,t,-1-follower_lip,14+2*follower_lip,m3,50);
                pin(t,7.5*s,-1-follower_lip,14+2*follower_lip,m3,50);
            }
            pin(s*7.5,s*7.5,-1-follower_lip,14+2*follower_lip,m3,50);
            pin(22.5*s,0,-1-follower_lip,14+2*follower_lip,m3,50);
            pin(0,22.5*s,-1-follower_lip,14+2*follower_lip,m3,50);
        }
    }
}
include <saddle.scad>
module print_piece(name) {
    role=bend ? lookup_role(name) : name;
    if(role=="saddle") translate([15,0,37.5]) rotate([0,90,0]) translate([0,0,-30]) saddle();
    if (role=="latch") translate([0,-16.5,-kick_back]) latch();
    if (role=="wheel") translate([0,0,wheel_depth]) rotate([180,0,0]) wheel();
    if (role=="retainer") rotate([180,0,0]) retainer();
    if (role=="back") frame(false,true);
    if (role=="front" || role=="plain_front") translate([0,0,12]) rotate([180,0,0]) frame(true);
    if (role=="insert") insert();
    if (role=="dial") translate([0,0,-seat_high]) dial();
    if (role=="base") base();
    if (role=="nut_foot") base(-1);
    if (role=="bolt_foot") base(1);
    if (role=="plain_back") frame(false);
    if (role=="plain_inner") translate([0,0,follower_lip]) plain_hub(false);
    if (role=="plain_outer") translate([0,0,12+follower_lip]) rotate([180,0,0]) plain_hub(true);
}


function lookup_role(name) = name=="upper_saddle" ? "saddle" :
    name=="upper_front" ? "front" : name=="upper_back" ? "back" :
    name=="upper_insert" ? "insert" : name=="upper_dial" ? "dial" :
    name=="upper_retainer" ? "retainer" : name=="upper_wheel" ? "wheel" :
    name=="upper_latch" ? "latch" : name;
