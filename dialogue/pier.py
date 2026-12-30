"""Reusable, procedural 3D seaside set. Coordinates in Town-2 character units."""
from math import cos, sin, pi
import random

import bmesh
import bpy as b
from mathutils import Vector

sc=b.context.scene
cache={}
materials={}
white="FFF4D9"
navy="183664"
gold="FFB52D"
rose="FF3963"

def rgb(s):
    return tuple((int(s[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)

def paint(color,gloss=.48,metal=0,glow=0,texture=None):
    if not isinstance(color,str):
        return color
    key=(color,gloss,metal,glow,texture)
    if key in materials:
        return materials[key]
    m=b.data.materials.new("Pier."+color)
    materials[key]=m
    m.use_nodes=True
    m.diffuse_color=rgb(color)
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    shader=nodes.get("Principled BSDF")
    for slot,value in [("Base Color",rgb(color)),("Roughness",gloss),("Metallic",metal),("Emission Color",rgb(color)),("Emission Strength",glow)]:
        shader.inputs[slot].default_value=value
    if glow:
        m.cycles.emission_sampling='NONE'
    if texture:
        tex=nodes.new("ShaderNodeTexNoise")
        mapping=nodes.new("ShaderNodeVectorMath")
        mapping.operation='MULTIPLY'
        mapping.inputs[1].default_value=(2,22,3) if texture=="wood" else (1.3,6,2)
        link(nodes.new('ShaderNodeTexCoord').outputs['Object'],mapping.inputs[0])
        link(mapping.outputs[0],tex.inputs['Vector'])
        tex.inputs["Scale"].default_value=1.35
        tex.inputs["Detail"].default_value=2
        ramp=nodes.new("ShaderNodeValToRGB")
        a,z=ramp.color_ramp.elements
        a.position=.29
        z.position=.75
        a.color=rgb(color)
        z.color=rgb("28EBD5" if texture=="sea" else "ECAC64")
        link(tex.outputs[0],ramp.inputs[0])
        link(ramp.outputs[0],shader.inputs["Base Color"])
        bump=nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=.21 if texture=="sea" else .13
        bump.inputs["Distance"].default_value=.07
        link(tex.outputs[0],bump.inputs["Height"])
        link(bump.outputs[0],shader.inputs["Normal"])
    return m

def obj(name,data,p,mat=None,parent=None):
    o=b.data.objects.new(name,data)
    sc.collection.objects.link(o)
    o.parent=parent
    o.location=p
    if mat and not data.materials:
        data.materials.append(paint(mat))
    return o

def solid(name,p,size,mat,style="cube",edge=0,parent=None,rot=(0,0,0)):
    # Share geometry including rounded edges. A thousand props need very few meshes.
    mat=paint(mat)
    ident=(style,tuple(size),mat,edge)
    if ident not in cache:
        mesh=b.data.meshes.new(name)
        bm=bmesh.new()
        if style=="cube":
            bmesh.ops.create_cube(bm,size=1)
        elif style=="ball":
            bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=.5)
        else:
            bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=.5,radius2=.5*style,depth=1)
        bmesh.ops.scale(bm,vec=size,verts=list(bm.verts))
        if edge:
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=edge,segments=3,affect='EDGES')
        if style=="ball":
            for face in bm.faces:
                face.smooth=True
        bm.to_mesh(mesh)
        bm.free()
        cache[ident]=mesh
    o=obj(name,cache[ident],p,mat,parent)
    o.rotation_euler=rot
    return o

def box(name,p,size,color,r=.04,**kw):
    return solid(name,p,size,color,edge=r,**kw)

def ball(name,p,size,color,**kw):
    return solid(name,p,size,color,"ball",**kw)

def tube(name,p,d,h,color,top=1,**kw):
    return solid(name,p,(d,d,h),color,top,**kw)

