"""Build the editable Roblox place, including the geometry and all Luau sources."""
from pathlib import Path
import math
import random
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / '4WeeksOnARaft_0.1.0.rbxlx'
Y = (1,0,0, 0,1,0, 0,0,1)
root = ET.Element('roblox', version='4', attrib={
    'xmlns:xmime':'http://www.w3.org/2005/05/xmlmime',
    'xmlns:xsi':'http://www.w3.org/2001/XMLSchema-instance'})
for external in ('null','nil'):
    ET.SubElement(root, 'External').text = external
items = []

def number(n):
    if isinstance(n, bool):
        return str(n).lower()
    if isinstance(n, float):
        return '0' if abs(n) < 1e-7 else f'{n:.7g}'
    return str(n)

def prop(item, kind, key, value):
    e = ET.SubElement(item[0], kind, name=key)
    if kind == 'Ref':
        e.text = value.get('referent')
    elif kind == 'Color3':
        for k, v in zip('RGB', bytes.fromhex(value)):
            ET.SubElement(e,k).text = number(v/255)
    elif kind in ('Vector3', 'CoordinateFrame'):
        keys = ['X','Y','Z']
        if kind == 'CoordinateFrame':
            keys.extend(f'R{i}{j}' for i in range(3) for j in range(3))
        assert len(keys) == len(value)
        for k,v in zip(keys,value):
            ET.SubElement(e,k).text = number(v)
    else:
        e.text = number(value)

def item(parent, cls, name=None):
    obj = ET.SubElement(parent,'Item',{'class':cls,'referent':f'RBX{len(items)+1:032X}'})
    items.append(obj)
    ET.SubElement(obj,'Properties')
    prop(obj,'string','Name',name or cls)
    return obj

def flags(obj, **kwargs):
    for key, value in kwargs.items():
        prop(obj, 'bool', key, value)

def floats(obj, **kwargs):
    for key, value in kwargs.items():
        prop(obj, 'float', key, value)

def yaw(deg):
    s,c = math.sin(math.radians(deg)),math.cos(math.radians(deg))
    return (c,0,s, 0,1,0, -s,0,c)

def rz(deg):
    s,c = math.sin(math.radians(deg)),math.cos(math.radians(deg))
    return (c,-s,0, s,c,0, 0,0,1)

def part(parent, name, pos, size, color, *, rot=Y, studs=False, cyl=False,
         alpha=0, solid=False, shade=True, spawn=False):
    obj = item(parent, 'SpawnLocation' if spawn else 'Part', name)
    prop(obj,'CoordinateFrame','CFrame',(*pos,*rot))
    prop(obj,'Vector3','size',size)
    prop(obj,'Color3uint8','Color3uint8',0xff000000 | int(color,16))
    flags(obj, Anchored=True, CanCollide=solid, CanQuery=solid, CanTouch=solid,
          CastShadow=shade and alpha==0)
    prop(obj,'token','Material',256 if studs else 272)
    prop(obj,'token','shape',2 if cyl else 1)
    prop(obj,'token','TopSurface',3 if studs else 0)
    prop(obj,'token','BottomSurface',0)
    if alpha: floats(obj,Transparency=alpha)
    if spawn:
        flags(obj,Neutral=True,Enabled=True,AllowTeamChangeOnTouch=False)
        prop(obj,'int','Duration',0)
    return obj

def script(parent, name, cls, filename):
    obj = item(parent,cls,name)
    prop(obj,'ProtectedString','Source',(HERE/'src'/filename).read_text(encoding='utf-8'))
    if cls != 'ModuleScript':
        flags(obj,Disabled=False)
    return obj

ws = item(root,'Workspace')
flags(ws,StreamingEnabled=False)
prop(ws,'Vector3','GlobalWind',(5,0,8))
cam = item(ws,'Camera')
# Open Studio looking across the starboard quarter.
eye = (16.7,12.8,21.4)
focus = (0,1,0)
dx,dy,dz = (x-y for x,y in zip(eye,focus))
dist = math.hypot(dx,dy,dz)
xz = math.hypot(dx,dz)
rot = (dz/xz,-dy*dx/(xz*dist),dx/dist, 0,xz/dist,dy/dist,
       -dx/xz,-dy*dz/(xz*dist),dz/dist)
