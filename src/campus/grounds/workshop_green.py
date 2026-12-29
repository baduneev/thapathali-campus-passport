"""Workshop end by the emblem: trees, seats and planters.

u runs along the end wall toward Robotics, d runs out toward the lane.
Distances, plant forms and bench spacing are approximate.
"""
import math
import numpy as np
from campus.core import primitives as P
from campus.core import nature
from campus.grounds import campus_walk
from campus.art import relief
from campus.grounds.verge import LAWN


def bench(slab,detail,u,d,pale=False):
    """Slatted campus bench. slab parts are solid to the walk, detail parts are not."""
    width = 10.8 if pale else 13.5
    frame,rail = ('847868','e1d6bd') if pale else ('1b4739','337356')
    slab(u,d,width,3.23,3.24,.32,frame)
    for j in range(5):
        detail(u,d-1.35+j*.67,width,.54,3.56,.19,rail)
    for side in (-1,1):
        a = u+side*(width/2-.4)
        for k in (-1,1):
            detail(a,d+k*1.4,.34,.34,.88,4.18,frame)
        detail(a,d,.4,3.3,5,.28,rail)
    for j in range(4):
        detail(u,d-1.51-j*.1,width,.28,4.23+j*.85,.53,rail)
    for k in (-1,0,1):
        detail(u+k*(width/2-.4),d-1.8,.29,.54,3.57,3.77,frame)
    detail(u,d,width+.6,3.9,1,.02,'888573')


def draw(site):
    P.group('Workshop · shaded seating')
    angle = site[4]+90
    rng = np.random.default_rng(105229)

    def point(u,d):
        return P.local(site,-site[2]/2-d,u)

    def slab(u,d,w,depth,y,h,tint):
        P.box(*point(u,d),w,depth,y+LAWN,h,tint,angle)

    def detail(u,d,w,depth,y,h,tint):
        # Subparts within a seat or below foot level need no separate collider.
        x,z = point(u,d)
        P.push((P.cube*[w,h,depth])@P.axis(angle)+[x,y+LAWN+h/2,z],P.ct,tint,3)

    def disk(x,z,r,y,*a):
        P.disk(x,z,r,y+LAWN,*a)

    def tree(u,d,i):
        x,z = point(u,d);shape = nature.seeded(x,z)
        # Cylindrical green masonry with a light coping and exposed soil.
        disk(x,z,7.1,.18,3.78,'207352',24)
        disk(x,z,7.18,3.96,.36,'d8d6bc',24)
        disk(x,z,6.04,4.32,.12,'93805c',24)
        disk(x,z,5.55,4.44,.07,'919053',18)
        disk(x-1,z+1,8.2,.51,.06,'84925d',16)
        base = np.array([x,4.5+LAWN,z])
        count = (3,1,2,1)[i]
        for k in range(count):
            lean = (k-(count-1)/2)*2.8
            foot = base + [lean*.33,0,.13*k]
            joint = base + [lean,10.,rng.uniform(-1.4,1.4)]
            size = 1.25 if count==1 else .81
            tall = joint[1]-foot[1]
            at = nature.trunk(foot[0],foot[2],foot[1],tall,size*.95,'604532',(joint[0]-foot[0],joint[2]-foot[2]),
                              ((0,tall*.3,'862e31'),(tall*.3,tall*.6,'efe9d6')),top=.7)
            for s in (-1,1):
                end = joint + [s*4+lean,8.,rng.uniform(-3,4)]
                nature.tube([joint,(joint+end)/2+[0,.7,0],end,end+[2*s,5.,2]],[size*.7,size*.5,.35,.15],'5a422d',nature.BARK)
        # Overlapping lobes keep the irregular silhouette visible from the gate.
        for j in range(9):
            a = j*math.pi/4+i
            r = rng.uniform(6.8,9.3)
            h = rng.uniform(19,23) if j<8 else 26
            cx,cz = point(u+9*math.cos(a),d+7*math.sin(a)) if j<8 else (x,z)
            tone = rng.choice(['48693a','597442','627c3e','557239','637d47'])
            for q,y0,y1 in ((.45,h-3,4),(.99,h+1,5),(.8316,h+6,r*.63)):P.core(cx,cz,r*q,y0+LAWN,y1)
            nature.blob([cx,h+3.4+LAWN,cz],[r*.98,r*.72,r*.98],str(tone),nature.LEAVES,shape,4,9,.17)

    # Keep the tiled podium clear. Shallow paving pads sit behind the planters.
    for u in (-7,29,62):
        slab(u,10,20,14,.21,.64,'918c7d')
        for j in range(5):
            for k in range(4):
                detail(u+(j-2)*4,10+(k-1.5)*3.5,3.94,3.44,.85,.08,
                       str(rng.choice(['bab6a4','c5bda8','b0ad9c','bdbba9'])))
        for j in range(4):
            detail(u,18.8+3.9*j,6.3,3.68,.38,.19,'b8b6a4')
        bench(slab,detail,u,8)
    relief.draw(slab,detail,point,72.8,18.5,LAWN)
    for i,u in enumerate((-25,11,47,87)):
        tree(u,17.8,i)
    # Red piers between the workshop windows.
    for j in range(8):
        slab(-38.55+j*19.27,.94,2.05,1.8,2.8,24.9-LAWN,'9d4137')