def rope(name,points,r,color,parent=None):
    cu=b.data.curves.new(name,"CURVE")
    cu.dimensions="3D"
    cu.bevel_depth=r
    cu.bevel_resolution=2
    spline=cu.splines.new("POLY")
    spline.points.add(len(points)-1)
    for pt,pos in zip(spline.points,points):
        pt.co=(*pos,1)
    return obj(name,cu,(0,0,0),color,parent)

def polygon(name,verts,faces,mat,parent=None):
    mesh=b.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    return obj(name,mesh,(0,0,0),mat,parent)

def lettering(label,p,h,color):
    cu=b.data.curves.new(label,'FONT')
    cu.body=label
    cu.size=h
    cu.align_x='CENTER'
    cu.align_y='CENTER'
    cu.extrude=.035
    cu.bevel_depth=.02
    o=obj(label,cu,p,color)
    o.rotation_euler.x=pi/2

def sky(plan,rng):
    blue,horizon,warm,red,green,yellow=plan["colors"]
    sunset=plan["theme"]=="sunset"
    world=b.data.worlds.new("Summer gradient")
    sc.world=world
    world.use_nodes=True
    n=world.node_tree.nodes
    link=world.node_tree.links.new
    split=n.new("ShaderNodeSeparateXYZ")
    link(n.new("ShaderNodeTexCoord").outputs["Normal"],split.inputs[0])
    remap=n.new('ShaderNodeMapRange')
    remap.inputs[1].default_value=.12
    remap.inputs[2].default_value=-.64
    link(split.outputs[2],remap.inputs[0])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=rgb(warm)
    ramp.color_ramp.elements[1].color=rgb(blue)
    ramp.color_ramp.elements.new(.35).color=rgb(horizon)
    link(remap.outputs[0],ramp.inputs[0])
    mix=n.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value=rgb("FFE1F4" if sunset else "BCCEE7")
    link(n.new('ShaderNodeLightPath').outputs["Is Camera Ray"],mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],n["Background"].inputs[0])
    n["Background"].inputs[1].default_value=1.15
    sc.view_settings.view_transform="AgX"
    sc.view_settings.look="AgX - Medium High Contrast"
    sc.view_settings.exposure=-.41
    for name,p,power,size,color in [
        ("Golden key",(-6,-6,11),1150,4.5,"FFD3A2"),
        ("Cool fill",(5,-6,6),370,5,"C6EBFF"),
        ("Sun rim",(3,4,9),3100,3.8,"FFDA9D")]:
        light=b.data.lights.new(name,"AREA")
        light.energy=power
        light.shape="DISK"
        light.size=size
        light.color=rgb(color)[:3]
        o=obj(name,light,p)
        o.rotation_euler=(Vector((0,0,3))-o.location).to_track_quat("-Z","Y").to_euler()
    sun=b.data.lights.new("Soft sunshine","SUN")
    sun.energy=1.92
    sun.angle=.18
    sun.color=rgb(warm)[:3]
    obj("Soft sunshine",sun,(0,0,10)).rotation_euler=(.35,.58,-.2)
    cloud=paint("FFE4DC" if sunset else "FFFAF1",glow=.34)
    for k in range(-5,6):
        x=k*13
        z=rng.uniform(7,18) if k%2 else rng.uniform(19,25)
        for i in range(-3,4):
            h=(4.5-abs(i))*rng.uniform(.8,2)
            ball("Cumulus",(x+i*1.9,42+rng.uniform(-1,1),z+h*.38),(6,5,h),cloud)
    for i in range(21):
        ball("Distant hills",((i-10)*5,32+rng.random()*6,-2),(10,9,rng.uniform(4.5,12)),paint(rng.choice(["4DA9BA","73BFBA","4993B3"]),glow=.28))