prop(cam,'CoordinateFrame','CFrame',(*eye,*rot))
prop(cam,'CoordinateFrame','Focus',(*focus,*Y))
prop(cam,'token','CameraType',5)
floats(cam,FieldOfView=65)
prop(ws,'Ref','CurrentCamera',cam)

raft = item(ws,'Model','Raft')
floor = part(raft,'Deck',(0,1.05,0),(16,0.6,16),'714929',solid=True,alpha=1)
prop(raft,'Ref','PrimaryPart',floor)
part(raft,'Spawn',(0,1.26,0),(8,0.18,8),'FFFFFF',spawn=True,alpha=1)
hull = item(raft,'Model','Hull')
pivot = part(hull,'Waterline',(0,0,0),(0.2,0.2,0.2),'FFFFFF',alpha=1)
prop(hull,'Ref','PrimaryPart',pivot)
boards = item(hull,'Folder','Planks')
pontoons = item(hull,'Folder','Pontoons')
frame = item(hull,'Folder','Beams')
ropes = item(hull,'Folder','Lashings')
# An opaque dark core makes the gaps read as joints, never windows to the ocean.
part(frame,'Backing',(0,0.805,0),(15.85,0.26,15.86),'693B24')
rng = random.Random(28)
woods = ['BD7A40','CF8B48','DB9850','C58042','CC8948','D9954B','C48346','B8753B']
for i in range(8):
    z = -7 + 2*i
    split = [-1.5,2,0,-2.5,1,2.5,-1,1.5][i]
    for j,(start,end) in enumerate(((-8,split),(split,8))):
        x=(start+end)/2
        top = 1.35 + rng.uniform(-0.012,0.012)
        col=woods[(i + j*(3 if i%2 else 2)) % len(woods)]
        part(boards,f'Plank_{i+1}{"AB"[j]}',(x,top-0.23,z),
             (end-start-0.048,0.46,1.958),col,studs=i not in (2,5))
        # Flat occasional grain, kept off the walkable studs.
        if i in (2,5):
            for k in range(2):
                part(boards,'Grain',(x+(-1)**k*0.64, top+0.006,z-0.42+0.81*k),
                     (rng.uniform(1.0,2.5),0.018,0.06),'A76533',shade=False)
    for side in (-1,1):
        if i not in (0,7):
            part(boards,'Wooden peg',(side*7.49,1.363,z+0.12),
                 (0.051,0.19,0.19),'65432B',rot=rz(90),cyl=True,shade=False)

# Low beams, exposed crossbar ends and four orange drums with ivory markings.
for sign in (-1,1):
    part(frame,'Runner',(sign*4.6,0.42,0),(0.9,0.69,16.5),'87502D')
    part(frame,'Crossbar',(0,0.47,sign*6.53),(16.85,0.64,0.91),'945631')
    for end in (-1,1):
        x,z = sign*7.44, end*3.42
        part(pontoons,'Float',(x,-0.088,z),(5.14,1.82,1.82),'E5632B',rot=yaw(90),cyl=True)
        for d in (-1,1):
            for name,offset,depth,width,col in (
                ('Rim',2.44,0.17,1.925,'733D27'),
                ('Stripe',1.57,0.47,1.84,'FFF0C9'),
                ('Band',0.91,0.16,1.96,'403E40')):
                part(pontoons,name,(x,-0.088,z+d*offset),(depth,width,width),col,
                     rot=yaw(90),cyl=True)
        # Crossed hemp straps loop around each projecting beam end.
        x,z=sign*7.03,end*7.04
        for d in (-1,1):
            part(ropes,'Cross tie',(x,1.449+0.078*d/2,z),
                 (1.86,0.19,0.19),'F2CD86' if d==1 else 'D7A15E',
                 rot=yaw(d*44),cyl=True)
            part(ropes,'Side tie',(sign*8.049,0.88,z+0.235*d),
                 (1.23,0.172,0.172),'E6BA70',rot=rz(90),cyl=True)
            part(ropes,'End tie',(x+0.235*d,0.88,end*8.048),
                 (1.23,0.172,0.172),'E6BA70',rot=rz(90),cyl=True)
            part(ropes,'Return side',(sign*7.49,0.28,z+0.235*d),
                 (1.24,0.158,0.158),'C89354',cyl=True)
            part(ropes,'Return end',(x+0.235*d,0.28,end*7.38),
                 (1.44,0.158,0.158),'C89354',rot=yaw(90),cyl=True)
        # Parallel wraps bind each side of a corner and anchor the X.
        for d in (-1,1):
            for dx,dz,angle in ((0.56,0,0),(0,0.56,90)):
                part(ropes,'Wrap',(x+sign*dx+d*0.235*(dz>0),1.423,z+end*dz+d*0.235*(dx>0)),
                     (1.01,0.18,0.18),'E6BA70',rot=yaw(angle),cyl=True)

