"""Campus roads and footpaths.

Centre lines follow the campus plan. Curves, widths, dash lengths, drains and paving sizes are estimates.
Everything here is flat or ankle-high and drawn with push, so it never blocks the walk.
"""
import numpy as np
from campus.core import primitives as P
from campus.core import nature
from campus.core.primitives import push, tris, box, disk, group, color

AVENUE=[(712,893),(708,817),(720,742),(764,649),(798,570),(970,215),(1196,337),(1221,370),(1190,463),
        (1034,777),(1004,795),(965,795),(774,711),(730,730)]
# Between B Block and D Block: straight, midway between D Block's wall and the B Block steps
LANE=[(553.7,536.9),(769.3,644.4)]
LANE_HALF=16.5
PARKING=[(709,786),(627,800),(432,791)]
YARD=[(1199,324),(1204,321.5),(1277,364),(1275,390),(1266,412),(1221,412)]      # open garage front
CARS=[(488,359),(672,329),(568,552),(482,535)]
ASPHALT,YELLOW,WHITE,CONCRETE,DARK,GREEN='777f7c','efc777','f4f1e6','c1beb2','3f4644','2a7d57'
WATER='4b5a55'                        # shallow water in the roadside drains. materials.py knows it by this colour.


def smooth(path,step=2.5,most=45):
    """Round each corner with a curve, then space points evenly."""
    p=np.array(path,float);out=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u,v=a-b,c-b;m,n=np.linalg.norm(u),np.linalg.norm(v);cut=min(most,.48*m,.48*n)
        s,e=b+u/m*cut,b+v/n*cut
        out+=[(1-t)**2*s+2*t*(1-t)*b+t*t*e for t in np.linspace(0,1,14)]
    q=np.array(out+[p[-1]]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    s=np.linspace(0,d[-1],int(d[-1]/step)+2)
    return np.column_stack([np.interp(s,d,q[:,i]) for i in (0,1)])


def shift(q,off):
    """Parallel line. Negative offsets are the outer side of the loop."""
    t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
    return q+np.column_stack([-t[:,1],t[:,0]])*off


def strip(q,a,b,y,tint,h=0):
    """Flat band between two offsets, with side faces when it is raised."""
    if len(q)<2:return
    l,r=shift(q,a),shift(q,b);n=len(q);up=lambda p,y:np.column_stack([p[:,0],np.full(n,y),p[:,1]])
    push(np.vstack([up(l,y+h),up(r,y+h)]),tris([[i,n+i,n+i+1,i+1] for i in range(n-1)]),tint,3)
    if h:
        for p,s in ((l,1),(r,-1)):
            push(np.vstack([up(p,y),up(p,y+h)]),tris([[i,n+i,n+i+1,i+1][::s] for i in range(n-1)]),tint,3)


def near(p,q):
    """Distance from each point to a sampled line."""
    return np.min(np.linalg.norm(p[:,None]-q[None],axis=2),axis=1)


def inside(p,poly):
    hit=np.zeros(len(p),bool)
    for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
        if b!=d:hit^=((b>p[:,1])!=(d>p[:,1]))&(p[:,0]<(c-a)*(p[:,1]-b)/(d-b)+a)
    return hit


def runs(keep):
    k=np.flatnonzero(np.diff(np.r_[0,keep.astype(int),0]));return list(zip(k[::2],k[1::2]))


def between(q,a,b):
    """The part of a line between the points nearest to a and b."""
    i,j=sorted(int(np.argmin(np.linalg.norm(q-np.array(p),axis=1))) for p in (a,b));return q[i:j+1]


def edges(q,half,others,holes):
    """Yellow edge lines. They stop at junctions and yards, and return their loose ends.
    others holds (line, gap, side joined). Side 0 opens both edges."""
    ends=[]
    for s in (-1,1):
        line=shift(q,s*(half-1.5));keep=np.ones(len(q),bool)
        for o,h,side in others:
            if side in (0,s):keep&=near(line,o)>h
        for poly in holes:keep&=~inside(line,poly)
        for i,j in runs(keep):
            if j-i<4:continue
            strip(q[i:j],s*(half-1.95),s*(half-1.05),.57,YELLOW)
            ends+=[(line[i],line[i]-line[i+1]),(line[j-1],line[j-1]-line[j-2])]
    return ends


def corner(a,b):
    """Round a junction corner: asphalt fill and a yellow curve joining two edge lines."""
    (p,u),(q,v)=a,b;t=np.linalg.solve(np.column_stack([u,-v]),q-p)[0];c=p+u*t
    s=np.linspace(0,1,12)[:,None];arc=(1-s)**2*p+2*s*(1-s)*c+s*s*q
    fan=np.vstack([c,arc]);area=np.cross(p-c,q-c)
    push(np.column_stack([fan[:,0],np.full(13,.535),fan[:,1]]),[[0,i,i+1][::-1 if area>0 else 1] for i in range(1,12)],ASPHALT,3)
    strip(arc,-.45,.45,.575,YELLOW)


def dashes(q,skip=None):
    n=4;gap=5                                    # samples: about 10 units painted, 12.5 clear
    for i in range(3,len(q)-n-2,n+gap):
        if skip is None or not skip[i:i+n+1].any():strip(q[i:i+n+1],-.48,.48,.59,WHITE)


def slabs(q,a,b,y,tint=CONCRETE,every=9,h=.12):
    strip(q,a,b,y,tint,h)
    step=np.linalg.norm(q[1]-q[0]);k=max(1,round(every/step))
    l,r=shift(q,a+.15),shift(q,b-.15)
    for i in range(k,len(q)-1,k):
        strip(np.array([l[i],r[i]]),-.09,.09,y+h+.03,'918f86')


def pavers(q,half,y):
    """Interlocking grey blocks with a yellow and a red course"""
    strip(q,-half,half,y,'a9a598',.05)
    rng=np.random.default_rng(103355);rows=int(2*half/1.3);n=len(q);v=[];c=[];f=[]
    for r in range(rows):
        tint={2:'dcb878',3:'bd7566'}.get(r,'d0cdc2');a=-half+r*1.3
        l,m=shift(q,a+.05),shift(q,a+1.22)
        for i in range(r%2,n-1,2):
            j=min(i+2,n-1);d=.02
            k=len(v);v+=[(*(l[i]*(1-d)+l[j]*d),),(*(m[i]*(1-d)+m[j]*d),),(*(m[j]*(1-d)+m[i]*d),),(*(l[j]*(1-d)+l[i]*d),)]
            c+=[np.clip(color(tint).astype(int)+rng.integers(-7,8),0,255)]*4;f+=[(k,k+1,k+2),(k,k+2,k+3)]
    v=np.array(v);push(np.column_stack([v[:,0],np.full(len(v),y+.09),v[:,1]]),f,np.array(c),3)


def draw():
    global MAP
    road,lane,park=smooth(AVENUE),smooth(LANE),smooth(PARKING)
    MAP=[(43,road),(32,road),(2*LANE_HALF,lane),(23,park)]
    group('Main circulation')
    from campus.grounds import verge
    k=verge.road()[1]                      # the workshop lawn has its own kerb and drain
    strip(road,-21.5,16,.22,CONCRETE);strip(park,-11.5,11.5,.22,CONCRETE)
    for q in (road[:k[0]+1],road[k[-1]:]):strip(q,16,21.5,.22,CONCRETE)
    # Asphalt runs from D Block's wall to B Block, with no verge or kerb. Past the buildings it narrows to the lane.
    along=(lane-lane[0])@(lane[-1]-lane[0])/np.linalg.norm(lane[-1]-lane[0])
    strip(lane[along<178],-19.5,26.5,.46,ASPHALT)
    for q,w,y in ((park,11.5,.44),(lane,LANE_HALF+1.5,.48),(road,16,.52)):strip(q,-w,w,y,ASPHALT)
    # The loop closes on itself where its last stretch meets the road from the gate.
    tail=len(road)-26;last=road[tail:];first=road[:len(road)//4]
    a=edges(road[:tail],16,[(lane,25,-1),(last,24,1),(park,11.5,-1)],[YARD])
    b=edges(last,16,[(first,24,0)],[]);c=edges(lane,LANE_HALF,[(first,24,0)],[CARS])
    for p in b+c:
        if near(p[0][None],first)[0]<40:
            corner(p,min(a,key=lambda e:np.linalg.norm(e[0]-p[0])))
    dashes(road[:tail]);dashes(last,near(last,first)<18)
    dashes(lane,(near(lane,first)<18)|inside(lane,CARS))
    # Tarmac up to B Block's wall by the end of the block paving
    push([(533,.42,545),(533,.42,561),(556,.42,561),(549,.42,545)],[[0,1,2],[0,2,3]],ASPHALT,3)
    group('Road edges and drains')
    # F Block side: open drain, worn concrete kerb
    q=between(road,(1183,478),(1012,792))
    strip(q,-18.4,-16.7,.53,WATER);strip(q,-21.6,-18.4,.22,'b3b0a4',1.0)
    # C Block gutter, and E Block's slabs and gutter
    strip(between(road,(1022,243),(1186,331)),-17.8,-16.7,.53,WATER)
    q=between(road,(842,480),(935,287));strip(q,-18,-16.7,.53,WATER);slabs(q,-24.5,-18,.5)
    # Green kerb, grass and small shrubs along the workshop
    q=between(road,(810,545),(921,316));strip(q,21.3,22.3,.2,GREEN,1.5);strip(q,22.3,27,.2,'8fac63',.35)
    for i,(x,z) in enumerate(shift(q,24.6)[6::11]):
        r=1.25+.3*(i%3);P.core(x,z,.3,.5,1.4);P.core(x,z,r,1.7,1.5);P.core(x,z,r*1.15,3.2,1);nature.shrub(x,z,1.2,r*1.1,3.2,('55803f','6b9a48') if i%3<2 else ('8a5a45','a06a50'),4,.9)
    group('Campus paths')
    # Between D and E Block: concrete slabs on both sides of a drain
    q=smooth([(664,325),(826,404.6)]);slabs(q,-5,5,.8,'aaa89e',10);strip(q,-.8,.8,.945,DARK)
    # Along F Block, with two links to the road
    d=np.array([-156,314])/np.hypot(156,314);n=np.array([-d[1],d[0]])
    at=lambda t,o:np.array([1190,463])+d*t+n*o
    slabs(smooth([at(163,-38.8),at(270,-38.8)]),-3.7,3.7,.5)  # clear of the shelter trees and round planter
    for t in (190,266):slabs(smooth([at(t,-35.1),at(t,-21.6)]),-4,4,.5)
    for t0,t1 in ((4,185),(195,258)):
        x,z=at((t0+t1)/2,-29);box(x,z,t1-t0,10,.8,1.8,'447b62',-63.6);box(x,z,t1-t0-2,8,2.6,.65,'8ba359',-63.6)
    # Court end: block paving. Beside the Library: worn concrete.
    slabs(smooth([(422,519),(421,375),(437,351)],most=14),-6,6,.55,'c6c3b8',12)
    pavers(smooth([(541,552),(444,531),(418,523)],1.6),6.5,.74)
