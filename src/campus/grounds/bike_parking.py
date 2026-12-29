"""Two-wheeler parking under the long canopy beside B Block.

Positions are estimates in plan units. The vehicles are generic, with no identifying text.
"""
from math import cos, sin, pi
import numpy as np
from campus.core import primitives as P
from campus.core import nature

STEEL = '873f37'
BLACK = '24272e'
ALLOY = 'aab3b4'
PAINT = ['ac3130','304b79','26313d','3b424b','98252d','18748a','e4dfcf',
         '282b33','454955','264a85','3c4149','7c9536']


def bar(a,b,w,tint):
    v = np.subtract(b,a)
    axis = [0.,1.,0.] if v[0] or v[2] else [1.,0.,0.]
    side = np.cross(v,axis)
    side *= w/np.linalg.norm(side)
    up = np.cross(side,v)/np.linalg.norm(v)
    P.push(P.cube@np.array([v,up,side])+np.add(a,b)*.5,P.ct,tint,3)


# Trunks that grow up through the roof: x, z, radius
TREES=[(505,836,1.5),(541,838,2.3),(614,821.5,1.15)]
CLEARED={(640,823),(431,758)}         # generic trees replaced below, or not there in the clip
RAMP=(414.4,433.6,774,848,6.2)        # x0, x1, foot, top and height of the ramp to the green gate


