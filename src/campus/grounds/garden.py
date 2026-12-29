"""Raised garden behind the main gate: lawn, terrace, paths and flower benches.

All positions are approximate. No people or photo textures are used.
"""
from math import atan, degrees, hypot, sin, cos, pi
import numpy as np
from campus.core import primitives as P
from campus.core import nature

SLOPE = .20
ANGLE = degrees(atan(SLOPE))
LIFT = 2.4     # lawn about 0.4 m above the road at the model's unverified scale, behind the green wall
LAWN = [(735,795),(744,754),(765,733),(947,813),(950,838)]
TERRACE = [(735,795),(788,805.6),(951,838.2),(951,872.7),(788,850),(788,826.8),(735,826.8)]

class R:
    """The same drawing calls, raised with the garden."""
    def box(x,z,w,d,y,*a):P.box(x,z,w,d,y+LIFT,*a)
    def disk(x,z,r,y,*a):P.disk(x,z,r,y+LIFT,*a)
    def surface(path,y,*a):P.surface(path,y+LIFT,*a)
    def quad(pts,*a):P.quad([(x,y+LIFT,z) for x,y,z in pts],*a)

def edge(x):
    return 795+(x-735)*SLOPE

def roadside(x):
    """Lawn edge along the workshop lane."""
    return 733+(x-765)*80/182

def steps(a,b,rows):
    """Steps against the garden edge from a to b, nearest first. Each row is (depth, top, side, cap)."""
    d=np.subtract(b,a);w=hypot(*d);deg=degrees(np.arctan2(d[1],d[0]));out=np.array([d[1],-d[0]])/w;run=0
    for depth,top,side,cap in rows:
        x,z=(np.array(a)+b)/2+out*(run+depth/2);run+=depth
        P.box(x,z,w,depth,.2,top-.45,side,deg);P.box(x,z,w,depth,top-.25,.25,cap,deg)

# Straight paved path from the green steps to the terrace, level with it
PAVED = [(897,roadside(897)),(912,roadside(912)),(897.42,edge(897.42)),(883.64,edge(883.64))]

def curve(t):
    """Narrower path from the straight one to the emblem opening"""
    a,b,c,d=(891.5,812),(845,802.5),(794.4,778.7),(806.5,751.24)
    return sum(w*np.array(q) for w,q in zip(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),(a,b,c,d)))

def paths(rng):
    R.surface(PAVED,.78,'8b8980',3,.69+LIFT)
    p,q,r,s=map(np.array,PAVED)
    def at(u,v):return (p+(q-p)*u)*(1-v)+(s+(r-s)*u)*v
    for i,(l,h) in enumerate([(0,.27),(.27,.49),(.49,.76),(.76,1)]):
        v=0
        while v<1:
            n=min(1,v+rng.uniform(.09,.17))
            if n>.95:n=1
            R.quad([(x,.84,z) for x,z in (at(l+.006,v+.003),at(l+.006,n-.003),at(h-.006,n-.003),at(h-.006,v+.003))],
                   rng.choice(['bcb9ae','c1bfb8','b1b2ac','b7b6b0','a9a9a3']),3)
            v=n
    def offset(t,d):
        dx,dz=curve(min(1,t+.001))-curve(max(0,t-.001))
        return curve(t)+np.array([-dz,dx])*d/hypot(dx,dz)
    def tile(t0,t1,l,r,y,col):
        R.quad([(x,y,z) for x,z in (offset(t0,l),offset(t0,r),offset(t1,r),offset(t1,l))],col,3)
    n=34
    for i in range(n):
        t,e=i/n,.0022
        tile(t,t+1/n,-4,4,.38,'c9c1ae')       # pale joints
        for l,r in [(-3.8,-1.4),(-1.2,1.2),(1.4,3.8)]:
            tile(t+e,t+1/n-e,l,r,.44,rng.choice(['8b8781','938f88','7f7b77','929c9e','9b978e']))

