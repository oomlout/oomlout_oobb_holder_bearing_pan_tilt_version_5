"""Blender studio view of the 11-unit tilt with the OOBB iPhone holder."""
import json
from math import cos, sin, pi, radians
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
from render_catalogue import material, aim

job=json.loads(Path(sys.argv[-1]).read_text())
out=Path(job["output"])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=job["samples"]
scene.cycles.use_denoising=True
scene.cycles.max_bounces=6
scene.render.resolution_x=2100
scene.render.resolution_y=1450
scene.render.resolution_percentage=48 if job["preview"] else 100
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.unit_settings.system="METRIC"
scene.unit_settings.length_unit="MILLIMETERS"
scene.world=bpy.data.worlds.new("Daylight")
scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.83,.89,1,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=.42
prefs=bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type="OPTIX"
    prefs.get_devices()
    if any(d.type=="OPTIX" for d in prefs.devices):
        for d in prefs.devices:
            d.use=d.type=="OPTIX"
        scene.cycles.device="GPU"
except (TypeError,RuntimeError):
    pass

def shader(m):
    return m.node_tree.nodes.get("Principled BSDF")

teal=material("OOBB teal",(0,177,183),.36)
black=material("Black PLA",(25,28,32),.36)
gold=material("Sunflower yellow",(254,198,1),.34)
steel=material("Socket hardware",(192,201,211),.24)
shader(steel).inputs["Metallic"].default_value=.87
glass=material("Black glass",(13,18,26),.19)
shader(glass).inputs["Metallic"].default_value=.32
bezel=material("Anodised graphite",(40,44,52),.3)
shader(bezel).inputs["Metallic"].default_value=.6

materials={"#00B1B7":teal,"#17191B":black,"#FEC601":gold,"#B5BEC6":steel,
           "case":teal,"phone":glass,"adapters":gold,"shims":steel,
           "hub_bolts":steel,"buttons":bezel,"corner_bolts":steel,"rear_nuts":steel}
names={"#00B1B7":"Frames and base","#17191B":"Rotating hubs and wheels","#FEC601":"Index clips",
       "#B5BEC6":"Bearing and frame hardware","case":"OOBB 11 x 7 phone case","phone":"iPhone 11",
       "adapters":"Front 90 degree plates","corner_bolts":"M6 x 35 case bolts and washers",
       "hub_bolts":"Transverse M6 bolts","shims":"Half millimetre shims","buttons":"Button inserts and shell screws",
       "rear_nuts":"M3 nuts"}
points=[]
for role,path in job["parts"].items():
    bpy.ops.wm.stl_import(filepath=path)
    obj=bpy.context.object
    obj.name=names[role]
    obj.scale=(.001,)*3
    obj.data.materials.append(materials[role])
    bpy.context.view_layer.update()
    points.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
    if role not in ("phone","buttons","shims"):
        bevel=obj.modifiers.new(name="Edge highlights",type="BEVEL")
        bevel.width=.115 if role not in ("#B5BEC6","corner_bolts","hub_bolts") else .065
        bevel.segments=3
        bevel.limit_method="ANGLE"
        bevel.angle_limit=.62
        bevel.harden_normals=True

# A locally generated abstract wallpaper on a rounded screen surface.
def display_material():
    w,h=1536,720
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    x=xx/(w-1)
    y=yy/(h-1)
    def blend(start,end,t):
        t=np.clip(t,0,1)[...,None]
        return (1-t)*np.array(start)+t*np.array(end)
    rgb=blend((.03,.12,.31),(.18,.77,.89),.1+y*.82+x*.32)
    def circle(cx,cy,r,c1,c2,slope):
        nonlocal rgb
        dist=np.hypot((x-cx)*w/h,y-cy)
        amount=np.clip((r-dist)*h,0,1)[...,None]
        shade=blend(c1,c2,.5+(y-cy)*slope*.53+(x-cx)*.80)
        shade+=.10*np.exp(-18*np.abs(dist-r))[...,None]
        rgb=rgb*(1-amount)+amount*shade
    circle(.13,1.21,.99,(.96,.15,.23),(1,.70,.29),1.12)
    circle(.78,1.23,.83,(.10,.27,.84),(.17,.95,.99),1.15)
    circle(.01,-.53,1.15,(.09,.07,.35),(.08,.46,.94),.78)
    circle(.86,-.64,1.02,(.35,.07,.62),(.99,.23,.39),.89)
    circle(.51,-.56,.86,(.06,.07,.21),(.17,.15,.62),.86)
    rgb=np.clip(rgb*(.85+.24*y[...,None])+.12*np.exp(-3.3*((x-.23)**2+(y-.99)**2))[...,None],0,1)
    image=bpy.data.images.new("Dawn • original screen artwork",width=w,height=h,alpha=True)
    rgba=np.ones((h,w,4),dtype=np.float32)
    rgba[:,:,:3]=rgb
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    m=material("Display",(5,8,10),.23)
    p=shader(m)
    p.inputs["Emission Strength"].default_value=.76
    p.inputs["Specular IOR Level"].default_value=.18
    tex=m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image=image
    m.node_tree.links.new(tex.outputs[0],p.inputs["Emission Color"])
    return m