def shelter():
    P.group('Bike parking · steel canopy')
    P.label('Bike parking',536,827,29)
    # Concrete reaches B Block's walls. The first corners lie under the building.
    P.surface([(417,680),(445,680),(505,708),(530,735),(575,755),(615,738),(650,732),(674,748),(676,776),
               (670,797),(668,848),(634,848),(630,855),(413,857)],.66,'b4b2a8',3,.55)
    # Joints between the concrete bays, and the longer cracks.
    for x in range(458,628,26):
        P.line([(x,800),(x+1,853)],.16,.6,'8f8d84',.08)
    for path in ([(436,803),(628,803)],[(520,815),(548,823),(571,819),(602,829),(633,828)],
                 [(452,760),(470,781),(468,803)],[(436,828),(472,832),(500,825)]):
        P.line(path,.2,.61,'8a887f',.08)
    P.box(462,789,3.2,1.5,.6,.1,'3a3d3a')
    P.line([(532,799),(604,800.5)]+[(632+22*sin(a/8*pi/2),815-14.6*cos(a/8*pi/2)) for a in range(9)],.75,.6,'d8a93c',.1,3,True)
    for x in range(445,628,26):
        for s in (-1,1):
            z=827+19*s
            P.box(x,z,.86,.86,.6,15.6,STEEL)
            bar((x,20,827),(x,16,827+22*s),.52,STEEL)
            for j in (0,1,2):
                d=j*6
                bar((x,15,827+s*d),(x,20-(d+6)*4/22,827+s*(d+6)),.31,STEEL)
                if j or s==1:
                    bar((x,15,827+s*d),(x,20-d*4/22,827+s*d),.32,STEEL)
        P.box(x,827,.5,39,14.8,.52,STEEL)
    for z in range(807,848,5):
        P.box(536,z,191,.38,20-abs(z-827)*4/22,.38,'673b34')
    # Old and new sheets are mixed, with a few pale or translucent ones. Trunks pass through real cutouts.
    rng=np.random.default_rng(8312)
    cuts=[0,7.5,15,22]
    for s in (-1,1):
        # The slope by the wall is patched with rusty sheets toward the ramp. The rest is an even grey.
        patch=[[str(rng.choice(['93999a','868d8e','9a8a7a','8a6a58','a9ada6','d5d8c8'],p=[.36,.3,.12,.08,.1,.04])
                    if s==1 and i<17 else rng.choice(['9fa5a6','999fa0','a4a9a8','d5d8c8'],p=[.4,.32,.25,.03]))
                for _ in range(3)] for i in range(32)]
        for x in range(441,631):
            holes=[(s*(z-827)-r-.7,s*(z-827)+r+.7) for X,z,r in TREES if X-r-.7<x+1 and x<X+r+.7]
            holes=[h for h in holes if h[1]>0]
            for j in (0,1):
                a=x+.5*j
                b=a+.5
                def sheet(t,d,h):
                    return (t,20.55-4*d/22+h,827+s*d)
                for k,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
                    spans=[(lo,hi)]
                    for p,q in holes:
                        spans=[(u,v) for l,h in spans for u,v in ((l,min(h,p)),(max(l,q),h)) if v>u]
                    tint=patch[(x-441)//6][k]
                    if j:tint='%02x%02x%02x'%tuple(int(int(tint[i:i+2],16)*.86) for i in (0,2,4))
                    for l,h in spans:
                        q=[sheet(a,l,j*.15),sheet(a,h,j*.15),sheet(b,h,(1-j)*.15),sheet(b,l,(1-j)*.15)]
                        P.quad(q if s==1 else q[::-1],tint,3)
        P.box(536,827+22*s,190,.44,15.75,1,'75453b')
        for x in (441,631):
            bar((x,20.52,827),(x,16.52,827+22*s),.65,STEEL)
    P.box(536,827,191,.94,20.51,.42,'c0c2bd')
    trees()
    bins()
    ramp()
    back_wall()
    for x,z,tint in ((648,786,'de6228'),(653,786,'c9a79b')):      # one bright cone, one faded
        P.box(x,z,2.9,2.9,.67,.38,tint)
        P.disk(x,z,1.34,1.05,3.9,tint,9,3,.17)
        P.disk(x,z,.83,2.98,.66,'eee2c9',9,3,.77)


def trees():
    def crown(x,z,y,r,n,tints,step=2.4):
        rng=nature.seeded(x,z)
        for j in range(n):
            a=j*step;q=r*(.35+.65*(j%3)/2)
            X,Z,Y=x+q*cos(a),z+q*sin(a),y+(j*5%7)-2
            nature.tube([(x,y-9,z),((x+X)/2,(y-9+Y)/2+1.4,(z+Z)/2),(X,Y+2,Z)],[.5,.36,.16],'54483a',nature.BARK,5)
            nature.blob([X,Y+3.4,Z],[r*.62,r*.34+1.2,r*.62],tints[j%len(tints)],nature.LEAVES,rng,4,8,.17)
    green=['41633b','55763f','4b6c3d']
    # Nearly bare tree with lopped branches at the ramp end.
    x,z,r=TREES[0]
    P.core(x,z,r,.6,38);nature.trunk(x,z,.6,38,r*.95,'4d443a',top=.4)
    for y,a,l in ((8,.4,2.6),(10,3.4,3),(12.5,1.6,2.2),(27,.9,6),(30,3.9,7),(33,5.3,5),(36,2.2,5)):
        nature.tube([(x,y,z),(x+l*.5*cos(a),y+l*.28,z+l*.5*sin(a)),(x+l*cos(a),y+l*.7,z+l*sin(a))],[.45,.32,.13],'4d443a',nature.BARK,5)
        if y>20:
            for k in range(6):          # a few dry brown leaves hanging from each branch
                q=l*(.5+.12*k);X,Z=x+q*cos(a+(k%3-1)*.2),z+q*sin(a+(k%3-1)*.2)
                bar((X,y+q*.7,Z),(X+.5,y+q*.7-1.3-k%2,Z+.4),.55,('76553d','8a6545')[k%2])
    # Thick trunk with a wide, light crown
    x,z,r=TREES[1]
    P.core(x,z,r,.6,27);nature.trunk(x,z,.6,31,r*.95,'665a49',top=.6)
    crown(x,z,37,13,11,['5d7f45','6d8c4e','537440'])
    nature.blob([x+1.6,11.7,z+2],[1.1,.8,1.1],'55803f',nature.LEAVES,None,3,7)
    # Slim pair near the gate end
    x,z,r=TREES[2]
    P.core(x,z,r,.6,30);nature.trunk(x,z,.6,30,r*.95,'50463a',top=.6)
    nature.tube([(x,9,z),(x+1.2,17,z-.6),(x+2,27,z-1.4)],[.6,.5,.4],'50463a',nature.BARK)
    crown(x,z,34,8.5,8,green)
    # Tall tree leaning over the gate end
    P.core(640,821,1.6,.6,4);nature.trunk(640,821,.6,33,1.4,'4f4539',(5,3),top=.7)
    crown(645,824,40,9,7,green)
    # The double tree by B Block
    P.core(622,774,2.2,.6,3)
    for s,(X,Z) in zip((-.7,.7),((619.5,772),(625,775.5))):nature.trunk(622+s,774+s*.4,.6,29,1.25,'5a4d3e',(X-622-s,Z-774-s*.4),top=.75)
    crown(622,774,36,11,10,green)


def bins():
    # Red and green bins on one stand, near the double tree
    for x,tint in ((638.4,'b8272f'),(642.2,'1f8a4c')):
        P.box(x,773.6,2.9,2.6,1.6,4.6,tint);P.box(x,773.6,3.1,2.8,6.2,1,tint);P.box(x,774.95,1.7,.1,5,.9,'22302a')
        P.box(x,772.3,3.4,.25,8,1.5,tint)
    for x in (636.4,644.2):
        P.box(x,772.6,.3,.3,.6,8.9,'3b4042');P.box(x,773.6,.3,3.2,.6,.3,'3b4042')
    P.box(640.3,773.6,7.8,.3,1.3,.3,'3b4042')


def ramp():
    """Concrete ramp up to the closed green gate in the street wall"""
    x0,x1,foot,top,rise=RAMP
    def wedge(a,b,extra,z1,tint):
        pts=[(x,y,z) for x in (a,b) for y,z in ((.6,foot),(.7+extra,foot),(rise+extra,top),(rise+extra,z1),(.6,z1))]
        P.push(pts,P.tris([[0,1,2,3,4],[9,8,7,6,5]]+[[i,i+5,(i+1)%5+5,(i+1)%5] for i in range(5)]),tint,3)
    wedge(x0-2,x1,0,858,'a5a195')
    wedge(x1,x1+1.3,.55,857,'77766a')
    height=lambda z:.7+(rise-.7)*min(1,(z-foot)/(top-foot))+.5
    stops=[800,812,824,836,848,855]
    for z in stops:P.box(x1+.6,z,.5,.5,height(z),5.2,STEEL)
    for a,b in zip(stops,stops[1:]):
        for y in (1.7,3.4,5.1):bar((x1+.6,height(a)+y,a),(x1+.6,height(b)+y,b),.34,STEEL)
    # Closed gate at the top, and the rails on the side wall.
    P.box(424,857.6,15.5,.5,rise+.2,8.4,'1f8f66')
    for i in range(12):P.box(416.9+i*1.29,857.2,.3,.3,rise+.2,9.4,'187a56')
    for y in (rise+.5,rise+7.8,rise+9.3):P.box(424,857.1,15.5,.4,y,.4,'187a56')
    for x in (415.4,432.6):P.box(x,857.4,1.5,1.6,.6,16.3,'eee6d4')
    for y in (14.4,15.8,17.2):bar((413.2,y,772),(410.4,y,852),.3,'a98a83')
    for z in range(772,853,10):P.box(413.2-2.8*(z-772)/80,z,.35,.35,13.2,4.4,'a98a83')
    # Broken concrete at the corner post, bricks and dry leaves.
    rng=np.random.default_rng(29)
    for _ in range(9):P.box(438.6+rng.uniform(-2,2),800+rng.uniform(-3,3),rng.uniform(.8,2),rng.uniform(.6,1.5),.62,rng.uniform(.3,.75),'98958a',rng.uniform(0,90))
    for i in range(5):P.box(429+i%2*1.7,792+i*.75,1.5,.7,2.05,.45,'a5705a',8)
    for _ in range(60):P.box(436.3+abs(rng.normal(0,1.6)),rng.uniform(766,803),.45,.28,.64,.07,str(rng.choice(['8a6a3f','6f5535','a07c45'])),rng.uniform(0,180))


def back_wall():
    """Stained lower half of the cream street wall behind the bikes."""
    rng=np.random.default_rng(64)
    z=lambda x:852.5+(633-x)*7.5/223-1.2
    for i in range(8):
        a=436+i*24.3;b=min(a+24.3,631)
        P.line([(a+.9,z(a+.9)),(b-.9,z(b-.9))],.2,1.2,'d9d1be',5)
        for _ in range(5):
            w=rng.uniform(1.5,5);x=rng.uniform(a+w,b-w)
            P.box(x,z(x)-.12,w,.05,1.4,rng.uniform(.8,3.2),str(rng.choice(['cbc4b0','c4bfa8','d0c9b6'])),-1.93)


from campus.grounds.vehicles import two_wheeler as bike


def draw():
    shelter()
    P.group('Bike parking · parked two-wheelers')
    # Nine machines, as in the clip. It is a normal day's count for one visit, not a capacity.
    parked=[(561,813,-82,'26313d',BLACK),(567,812.5,-86,'ac3130',BLACK),(573,813,-80,'98252d',None),
            (579.5,813,-88,'282b33',BLACK),(600,813,-97,'24272e',None),(578,841.5,52,'454955','dfdfd4'),
            (440,839,84,'264a85',None),(630.5,782,-104,'b9bcbd',BLACK),(585.5,813.5,-84,'3b424b',BLACK)]
    for x,z,angle,paint,helmet in parked:bike(x,z,angle,paint,False,helmet)
    return [(x,z,11.9,3.65,angle) for x,z,angle,_,_ in parked]
