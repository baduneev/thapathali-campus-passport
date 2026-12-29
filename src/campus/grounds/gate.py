"""Main gate and guard post. All dimensions are estimates.

Coordinates are plan units, as in build.py. The street is toward +Z.
Only the large parts need collision shapes, see walk/world.py.
"""
from campus.core.primitives import box, push, quad, group, label, line, surface, disk
from campus.core.lettering import text_mesh
import numpy as np
from math import pi, sin, cos

STONE, EDGE, REVEAL = 'fff9eb', 'ede3cf', 'b9ac93'
GREEN, RAIL, DARK = '008565', '069775', '00523f'
GATE = 'Entry arch · approximate'
POST = 'Guard post · approximate'
# xmin, xmax, street-normal min/max. Thin ironwork shares a single solid per leaf.
SOLIDS = [(673, 694, 851, 860), (694, 727, 855.3, 856.6),
          (727, 730, 853, 859), (740, 746, 851, 859),
          (739, 740, 846, 856), (633, 674, 851, 854), (788, 791, 851, 854)]


def slab(l, r, bottom, top, z0, z1, c):
    box((l+r)/2, (z0+z1)/2, r-l, z1-z0, bottom, top-bottom, c, 0, 1)


def facade(poly, z, c):
    """A decorative face on the street side, with no walk collision."""
    push([(x, y, z) for x, y in poly], [(0, i, i+1) for i in range(1, len(poly)-1)], c, 1)


def wall(l, r, b, top, z, back, seed, rake=0):
    # Sloping top edge and alternating stretcher bond. Each brick is two triangles.
    a, d = top(l), top(r)
    def left(y):
        return l+rake*(a-y)
    front = [(left(b),b,z), (r,b,z), (r,d,z), (l,a,z)]
    rear = [(x,y,back) for x,y,_ in front]
    quad(front, '8a4939')
    quad(rear[::-1], 'ae503b')
    for i in range(4):
        quad([front[i-1],rear[i-1],rear[i],front[i]], 'c6684b' if i == 3 else 'a84d38')
    rng = np.random.default_rng(seed)
    for row, y in enumerate(np.arange(b, max(a,d), .64)):
        for x in np.arange(l-(row%2)*.91, r, 1.82):
            x0, x1 = max(left(y),x)+.024, min(r,x+1.82)-.024
            if x1-x0 < .06 or min(top(x0),top(x1))-y < .1:
                continue
            u, v = [min(y+.608, top(t)-.03) for t in (x0,x1)]
            c = np.array([188,83,59])+rng.integers(-10,11)
            facade([(x0,y),(x1,y),(x1,v),(x0,u)], z+.025, c)


def emblem(x, y, z, r):
    # Stylised six-point campus emblem, drawn from the supplied photographs.
    def shape(n, radius, angle, depth, col):
        facade([(x+radius*r*cos(angle+i*2*pi/n),y+radius*r*sin(angle+i*2*pi/n))
                for i in range(n)], z+depth, col)
    for i, (ang, tint) in enumerate([(pi/2,'2ea4dd'),(-pi/2,'1677c2')]):
        shape(3,1,ang,.02+i*.065,'ffce68')
        shape(3,.89,ang,.05+i*.065,tint)
    for i, (size, c) in enumerate([(.515,'ffdd81'),(.45,'fff5de'),(.32,'bc3633'),(.245,'fff8dd')]):
        shape(20,size,0,.15+.025*i,c)
    shape(12,.16,pi/2,.255,'d02931')
    for side in (-1,1):
        facade([(x+r*side*a,y+r*b) for a,b in [(0,-.19),(.22,-.12),(.22,0),(0,-.065)]],
               z+.28,'1f578b')
        facade([(x+r*side*a,y+r*b) for a,b in [(.02,-.15),(.2,-.095),(.2,-.03),(.02,-.09)]],
               z+.31,'fff7e2')


def inscription(s, x, y, w, h, z, font='serif'):
    xy, tri = text_mesh(s,x,y,w,h,font)
    if font == 'serif':
        push(np.column_stack([xy+[.085,-.115],np.full(len(xy),z)]),tri,'5b4228',1)
        gold = np.array([224,177,88]) + ((xy[:,1:2]-y)/h)*52
        push(np.column_stack([xy,np.full(len(xy),z+.07)]),tri,gold,1)
    else:
        push(np.column_stack([xy,np.full(len(xy),z)]),tri,'fffff6',1)