def terrace(rng):
    # Clip the stone courses to the lawn, guard building and boundary.
    def end(x):
        return 826.8 if x < 788 else 850.5+(x-791)*.1387     # up to the boundary wall
    for a,b in [(735,788),(788,951)]:
        R.surface([(a,edge(a)),(b,edge(b)),(b,end(b)),(a,end(a))],.78,'8b8980',3,.69+LIFT)
        for j in range(13):
            for i in range(-1,32):
                x=a+(i+.5*(j%2))*5.2
                l,r=max(a,x)+.05,min(b,x+5.2)-.05
                if r-l < .25: continue
                def stone(t):
                    return min(end(t),edge(t)+j*3.5+.05),min(end(t),edge(t)+j*3.5+3.45)
                lo,hi=stone(l)
                low,high=stone(r)
                if min(hi-lo,high-low) < .12: continue
                R.quad([(l,.84,lo),(l,.84,hi),(r,.84,high),(r,.84,low)],
                       rng.choice(['bcb9ae','c1bfb8','b1b2ac','b7b6b0','b4b5b3']),3)

    paths(rng)
    stones(rng)
    for j in range(10):
        R.box(749+j*5.3,790-j*2.4,3.8,5,.34,.18,'aaa99b',-24)

    # Low dark framed enclosure on the far paving, function unknown.
    for x in (910,928):
        for z in (838,848):
            R.box(x,z,.35,.35,.83,7,'393e3c')
        R.box(x,843,.36,10,7.7,.36,'333c3b')
    for z in (838,848):
        R.box(919,z,18,.4,7.7,.36,'333c3b')
    R.box(919,843,18,10,.85,1.2,'676b66')

def stones(rng):
    """Rows of stepping stones beside the benches and on toward Robotics"""
    path=np.array([curve(t) for t in np.linspace(0,1,60)])
    def lay(x,z,deg,box):
        box(x,z,2.7,5.4*rng.uniform(.85,1.1),.34,.18,rng.choice(['a4a69f','b0b0a8','98a0a0']),deg+rng.uniform(-7,7))
    for x in (*np.arange(771,872,4.7),*np.arange(914.5,949,4.7)):
        z=edge(x)-11+rng.uniform(-.7,.7)
        if np.hypot(*(path-[x,z]).T).min()>7.5:lay(x,z,ANGLE,R.box)     # not on the curved path
    for x,z in ((954.5,828.5),(958.5,832.5),(961.8,837),(964.4,842),(966.3,847.3),(967.6,852.6),(968.4,858)):
        lay(x,z,ANGLE if x<956 else 62,P.box)                              # past the lawn's end, at ground level

def bed(x,z,w,deg,rng,box=R.box,lift=LIFT):
    """Brick bench: grey seat on local -z, cream back and ends, marigold trough behind"""
    def part(u,v,l,d,y,h,col):
        box(*P.local((x,z,0,0,deg,0),u,v),l,d,y,h,col,deg)
    from campus.grounds.campus_walk import trim     # drawn only, so single bricks are not obstacles in the walk
    brick=trim((x,z,0,0,deg,0));red,cream='a3352c','f1e8cf'
    part(0,-1.5,w,3,.35,2.6,red);part(0,-1.5,w-2.4,2.9,2.95,.25,'aeaba2')     # seat
    part(0,1.5,w,3,.35,4.55,red);part(0,1.5,w+.1,3.1,4.9,.2,cream)            # flower trough
    part(0,1.6,w-1,2.2,5.1,.06,'654132')
    part(.6-w/4,-.1,w/2-1.2,.3,3.2,1.9,cream);part(w/4-.6,-.25,w/2-1.2,.6,3.2,1.9,cream)   # the back steps forward at the middle
    for e in (-1,1):
        part(e*(w/2-.6),-1.5,1.2,3,2.95,1.95,red);part(e*(w/2-.6),-1.5,1.25,3.05,4.9,.2,cream)
        part(e*(w/2-1.25),-1.5,.1,2.9,3.2,1.7,cream)
    for v,rows in ((-3.03,3),(3.03,5)):
        for k in range(rows):
            for q in range(-1,int(w/3)+1):
                l,r=max(0,3*q+1.5*(k%2)),min(w,3*q+1.5*(k%2)+3)
                if r-l>.2:brick((l+r-w)/2,v,r-l-.09,.13,.45+k*.86+lift,.77,rng.choice(['ba5140','b34a3e','c4513f']))
    n=round(w/3.2)
    for k in range(n):part((k+.5)*w/n-w/2,-4.3,w/n-.12,2.4,.3,.16,rng.choice(['a9a79f','b5b2a8','9f9e98']))
    for k,u in enumerate(np.arange(-w/2+1.5,w/2-1.2,1.75)):
        nature.marigolds(*P.local((x,z,0,0,deg,0),u,1.6+.5*(-1)**k),5.15+lift,rng)

