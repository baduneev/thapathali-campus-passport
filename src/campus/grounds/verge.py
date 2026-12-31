"""Sunken lawn between the workshop end wall and the main road.

From the road: a worn concrete kerb, an open drain, then grass about a step lower than the road. Only
the emblem's tiled platform is level with the road. It bridges the drain. Depths are estimates.
u runs along the end wall toward Robotics, d runs out toward the road, as in workshop_green.
"""
import numpy as np
from campus.core import primitives as P
from campus.grounds import roads as R

SITE=(967,539,355,218,-63.7,34)       # the workshop, as added in build.py
LAWN=-1.45                            # about 0.35 m below the road at the model's unverified scale
DRAIN=-3.2                            # water level, just above the distant ground sheet at -3.5
KERB,BANK=19,22.9                     # drain edges, measured from the road's centre line
START,END=-96,128                     # past the workshop corner and the bush planter
CORNER=SITE[3]/2
PLATFORM=(-58,20.4,36,40.8,1.05)      # u, d, width, depth, top


def point(u,d):
    return P.local(SITE,-SITE[2]/2-d,u)


def along(p):
    X,Z,_,_,a,_=SITE;c,s=np.cos(np.radians(a)),np.sin(np.radians(a));p=np.asarray(p,float)
    return -(p[...,0]-X)*s+(p[...,1]-Z)*c


def road():
    q=R.smooth(R.AVENUE);u=along(R.shift(q,KERB));k=np.arange(len(q))
    keep=k[(u>START)&(u<END)&(k>500)]
    return q[keep[0]:keep[-1]+1],keep


def outline(off):
    """The kerb or bank line, closed along the wall."""
    q,_=road();edge=R.shift(q,off);u=along(edge)
    return [tuple(map(float,p)) for p in (point(u[0],.3),*edge[::3],edge[-1],point(u[-1],.3))]


HOLE=outline(KERB)
GRASS=outline(BANK)


def base(x,z):
    """Ground level at a point: the sunken lawn or the campus ground."""
    return LAWN if R.inside(np.array([[x,z]],float),HOLE)[0] else 0


def cut(plan):
    """Campus outline with the lawn taken out, joined by a hairline slit so it stays one simple outline."""
    def area(p):return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))
    hole=HOLE if area(HOLE)*area(plan)<0 else HOLE[::-1]
    def side(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    rings=[(r[i-1],r[i]) for r in (plan,hole) for i in range(len(r))]
    def clear(a,b):
        return not any(a not in (p,q) and b not in (p,q) and side(a,b,p)*side(a,b,q)<=0 and side(p,q,a)*side(p,q,b)<=0 for p,q in rings)
    _,i,j=min((np.hypot(a[0]-b[0],a[1]-b[1]),i,j) for i,a in enumerate(plan) for j,b in enumerate(hole) if clear(a,b))
    a,b=np.array(plan[i],float),np.array(hole[j],float);n=np.array([-(b-a)[1],(b-a)[0]])/np.linalg.norm(b-a)*.01
    tidy=lambda p:tuple(map(float,p))
    for s in (1,-1):       # the slit must open the right way round
        ring=[*plan[:i],tidy(a-n*s),tidy(b-n*s),*hole[j+1:],*hole[:j],tidy(b+n*s),tidy(a+n*s),*plan[i+1:]]
        try:
            P.surface(ring,0,'a4b982',0,14);return
        except ValueError:pass
    raise ValueError('sunken lawn does not cut cleanly')


def draw():
    P.group('Workshop lawn and roadside drain')
    q,_=road()
    P.surface(GRASS,LAWN,'9fb573',3,5)
    R.strip(q,KERB-.05,BANK+.05,DRAIN,R.WATER)
    R.strip(q,16,KERB,-.4,'b9b5a8',1.15)                       # worn kerb, just above the asphalt
    step=np.linalg.norm(q[1]-q[0])
    for i in range(6,len(q)-2,max(1,round(16/step))):
        a,b=(R.shift(q,o)[i] for o in (16.1,KERB-.1));t=q[i+1]-q[i];t=t/np.linalg.norm(t)*.09
        P.push([(p[0]+s*t[0],.78,p[1]+s*t[1]) for p,s in ((a,-1),(b,-1),(b,1),(a,1))],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],'918d82',3)
    def flat(u0,u1,d0,d1,y,tint):
        (ax,az),(bx,bz),(cx,cz),(ex,ez)=point(u0,d0),point(u1,d0),point(u1,d1),point(u0,d1)
        P.push([(ax,y,az),(bx,y,bz),(cx,y,cz),(ex,y,ez)],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],tint,3)
    def block(u,d,w,depth,y0,y1,tint):
        x,z=point(u,d);P.push((P.cube*[w,y1-y0,depth])@P.axis(SITE[4]+90)+[x,(y0+y1)/2,z],P.ct,tint,3)
    # Mossy brick strip with a concrete edge along the wall, and the wall's foot below road level.
    rng=np.random.default_rng(75)
    pu,_,pw,pd,top=PLATFORM
    for a,b in ((START+.5,pu-pw/2),(pu+pw/2,CORNER)):
        flat(a,b,.5,7,LAWN+.08,'857d6c');block((a+b)/2,7.3,b-a,.7,LAWN-.4,LAWN+.25,'a9a595')
        for u in np.arange(a+.2,b-2,2.1):
            for j in range(6):
                flat(u+(j%2)*.9,min(b,u+(j%2)*.9+1.95),.6+j*1.05,1.55+j*1.05,LAWN+.13,str(rng.choice(['9a7f6d','8f8573','a08a76','7f8468'])))
    block((START+CORNER)/2,.45,CORNER-START,.7,LAWN-.6,1.2,'80715d')
    # Concrete edge where the lawn meets the planter and the workshop side.
    block((CORNER+END)/2,.3,END-CORNER,.8,LAWN-.4,.3,'a9a595')
    out=np.hypot(*np.subtract(GRASS[-1],GRASS[-2]));block(END,out/2,.8,out,LAWN-.4,.3,'a9a595')
    # Tiled platform across the drain, its top level with the road.
    x,z=point(pu,PLATFORM[1])
    block(pu,16.5,pw-.5,33,LAWN-.5,top-.9,'8d8b86')
    block(pu,PLATFORM[1],pw+.5,pd,top-.9,top,'a5a29b')
    for i in range(1,9):flat(pu-pw/2,pu+pw/2,i*4.6-.05,i*4.6+.05,top+.02,'8b8882')
    for i in range(1,8):flat(pu-pw/2+i*4.5-.05,pu-pw/2+i*4.5+.05,8,pd-.2,top+.025,'8b8882')