local=(Matrix.Translation((job["x"]*.001,0,job["z"]*.001)) @
       Matrix.Rotation(radians(job["angle"]),4,'X') @ Matrix.Translation((0,.015,-.019)))
def panel(name,x,y,z,w,h,r,mat,uv=False):
    corners=[]
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(17):
            a=(i+j/16)*pi/2
            corners.append((sx*(w/2-r)+r*cos(a),sy*(h/2-r)+r*sin(a)))
    vertices=[((x+dx)*.001,(y+dy)*.001,z*.001) for dx,dy in corners]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],[tuple(range(len(vertices)))])
    mesh.update()
    if uv:
        layer=mesh.uv_layers.new(name="Screen")
        for i,(dx,dy) in enumerate(corners):
            layer.data[i].uv=(.5+dx/w,.5+dy/h)
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    obj.matrix_world=local
    obj.data.materials.append(mat)

panel("Retina display",0,0,10.18,138.6,65.0,8.2,display_material(),True)
panel("Sensor notch",67.8,0,10.21,7,31,3.4,glass)
panel("Earpiece",66.8,0,10.23,1.3,10.4,.63,bezel)
panel("Front lens",66.8,-8.3,10.24,2,2,.995,material("Sapphire",(27,43,64),.13))
panel("Gesture indicator",0,-29.7,10.23,33,.85,.42,material("White",(245,247,255),.25))

target=Vector((0,0,.061))
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,-.00965))
plane=bpy.context.object
plane.name="Studio sweep"
plane.data.materials.append(material("Warm white",(241,243,244),.79))
for name,pos,power,size,tint in [
    ("Key",(-.23,-.34,.51),3.9,.37,(1,.95,.88)),
    ("Fill",(.42,-.16,.23),1.7,.31,(.79,.90,1)),
    ("Edge",(-.03,.35,.36),4.5,.29,(.88,.96,1)),
]:
    lamp=bpy.data.lights.new(name,"AREA")
    lamp.energy=power
    lamp.shape="DISK"
    lamp.size=size
    lamp.color=tint
    lamp_obj=bpy.data.objects.new(name,lamp)
    scene.collection.objects.link(lamp_obj)
    lamp_obj.location=Vector(pos)
    aim(lamp_obj,target)
camera=bpy.data.cameras.new("Product camera")
camera.type="ORTHO"
camera.clip_start=.001
obj=bpy.data.objects.new(camera.name,camera)
scene.collection.objects.link(obj)
scene.camera=obj
obj.location=target+Vector((.43,-1,.91)).normalized()*.85
aim(obj,target)
bpy.context.view_layer.update()
view=obj.matrix_world.inverted()
coords=np.array([view@p for p in points])
center=.5*(coords.min(axis=0)+coords.max(axis=0))
obj.location+=obj.matrix_world.to_quaternion() @ Vector((center[0],center[1],0))
extents=np.ptp(coords,axis=0)
camera.ortho_scale=max(extents[0],extents[1]*scene.render.resolution_x/scene.render.resolution_y)*1.10
scene.render.filepath=str(out/"iphone11.png")
if not job["preview"]:
    bpy.context.preferences.filepaths.save_version=0
    scene.render.filepath="//iphone11.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"iphone11.blend"),compress=True)
bpy.ops.render.render(write_still=True)