# Softly shaded stepped bricks against the sky. No ground shadows.
clouds = item(ws,'Model','Clouds')
for i in range(13):
    angle = i*math.tau/13 + rng.uniform(-0.095,0.095)
    dist = rng.uniform(178,302)
    x,z = math.sin(angle)*dist, math.cos(angle)*dist
    y = rng.uniform(42,85)
    width = rng.uniform(29,66)
    rot = yaw(math.degrees(angle))
    for k,(dx,h,w,deep,col) in enumerate((
            (0,0,1,0.37,'EEF8FF'),(-0.10,5,0.69,0.34,'FFFFFF'),
            (0.14,9.1,0.31,0.28,'FCFEFF'))):
        px = x + math.cos(angle)*width*dx
        pz = z - math.sin(angle)*width*dx
        part(clouds,'Cumulus',(px,y+h,pz),(width*w,5.4,width*deep),col,rot=rot,shade=False)

# An edit-mode surface so opening the place doesn't show a raft in the void.
# The server swaps this whole model for real, swimmable water at startup.
preview = item(ws,'Model','StudioSea')
part(preview,'Preview',(0,-1,0),(1280,2,1280),'218DD3',shade=False)
for i in range(54):
    radius = rng.uniform(11.6,47)
    theta = rng.random()*math.tau
    part(preview,'Glint',(math.cos(theta)*radius,0.029,math.sin(theta)*radius),
         (rng.uniform(0.8,4.5),0.05,rng.uniform(0.12,0.4)),
         rng.choice(['98E1EC','55B8EA','D9F9FF']),shade=False,alpha=0.24,rot=yaw(rng.uniform(-15,15)))
for side in (-1,1):
    for i in range(12):
        part(preview,'Wake',(side*(8.23+2.7*(i/12)**2+rng.uniform(0,0.45)),0.03,-7+1.85*i),
             (rng.uniform(0.2,0.6),0.08,rng.uniform(0.9,2.1)),'E8FDFF',
             rot=yaw(side*(4+i)),shade=False,alpha=0.11+0.055*i)

light = item(root,'Lighting')
prop(light,'string','TimeOfDay','14:25:00')
prop(light,'token','LightingStyle',1)
flags(light, GlobalShadows=True,PrioritizeLightingQuality=False)
floats(light, Brightness=2.25, GeographicLatitude=24, ExposureCompensation=0.03,
       EnvironmentDiffuseScale=0.28, EnvironmentSpecularScale=0.3,
       ShadowSoftness=0.32, FogStart=95, FogEnd=405)
for key, color in [('Ambient','677185'),('OutdoorAmbient','98A7BB'),
                   ('ColorShift_Top','151006'),('FogColor','B6E2FC')]:
    prop(light,'Color3',key,color)
rays = item(light,'SunRaysEffect','Sunlight')
floats(rays,Intensity=0.032,Spread=0.66)
starter = item(root,'StarterPlayer')
prop(starter,'token','GameSettingsAvatar',0)
flags(starter,LoadCharacterAppearance=True)
floats(starter,CameraMaxZoomDistance=38,CameraMinZoomDistance=0.5)
scripts = item(starter,'StarterPlayerScripts')
script(scripts,'Sailing','LocalScript','Sailing.client.luau')
script(scripts,'Ambience','LocalScript','Ambience.client.luau')
script(item(root,'ServerScriptService'),'Ocean','Script','Ocean.server.luau')
script(item(root,'ReplicatedStorage'),'Motion','ModuleScript','Motion.luau')
if __name__ == '__main__':
    file = Path(sys.argv[1]) if len(sys.argv)>1 else DEFAULT
    ET.ElementTree(root).write(file,encoding='utf-8',xml_declaration=False)
    print(f'{file}: {len(items)} instances, {file.stat().st_size:,} bytes')
