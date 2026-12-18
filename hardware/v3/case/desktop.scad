// WL-03 Rev A, mm. View from front. Y grows toward the display row.
part = "assembly"; // [assembly,tray,lid,cut]
$fn = 72;
w=211.2; h=104.52; edge=9.08;
module mounts() {
  for(x=[edge,w-edge], y=[edge,h-edge])
    translate([x,y,0]) children();
}
module profile() {
  translate([4,4]) offset(r=4) square([w-8,h-8]);
}
module tray(){
  difference(){
    union(){
      difference(){
        linear_extrude(41.6) profile();
        translate([2.6,2.6,3]) cube([w-5.2,h-5.2,42]);
        translate([w-5,h-78,16]) cube([7,30,30]);
      }
      mounts() cylinder(d=8,h=10);
    }
    translate([0,0,-1]) mounts() cylinder(d=3.6,h=13);
  }
}
module cut(){
  difference(){
    profile();
    mounts() circle(d=3.6);
    translate([189.42,h-19.24]) circle(d=12.3);
  }
}
module lid(){linear_extrude(3) cut();}
if(part=="cut") cut();
if(part=="tray") tray();
if(part=="lid") lid();
if(part=="assembly"){
  color("#202735") tray();
  color("#143f36") translate([4,4,10]) cube([203.2,96.52,1.6]);
  color("silver") translate([0,0,11.6]) mounts()
    difference(){cylinder(d=6,h=30);cylinder(d=3.5,h=30);}
  color("#e0faff",.24) translate([0,0,41.6]) lid();
  color("#d3582e") translate([189.42,h-19.24,20]) cylinder(d=12,h=29);
  for(i=[0:7]){
    x=17.97+21.59*i;
    color("#292929") translate([x-6.35,h-19.24-9.525,11.6]) cube([12.7,19.05,8]);
    color("#191921") translate([x-5,h-82.74-10,11.6]) cube([10,20,12]);
  }
}
