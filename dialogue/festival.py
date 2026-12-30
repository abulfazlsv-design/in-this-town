"""Block a three-beat balloon chase with the existing School V2 actors."""
import json
from math import cos,sin,pi
import random

import bpy as b
from mathutils import Vector

from performance import track, smooth, bump, keys
from pier import obj, polygon, ball, paint, rope, tube, waterfront, navy, white
from storyboard import plan


def balloon(color):
    root=obj("Stella",None,(0,0,0))
    # Inflated five-lobed foil envelope with a raised welded seam.
    n=100
    def rim(i):
        a=i*2*pi/n
        r=1.46*(1+.19*cos(5*a)-.023*cos(10*a))
        return r*sin(a), r*cos(a)
    verts=[]
    for j in range(25):
        a=(j-12)*pi/24
        for i in range(n):
            x,z=rim(i)
            verts.append((x*cos(a),.84*sin(a),z*cos(a)))
    mesh=polygon("Foil",verts,[(k,k+n,k+n+1 if k%n<n-1 else k+1,k+1 if k%n<n-1 else k+1-n) for k in range(24*n)],paint(color,.23,.27,.12),root)
    for face in mesh.data.polygons:
        face.use_smooth=True
    rope("Seam",[(rim(i)[0],0,rim(i)[1]) for i in range(n+1)],.038,"FFE471",root)
    for side in (-1,1):
        ball("Button eye",(.4*side,-.8,.07),(.2,.15,.34),navy,parent=root)
        ball("Spark",(.4*side-.025,-.88,.14),(.084,.035,.086),white,parent=root)
        ball("Blush",(.62*side,-.75,-.16),(.32,.08,.14),"FF6451",parent=root)
    rope("Smile",[(i*.022,-.84,-.23+.14*(i/9)**2) for i in range(-9,10)],.036,navy,root)
    tube("Knot",(0,0,-1.23),.37,.38,color,.27,parent=root)
    ball("Reflection",(-.42,-.697,.68),(.42,.095,.15),paint("FFF6D6",glow=1.15),rot=(0,-.52,0),parent=root)
    root.scale=(.88,.88,.88)
    return root


