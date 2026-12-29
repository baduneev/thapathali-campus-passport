"""Red brick sitting pavilion between E Block and the lawn sign. A quiet place to sit, not a temple.

Seen: brick plinth, four carved posts along the front, one open end bay, brick rear part,
stepped timber cornice, angled eave struts, and a tiled hip roof with a brick gable at the end.
Only the front and the road end were filmed. The rear and far end are mirrored or plain.
All sizes and the exact position are estimates.
"""
import numpy as np
from campus.core.primitives import box, group, label, local, push
from campus.buildings.photo_fronts import sheet, world
from campus.buildings.map_fronts import bar

SITE=(912,214,26,16,-12.4,0)        # back to the river wall, front toward E Block
CLEARED={(887,213),(907,209),(927,205)}     # schematic trees with no evidence, on this spot
BRICK,MORTAR,WOOD,DARK,TILE,RIB='9a4034','b98a7c','a4603f','7c4430','b8674c','cc8064'
EAVE,HIP,RIDGE=22.4,25.6,32.6


def post(b,x,z):
    b(x,z,1.7,1.7,4.2,3.8,WOOD)
    for i,w in enumerate((1.35,1.75,1.3,1.7,1.25,1.6,1.3)):b(x,z,w,w,8+i*.75,.75,WOOD if i%2 else DARK)
    b(x,z,1.5,1.5,13.25,1.2,WOOD);b(x,z,2.3,2.3,14.45,1.2,WOOD)


def ribs(eave,hip,half,top,along):
    """Tile rows running down one hipped slope. eave and hip are (out, height)."""
    for u in np.arange(-half+.7,half,1.3):
        t=min(1,(half-abs(u))/(half-top))
        if t<.15:continue
        p,q=[(u,y+.25,o) if along else (o,y+.25,u) for o,y in (eave,tuple(np.add(eave,t*np.subtract(hip,eave))))]
        bar(SITE,p,q,.2,RIB)


def draw():
    W,D,angle=SITE[2:5]
    group('Brick pavilion · approximate')
    label('Brick pavilion',*SITE[:2],36)
    def b(x,z,w,d,y,h,c,k=1):
        u,v=local(SITE,x,z);box(u,v,w,d,y,h,c,angle,k)
    # Moulded plinth, solid to the walk.
    b(0,0,W+3,D+3,0,1,BRICK);b(0,0,W+1.8,D+1.8,1,2.5,BRICK);b(0,0,W+2.6,D+2.6,3.5,.7,WOOD)
    # Front posts, and one more behind the corner at each open end.
    xs=np.linspace(-W/2+1,W/2-1,4)
    for x in xs:post(b,x,D/2-1)
    for s in (-1,1):post(b,s*(W/2-1),-1.4)
    # Brick rear part with two small niches facing the open bay.
    b(0,-D/2+2.8,W,5.6,4.2,11.5,BRICK)
    for x in (-8,-3,3,8):b(x,-D/2+5.7,1.3,.2,8.6,2.2,DARK);b(x,-D/2+5.75,.7,.2,8.8,1.6,'40251f')
    # Shallow brackets make the stepped arch between posts.
    for a,c in zip(xs,xs[1:]):
        for x,s in ((a,1),(c,-1)):b(x+s*1.7,D/2-1,1.5,1,14.5,1.2,WOOD);b(x+s*2.8,D/2-1,1,.8,15.1,.6,WOOD)
    for s in (-1,1):
        for z,t in ((D/2-1,-1),(-1.4,1)):b(s*(W/2-1),z+t*1.7,1,1.5,14.5,1.2,WOOD)
    # Stepped cornice, brick frieze and the timber plate under the roof.
    b(0,0,W+.6,D+.6,15.65,1.1,WOOD);b(0,0,W+1.4,D+1.4,16.75,.55,DARK);b(0,0,W+2,D+2,17.3,.5,WOOD)
    b(0,0,W-.4,D-.4,17.8,4.4,BRICK)
    rng=np.random.default_rng(103843)
    for s in (-1,1):
        for u in np.arange(-W/2+1,W/2-1,1.9):
            b(u+rng.uniform(-.3,.3),s*(D/2-.17),1.1,.1,18.2+rng.integers(0,4)*.9,.32,MORTAR)
        for v in np.arange(-D/2+1,D/2-1,1.9):
            b(s*(W/2-.17),v+rng.uniform(-.3,.3),.1,1.1,18.2+rng.integers(0,4)*.9,.32,MORTAR)
        for v in np.arange(-D/2+.8,-D/2+5,1.3):
            for y in rng.choice(np.arange(5,15,.9),4,replace=False):b(s*W/2,v,.12,.9,y,.32,MORTAR)
    ex,ez=W/2+4.8,D/2+4.8;hx,hz=W/2+.2,8
    for s in (-1,1):
        for u in np.linspace(-W/2+1,W/2-1,8):bar(SITE,(u,18,s*(D/2+.2)),(u,EAVE-.5,s*(ez-1)),.3,WOOD)
        for v in np.linspace(-D/2+1,D/2-1,5):bar(SITE,(s*(W/2+.2),18,v),(s*(ex-1),EAVE-.5,v),.3,WOOD)
        b(0,s*(ez-.3),2*ex,.6,EAVE-1,1,DARK);b(s*(ex-.3),0,.6,2*ez-1.2,EAVE-1,1,DARK)
        # Flared lower roof, then the steeper upper slope to the ridge.
        sheet(SITE,[(-ex,EAVE,s*ez),(ex,EAVE,s*ez),(hx,HIP,s*hz),(-hx,HIP,s*hz)],.35,TILE)
        sheet(SITE,[(s*ex,EAVE,-ez),(s*ex,EAVE,ez),(s*hx,HIP,hz),(s*hx,HIP,-hz)],.35,TILE)
        sheet(SITE,[(-hx-.9,HIP,s*hz),(hx+.9,HIP,s*hz),(hx+.9,RIDGE,0),(-hx-.9,RIDGE,0)],.35,TILE)
        ribs((s*ez,EAVE+.35),(s*hz,HIP+.35),ex,hx,True);ribs((s*ex,EAVE+.35),(s*hx,HIP+.35),ez,hz,False)
        for u in np.arange(-hx-.6,hx+.7,1.3):bar(SITE,(u,HIP+.6,s*hz),(u,RIDGE+.4,0),.2,RIB)
        # Brick gable with a small vent, set back under the tile edge.
        x=s*(hx+.1);tri=[[0,1,2],[0,2,1]]
        push(world(SITE,[(x,HIP,-hz+.4),(x,HIP,hz-.4),(x,RIDGE,0)]),tri,BRICK,1)
        b(x+s*.1,0,.2,.9,HIP+2.1,.9,'40251f')
        for z in (-1,1):
            bar(SITE,(s*(hx+.8),HIP+.3,z*hz),(s*(hx+.8),RIDGE+.4,0),.35,WOOD)
            bar(SITE,(s*ex,EAVE+.5,z*ez),(s*hx,HIP+.6,z*hz),.4,TILE);b(s*hx,z*hz,1.3,1.3,HIP+.2,1.5,TILE)
    bar(SITE,(-hx-1,RIDGE+.5,0),(hx+1,RIDGE+.5,0),.5,TILE)