def kerb(a,b,rng):
    dx,dz=np.subtract(b,a)
    n=round(hypot(dx,dz)/4.1)
    deg=degrees(np.arctan2(dz,dx))
    P.line([a,b],3,.15,'24684c',2.89,3)
    for j in range(n):
        x,z=np.array(a)+np.array([dx,dz])*(j+.5)/n
        P.box(x,z,hypot(dx,dz)/n,3.06,3.04,.26,('efe9d8','80b8a2')[j%2],deg)
        if j%2==0:
            P.core(x,z,1,3.3,2.1);P.core(x,z,1.49,5.24,.33)
            nature.pot_plant(x,z,3.3,rng)

def draw():
    rng=np.random.default_rng(105229)
    P.group('Gate garden')
    R.surface(LAWN,.32,'acb273',3,.31+LIFT)
    terrace(rng)
    for a,b in [((735,795),(744,754)),((744,754),(765,733)),((765,733),(799,748)),
                ((814,754),(897,791)),((912,798),(947,813)),((735,813),(735,826))]:
        kerb(a,b,rng)
    # Two green steps with grey tops on the workshop side. One slab at the gate end
    for l,r in ((799,814),(897,912)):
        steps((l,roadside(l)),(r,roadside(r)),[(2.5,2.2,'24684c','b9b6ab'),(2.5,1.6,'24684c','b9b6ab')])
    steps((735,811.5),(735,796.5),[(3.6,1.65,'b5b2a6','b5b2a6')])
    steps((951,839),(951,871),[(3.6,1.65,'b5b2a6','b5b2a6')])
    for x,w in [(769,26),(819,28),(866,27)]:
        bed(x,edge(x)-2.95,w,ANGLE,rng)
    bed(782,751.5,13,203.7,rng)     # faces the lawn, back to the road
    for x,z in [(746,780),(751,765),(759,751),(771,744),(826,766),
                (842,774),(864,783),(916,807),(932,814)]:
        R.disk(x,z,4.9,.34,.09,'818951',9)
        for r,y,h in ((1,.4,3.4),(3.3,2,4),(4.56,6,5)):P.core(x,z,r,y+LIFT,h)
        nature.trunk(x,z,.4+LIFT,2.4,.6)
        nature.conifer(x,z,1.5+LIFT,4.4,12.6)
    for x,z,r in [(791,755,13),(879,791,10),(940,821,9)]:
        R.disk(x,z,{13:7.8,10:5.6,9:6.4}[r],.36,.06,'939756',11)     # inside the wall
        P.core(x,z,1.52,.36+LIFT,19)
        nature.tree(x,z,.36+LIFT,21,1.4,r*1.15,r*1.25,('557641','648843','4b6c39','72914d'),lobes=7)
    R.disk(742,788,2,.34,4.6,'1c945f',10,3,1.14)
    R.disk(742,788,2.4,4.94,.3,'4db579',10)
    R.disk(742,788,2.1,5.24,.03,'254c36',10)