class Festival:
    def __init__(self,sc,data,cast,out):
        self.p=p=plan(data)
        self.cast=cast
        self.sc=sc
        self.duration=data["duration"]
        (out/"direction.json").write_text(json.dumps(p,indent=2))
        keep={sc.camera}
        for rig in cast.values():
            keep.update([rig[0],*rig[0].children_recursive])
        # Only the loaded working copy is changed.
        b.data.batch_remove(ids=[o for o in sc.objects if o not in keep])
        waterfront(p)
        self.star=balloon(p["balloon"])
        self.string=rope("Silk cord",[(0,0,0)]*13,.035,"BA3540")
        rng=random.Random(p["seed"])
        self.flecks=[]
        for i in range(60):
            col=rng.choice(p["colors"][3:]+["FE7BA1","FFF4BC"])
            bit=ball("Festival confetti",(0,0,0),(.118,.054,.25),col)
            self.flecks.append((bit,rng.uniform(-9,8),rng.uniform(1.65,4.6),rng.uniform(0,12)))
        sc.camera.data.dof.use_dof=True
        sc.camera.data.dof.aperture_fstop=1.15
        sc.camera.data.sensor_fit="VERTICAL"
        sc.camera.data.sensor_height=32
        sc.cycles.use_adaptive_sampling=False
        sc.render.image_settings.compression=8

    def pose(self,t,f,eyes):
        p=self.p
        hit,lift=p["catch"],p["lift"]
        rise=smooth(t,lift-.08,self.duration+.06)
        reach=smooth(t,.0,hit*.52)
        pull=bump(t,lift+.22,.31)
        jump=bump(t,hit+.09,.38)
        land=bump(t,hit+.5,.2)
        for name,(root,body,head,arms,legs) in self.cast.items():
            first=name==p["lead"]
            if first:
                step=smooth(t,.08,.75)
                look=smooth(t,lift,lift+.58)
                back=bump(t,lift+.6,.53)
                root.location=(-3.06+.95*step-.55*bump(t,1.24,.61),.06,.24*bump(t,.36,.33)+.45*bump(t,lift+.81,.38))
                root.rotation_euler.z=.53-.22*back
                body.rotation_euler=(.16*reach-.32*back,.16*bump(t,.37,.45)-.21*back,-.14*step)
                head.rotation_euler.x=-.19-.19*reach-.27*look+.2*back+.045*sin(t*16)
                head.rotation_euler.y=-.12+.36*back
                head.rotation_euler.z=-.12+.16*look
                arms[1].rotation_euler=(-.97+.44*reach+1.12*bump(t,1.31,.68),-2.23-.44*reach+2.58*smooth(t,.38,.84)-1.77*back,.09)
                arms[0].rotation_euler=(.27-.88*back,.76+.47*reach+.68*back,-.19)
                legs[0].rotation_euler=(.5*bump(t,.4,.36)+.74*bump(t,lift+.8,.4),.09,0)
                legs[1].rotation_euler=(-.31*bump(t,.38,.35),-.12,0)
                shock=.85*bump(t,.28,.46)+back
                gaze=.058
            else:
                drift=smooth(t,.61,hit+.29)
                kick=sin((t-lift)*11)
                root.location=(4.03-1.92*drift+.32*sin(rise*3.2),.28-.31*drift,.91*jump+3.46*rise)
                root.rotation_euler.z=-.57+.32*drift+.21*rise
                body.rotation_euler=(-.12*jump+.14*land,-.17*jump+.22*rise+.1*pull,.15*sin(t*5))
                body.location.z=2.04-.16*land-.16*bump(t,hit-.3,.2)
                head.rotation_euler.x=-.27*jump+.07*sin(10*t)+.37*rise-.16*pull
                head.rotation_euler.y=.12-.24*pull-.19*rise
                head.rotation_euler.z=.15-.53*rise
                grab=smooth(t,hit-.34,hit+.03)
                arms[0].rotation_euler=(-.59+.39*grab,.16+2.55*grab-.36*land+.22*rise,.18)
                arms[1].rotation_euler=(.51*jump-.62*pull,-.51-.82*jump-.8*pull-.94*rise-.5*rise*kick,0)
                legs[0].rotation_euler=(.69*jump+rise*(.68+.56*kick),.22*jump+.19*rise,0)
                legs[1].rotation_euler=(-.56*jump+rise*(-.52-.58*kick),-.25*jump-.24*rise,0)
                shock=jump+pull*.74+1.15*rise
                gaze=-.048
            blink=bump(t,hit+.49 if not first else hit+.19,.08)
            eyes[name].act(f,gaze,.034-.078*rise*(not first),(1+.21*shock)*(1-.96*blink),.08*shock,-.21*shock,.039*sin(9*t))
            for o in [root,body,head,*arms,*legs]:
                keys(f,o,"location","rotation_euler")
        b.context.view_layer.update()
        hands=[self.cast[n][3][int(n==p["lead"])].matrix_world @ Vector((0,-.22,-1.34)) for n in (p["lead"],next(k for k in self.cast if k!=p["lead"]))]
        # Float on a separate arc until Rio actually grabs the loose end.
        if t < .09 or not hasattr(self,"release"):
            self.release=hands[0].copy()
        u=smooth(t,.09,hit)
        handle=self.release.lerp(Vector((.73,.91,5.13)),u)
        handle.z+=.18*sin(u*pi)
        handle=handle.lerp(hands[1],smooth(t,hit-.1,hit))
        sway=sin(5*t)*.22
        self.star.location=handle+Vector((.21+sway-.62*rise,.11,2.86+.13*sin(t*6)))
        self.star.rotation_euler=(.04*sin(t*5),.18*sin(t*6)-.2*rise,.23*cos(t*4))
        keys(f,self.star,"location","rotation_euler")
        knot=self.star.location+self.star.rotation_euler.to_matrix()@Vector((0,0,-1.26*.88))
        for i,pt in enumerate(self.string.data.splines[0].points):
            k=i/12
            co=handle.lerp(knot,k)
            co.x+=sin(k*pi)*(.16+.11*sin(t*7)-.14*rise)
            pt.co=(*co,1)
            keys(f,pt,"co")
        for bit,x,y,z in self.flecks:
            bit.location=(x+t*p["gust"]+.44*sin(3*t+y),y,(z-1.8*t)%12)
            bit.rotation_euler=(t*4+x,y+t*5,z+t*3)
            keys(f,bit,"location","rotation_euler")

    def camera(self,t,f):
        a,z=self.p["cuts"]
        orbit=self.p["orbit"]
        cam=self.sc.camera
        if t<a:
            u=t/a
            pos=(1.65-1.4*u*orbit,-9.56+1.09*u,6.52-2.27*u)
            focus=(-1.42+.86*u,-.47,4.79+.41*u)
            lens=29+u*1.5
            roll=-.075+.08*u
            shot="Flykt"
        elif t<z:
            u=(t-a)/(z-a)
            pos=(-2.96+2.82*u*orbit,-9.03+1.22*u,.81+1.58*u)
            focus=(1.65,-.28,5.16+.63*bump(t,self.p["catch"]+.12,.37))
            lens=27.8+2.6*u
            roll=.085-.14*u
            shot="Fångst"
        else:
            u=(t-z)/(self.duration-z)
            pos=(1.6-4.45*u*orbit,-16.8-3.1*u,6.52+4.67*u)
            focus=(.15,.12,4.12+1.74*smooth(u,0,1.04))
            lens=32.9-.83*u
            roll=self.p["sky_roll"]*(1-2*u)
            shot="Lyft"
        cam.location=pos
        axis=Vector(focus)-cam.location
        cam.rotation_euler=axis.to_track_quat("-Z","Y").to_euler()
        cam.rotation_euler.rotate_axis("Z",roll)
        cam.data.dof.focus_distance=axis.length-.36
        cam.data.lens=lens
        keys(f,cam,"location","rotation_euler")
        keys(f,cam.data,"lens","dof.focus_distance")
        return (shot,False)