def lighthouse(x,y):
    for i in range(12):
        ball("Headland",(x+cos(i*2)*2,y+sin(i*2)*2,-.55),(3.8,4,3.6-i*.11),"5084A3" if i%2 else "3F6893")
    for i in range(5):
        d=3-i*.24
        tube("Lighthouse",(x,y,1.56+i*1.32),d,1.33,white if i%2==0 else "FF4536",(d-.24)/d)
        if i%2==0:
            box("Porthole",(x,y-d*.48,1.6+i*1.32),(.46,.19,.72),navy,.08)
    for z,d,h,c in [(7.6,2.85,.29,navy),(8.44,1.7,1.5,paint("FFDF4D",glow=2)),(9.26,2.52,.21,navy)]:
        tube("Beacon",(x,y,z),d,h,c)
    tube("Roof",(x,y,9.86),2.6,1.15,rose,.04)
    for i in range(8):
        tube("Frame",(x+.89*cos(i*pi/4),y+.89*sin(i*pi/4),8.47),.1,1.54,navy)

def kiosk(x,y,c):
    pink,teal=c
    box("Gelateria",(x,y,3.32),(8,4,6.65),teal,.18)
    box("Recess",(x,y-2,3.36),(7,.22,4),navy,.11)
    for i in range(7):
        a=x+i-3
        box("Glazed tiles",(a,y-2.09,1.05),(.95,.25,2.08),white if i%2 else pink)
        tube("Jar",(a,y-2.25,2.67),.62,.9,[rose,teal,gold,white][i%4])
        tube("Lid",(a,y-2.25,3.17),.7,.14,white)
    box("Counter",(x,y-2.29,2.19),(8,1.1,.24),gold,.09)
    box("Cornice",(x,y,6.8),(8.25,4.32,.42),white,.14)
    for i in range(11):
        a=x+(i-5)*.76
        col=white if i%2 else pink
        box("Canvas",(a,y-2.91,5.75),(.77,2.14,.18),col,.075,rot=(.32,0,0))
        box("Valance",(a,y-3.87,5.23),(.76,.19,.62),col,.09)
        ball("Scallop",(a,y-3.87,4.98),(.76,.19,.65),col)
    box("Marquee",(x,y-1.6,7.54),(7.7,.47,1.82),pink,.2)
    lettering("GELATO",(x,y-1.88,7.56),1.43,paint(white,glow=.7))
    tube("Waffle cone",(x+2.5,y-2.2,7.6),.07,2.35,gold,24)
    for i,col in enumerate([pink,white,teal]):
        ball("Sorbet",(x+2.5,y-2.2,8.85+i*.44),(2-i*.31,2-i*.31,1.46),col)

def foliage(x,y,rng,spring):
    tube("Trunk",(x,y,2.8),.72,6,"90432B",.66)
    colors=["FF76AE","FFA8B5","FFBDDA"] if spring else ["00A77F","57CC58","AEDC3A"]
    for i in range(14):
        a=2*pi*i/14
        if spring:
            ball("Cherry",(x+1.55*sin(a),y+1.55*cos(a),5.9+rng.random()*2),(3.3,3.2,2.95),colors[i%3])
        else:
            verts=[]
            for j in range(9):
                t=j/8
                for side in (-1,0,1):
                    w=side*.51*sin(t*pi)
                    verts.append((x+3.35*t*cos(a)-w*sin(a),y+3.35*t*sin(a)+w*cos(a),5.7+(1.35+i%3*.39)*sin(2.9*t)-1.21*t-.24*abs(side)*sin(t*pi)))
            polygon("Palm frond",verts,[(j,j+1,j+4,j+3) for j in range(24) if j%3!=2],colors[i%3])
    for j in range(6):
        tube("Bark",(x,y,.75+j*.82),.75-j*.035,.1,"854435")

def planter(x,y,rng,red):
    box("Planter",(x,y,.5),(3.5,1.2,1),"268DB4",.14)
    box("Pot rim",(x,y,.94),(3.7,1.32,.21),white,.07)
    for i in range(13):
        px=x+rng.uniform(-1.5,1.5)
        py=y+rng.uniform(-.45,.45)
        z=rng.uniform(1.2,1.96)
        ball("Leaf",(px,py,1.28),(.45,.44,.98),"31B76F",rot=(0,rng.uniform(-1,1),0))
        if i%2:
            for j in range(5):
                a=j*2*pi/5
                ball("Petal",(px+.16*cos(a),py-.14,z+.16*sin(a)),(.27,.18,.27),red if i%3 else white)
            ball("Pollen",(px,py-.25,z),(.23,.17,.23),gold)