def ironwork():
    for i, (l,r) in enumerate([(694.12,710.46),(710.54,726.88)]):
        x = (l+r)/2
        slab(l,r,4.45,13.95,855.68,856.12,GREEN)
        for j in range(15):
            a = l+.21+j*(r-l-.42)/14
            width = .21 if j not in (0,14) else .42
            slab(a-width/2,a+width/2,.97,17.7,855.6,856.23 if width>.3 else 856.03,RAIL)
        for y in (.9, 1.82, 4.33, 13.86, 16.58, 17.42):
            slab(l,r,y,y+.34,855.47,856.33,RAIL)
            slab(l,r,y-.09,y,856.17,856.25,DARK)
        for y in (2.25,15.42):
            a = l if i==0 else r
            slab(a-.23,a+.23,y,y+.84,855.36,856.5,DARK)
        emblem(x,12.54,856.25,.93)
        if i==0:
            inscription('त्रिभुवन विश्वविद्यालय',x,10.85,7.5,.83,856.24,'nepali')
            inscription('इन्जिनियरिङ अध्ययन संस्थान',x,9.49,11.3,.91,856.24,'nepali')
            inscription('थापाथली क्याम्पस',x,7.14,13.5,1.73,856.24,'nepali')
        else:
            inscription('TRIBHUVAN UNIVERSITY',x,10.85,8.62,.53,856.24,'sans')
            inscription('INSTITUTE OF ENGINEERING',x,9.52,12.65,.77,856.24,'sans')
            inscription('THAPATHALI CAMPUS',x,7.2,14.51,1.28,856.24,'sans')
    # Pedestrian gate swings inward, parked along the right jamb.
    for z in np.linspace(846.3,855.8,10):
        slab(739.25,739.71,1,17.7,z-.13,z+.13,RAIL)
    for y in (1,4.3,13.85,17.45):
        slab(739.16,739.82,y,y+.33,846.05,856.01,RAIL)
    slab(739.32,739.65,4.5,13.92,846.2,855.92,GREEN)


def verge():
    # A shallow verge and a few climbing stems in front of the brick pier.
    # The exact planting and the ends of the short return walls are schematic.
    surface([(625,853),(693,853),(693,866),(660,890),(625,890)],.57,'82a95c',3,1.25)
    surface([(741,853),(791,853),(791,891),(762,891),(741,866)],.57,'8ca961',3,1.25)
    for x, h, sign in [(680.5,8.7,1),(682.1,5.2,-1),(691.75,7.8,-1),(690,4.6,1),
                       (676,4,-1),(674.4,3.5,1),(744.4,3.8,1)]:
        disk(x,860.4,1.66,.59,.05,'547e45',9,3)
        rng = np.random.default_rng(round(x*10))
        t = x
        for j in range(10):
            y = .61+h*j/10
            u = t+sign*rng.uniform(-.28,.49)
            facade([(t-.055,y),(t+.055,y),(u+.045,y+h/10),(u-.045,y+h/10)],860.35,'526326')
            for k in (-1,1):
                w = k*rng.uniform(.45,1.13)
                z = 860.35+rng.uniform(.1,.45)
                peak = y+rng.uniform(.16,.83)
                quad([(t,y,860.35),(t+w*.48,y+.38,z),(t+w,peak,z+.17),(t+w*.5,y-.12,z)],
                     ['508045','7ea341','436d30','89ab57'][rng.integers(4)],3)
            t = u


def guard_post():
    """Flat-roofed post right of the small gate, and the open booth across the drive.

    Footprint from the campus plan. Heights and exact offsets are estimates. The door is closed because no interior is modeled.
    """
    group(POST)
    label('Guard post',767,840,24)
    l, r, back, front = 747, 788, 827, 854
    slab(l,r,0,15.4,back,front,'f3ecda')
    slab(l-.12,r+.12,0,1.1,back-.12,front+.12,'c9c0ad')
    # Deep green roof edge with a shadow line, overhanging every side.
    slab(l-2.6,r+2.2,15.4,16.6,back-2.4,front+2.8,'23785a')
    slab(l-3,r+2.6,16.6,17.9,back-2.8,front+3.2,'2f8a68')
    slab(l-2.8,r+2.4,17.9,18.05,back-2.6,front+3,'b7b5a9')
    def window(a, b, y0, y1, sill, z, out):
        # out is +1 for the street wall and -1 for the garden wall.
        def face(a, b, y0, y1, d, c):
            slab(a,b,y0,y1,min(z,z+out*d),max(z,z+out*d),c)
        face(a-.35,b+.35,y0-.35,y1+.35,.22,'ddd3bd')
        face(a,b,y0,y1,.42,'26302f')
        for x in np.arange(a+1.1,b-.5,1.4):
            face(x-.1,x+.1,y0,y1,.58,'4b4a42')
        if sill:
            face(a-.7,b+.7,y0-1.2,y0-.3,1.1,'1f7455')
    window(749.5,754.5,8,11.6,False,front,1)
    window(760,769,6.8,12,True,front,1)
    window(751,755.5,9,13,True,back,-1)
    window(762,766.5,3.4,6.8,True,back,-1)
    # Door toward the drive, with red-edged steps rising along the wall from the gate side.
    slab(l-.25,l,3.1,13.3,832.6,838.4,'6b3027')
    slab(l-.4,l,3.1,12.9,833.2,837.8,'2c1c18')
    slab(l-.18,l,0,3.9,838.4,front-3,'b8463b')
    for top, z0, z1 in [(3.1,831.5,839.5),(2.1,839.5,841.8),(1.1,841.8,844)]:
        slab(742.8,l,0,top,z0,z1,'e9e1cf')
        slab(742.7,l,top-.3,top+.02,z0-.05,z1+.1,'9c9a90')
    # Small open booth with two seats beside the two-wheeler parking.
    for x in (675.4,682.6):
        for z in (815.4,822.6):
            slab(x-.35,x+.35,.6,13,z-.35,z+.35,GREEN)
    slab(675,683,.6,1.2,815,823,'8a6a4c')
    slab(675,675.4,1.2,8,815,823,GREEN)
    for z in (815.2,822.6):
        slab(675,683,1.2,5.2,z,z+.25,GREEN)
    slab(673.6,684.4,13,14.2,813.6,824.4,'2f8a68')
    slab(674.4,683.6,14.2,14.7,814.4,823.6,DARK)
    for z, c in [(817.2,'3f86c4'),(820.8,'2d3336')]:
        slab(676.6,679.6,3.6,4.1,z-1.3,z+1.3,c)
        slab(676.4,676.9,4.1,7,z-1.3,z+1.3,c)
        slab(677.7,678.3,1.2,3.6,z-.3,z+.3,'50575a')


def entrance():
    group(GATE)
    label('Gate · approx.',712,856,48)
    # Slanted red backing with two vertical openings visible above the beam.
    slope = lambda x: 37.5+(x-672)*.138
    wall(669,680,.05,slope,857.6,851,1,.189)
    wall(680,718,30,slope,857.6,851,2)
    for i, (l,r) in enumerate([(718,719.2),(721,722.2),(724,726.5)]):
        wall(l,r,32,slope,857.6,855.4,3+i)
    for l,r in [(719.2,721),(722.2,724)]:
        wall(l,r,43.1,slope,857.6,855.4,6)
    # Recessed, framed brick niche in the broad left pier.
    slab(679,694,.05,30,851,857.8,EDGE)
    for l,r,b,t in [(679,681.9,.05,30),(691.1,694,.05,30),(681.9,691.1,.05,7.8),(681.9,691.1,24.7,30)]:
        slab(l,r,b,t,857.75,859.5,STONE)
    wall(681.9,691.1,7.8,lambda x:24.7,858.16,857.9,8)
    for x in (681.7,691.3):
        slab(x-.2,x+.2,7.4,25.1,859.43,859.87,EDGE)
    for y in (7.4,24.7):
        slab(681.46,691.54,y,y+.42,859.48,859.9,STONE)
    slab(685.45,687.55,25.35,25.98,859.5,860.3,'423c37')
    slab(685.59,687.41,25.37,25.6,860.27,860.36,'fff0b2')
    emblem(686.5,19.77,858.77,3.48)
    # Two-stage arch and the vertical fins above the pedestrian opening.
    for x in (727,740):
        slab(x,x+3,.04,25.25,853,859,STONE)
    wall(743,746,.03,lambda x:17.3,856,851,11)
    slab(727,743,23.18,25.43,852.88,859.08,STONE)
    for x in (731.5,737.1):
        slab(x,x+1.9,25.43,30,854,857.6,EDGE)
    slab(679,746,29.6,35.35,852,859.5,STONE)
    slab(678.6,746.55,35.35,35.96,851.6,860.04,'fffef7')
    slab(694,746,29.39,29.6,852,859.34,REVEAL)
    for x in (709.25,710.85,712.45):
        slab(x-.54,x+.54,31.08,36.5,859.5,860.18,REVEAL)
        slab(x-.44,x+.44,31.36,36.83,859.85,860.53,STONE)
    inscription('TRIBHUVAN UNIVERSITY',694.6,33.71,18.95,1.07,859.66)
    inscription('INSTITUTE OF ENGINEERING',694.6,31.61,26.38,1.62,859.66)
    inscription('THAPATHALI CAMPUS',729,32.33,29.5,2.24,859.66)
    ironwork()
    # Short returns and an apron bridge the gap between the plan and street.
    for l,r in [(633,676.5),(788,791)]:
        slab(l,r,0,12.6,851,854,'f0e5ce')
        slab(l-.15,r+.15,12.6,13.2,850.5,854.5,'66816b')
    verge()
    surface([(694,866),(694,849),(702,837),(731,837),(741,846),(741,866),
             (762,891),(762,919),(660,919),(660,890)],.64,'848781',3,.88)
    for path in [[(693,860),(693,866),(660,890)],[(741,859),(741,866),(762,891)]]:
        line(path,1.1,.61,'e0d7c5',.5,3)
    for x in (694,710.5,727,730,740):
        slab(x-.15,x+.15,.65,.9,854.4,857.3,'515449')
    guard_post()