def waterfront(plan):
    rng=random.Random(plan["seed"])
    blue,horizon,warm,red,green,yellow=plan["colors"]
    sky(plan,rng)
    box("Lagoon",(0,15,-1.62),(150,110,.4),paint("0088BB",.21,.24,texture="sea"),0)
    for i in range(120):
        ball("Foam",(rng.uniform(-20,20),rng.uniform(6,23),-1.4),(rng.uniform(.3,2),.12,.025),paint("BFFFFF",glow=.48))
    lighthouse(plan["tower"]-4.28,19)
    kiosk(-6.3,8.7,(red,green))
    for x,y in [(-9,2),(-2.2,10),(7.4,4),(12,4),(-13,10)]:
        foliage(x,y,rng,plan["theme"]=="sakura")
    boards=[paint(col,.32,.05,texture="wood") for col in ["A85439","C77C4E","C37045"]]
    for i in range(18):
        for j in range(-2,3):
            box("Board",(j*7+3.5*(i%2),i*.81-8,-.143),(6.97,.793,.28),rng.choice(boards),.035)
    for i in range(-5,6):
        x=i*2.7
        box("Post",(x,4.82,1.19),(.31,.31,2.36),white)
        box("Cap",(x,4.82,2.4),(.45,.45,.17),gold)
        if i<5:
            rope("Rigging",[(x+j*2.7/12,4.82,1.72-.65*sin(j*pi/12)) for j in range(13)],.075,"E4AF63")
    for x,y in [(-4.4,2.4),(4.86,3.2),(-5.4,-3),(6.5,-2.35)]:
        planter(x,y,rng,red)
    for k in range(2):
        def spot(a):
            return (a,3.48+k*7,8.18+1.95*k+2.35*(a/11)**2+.21*a*(1-2*k))
        rope("Festoon",[spot(j/2) for j in range(-36,37)],.036,navy)
        for j in range(-12,13):
            x,y,z=spot(1.38*j+.7*k)
            color=[rose,gold,green,white,"A85BFF"][j%5]
            triangle=[spot(x-.48),spot(x+.48),(x+.16,y+.14,z-.99)]
            polygon("Bunting",triangle,[(0,1,2)],paint(color,glow=.18))
            ball("Fairy light",spot(x+.67),(.23,.23,.26),paint("FFE192",glow=4))

    for x,y in [(-4,15),(10.7,18),(6.1,10.3)]:
        sailboat(x,y,rng.choice([rose,gold,green]))
    for x,y in [(-6.4,3.8),(6.8,4.52)]:
        tube("Lacquered pole",(x,y,4.21),.155,8.5,navy)
        ball("Finial",(x,y,8.45),(.44,.44,.44),gold)
        for k in range(3):
            z=4.3+k*1.27
            ball("Paper lantern",(x-.4,y,z),(.88,.9,1.06),paint(red,glow=.22))
            for a in range(-2,3):
                tube("Rib",(x-.4,y,z+a*.17),.89-.05*a*a,.038,gold)
            tube("Tassel",(x-.4,y,z-.56),.1,.22,gold)

def sailboat(x,y,c):
    hull=ball("Sloop",(x,y,-1.23),(3.8,1.08,.87),c)
    box("Gunwale",(x,y,-1.03),(3.48,.94,.18),white,.075)
    tube("Mast",(x,y,.84),.085,4.16,navy)
    polygon("Sail",[(x+.1,y,-.68),(x+1.65,y,-.68),(x+.1,y,2.77)],[(0,1,2)],white)
    polygon("Jib",[(x-.13,y,-.65),(x-1.59,y,-.65),(x-.13,y,2.19)],[(0,1,2)],c)
