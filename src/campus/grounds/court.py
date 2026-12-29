"""Basketball court, its fence, and the badminton court beside H Block.

The footprint is traced from the campus plan. Equipment and finishes are estimated.
"""
from math import cos, sin, pi
import numpy as np
from campus.core import primitives as P


def _paving():
    """Shallow, staggered pavers with a muted red and ochre border."""
    rng = np.random.default_rng(614)
    verts, shades, faces = [], [], []
    # Draft in the slab frame. The overlapping inner edge is hidden by concrete.
    def course(across, length, edge, sign, row, tone):
        y = edge + row * 1.24
        for t in np.arange(-length / 2 - (row % 2) * 1.55, length / 2, 3.1):
            a, b = max(-length/2, t) + .045, min(length/2, t+3.1) - .045
            if b <= a:
                continue
            i = len(verts)
            for u, v in [(a,y), (a,y+1.16), (b,y+1.16), (b,y)]:
                verts.append([u,.93,sign*v] if across else [sign*v,.93,u])
            shades.extend([P.color(tone).astype(int) + rng.integers(-5,6)]*4)
            faces.extend([(i,i+1,i+2), (i,i+2,i+3)])

    for side in (-1,1):
        for j, tint in enumerate(('d6d1c4','d9d3c7','ddbc87','c98270','d1cdbf','d9d4c9')):
            course(True, 98.9, 83.06, side, j, tint)
        for j, tint in enumerate(('d2cdbf','d8d2c6','ddb988','c48170','d8d2c6')):
            course(False, 166.1, 43.3, side, j, tint)
    P.push(np.asarray(verts) @ P.axis(-1) + [361,0,446], faces, shades, 3)


def _markings():
    blue, ochre = '8b9fa7', 'e0bf87'

    def arc(z, r, start, stop, tint, y, width=.48, n=32):
        pts = [(361+u*cos(t), y, z+u*sin(t))
               for t in np.linspace(start, stop, n+1) for u in (r-width/2,r+width/2)]
        P.push(pts, P.tris([[i,i+1,i+3,i+2] for i in range(0,2*n,2)]), tint, 3)

    P.line([(321,367),(401,367),(401,525),(321,525),(321,367)],.67,1.32,ochre,.04)
    P.line([(321,446),(401,446)],.53,1.31,blue,.04)
    arc(446,10,0,2*pi,blue,1.39)
    for z, s in [(367,1),(525,-1)]:
        # Faint teal inside the lane and grey-blue linework on worn concrete.
        P.box(361,z+15.5*s,26,31,1.275,.025,'adc5bd')
        P.line([(348,z),(348,z+s*31),(374,z+s*31),(374,z)],.54,1.32,blue,.04)
        arc(z+s*31,13,0,2*pi,blue,1.38)
        arc(z+s*6,34,0,pi*s,blue,1.4,n=40)
        for x in (327,395):
            P.box(x,z+s*3,.48,6,1.31,.035,blue)


def _rim(z):
    # An open metal ring. Fine, crossed cords taper toward the open bottom.
    def point(a,y,r):
        return (361+r*cos(a),y,z+r*sin(a))

    ring = [point(a,y,r) for a in np.linspace(0,2*pi,25)
            for y,r in [(20.1,1.53),(20.3,1.53),(20.3,1.34),(20.1,1.34)]]
    P.push(ring, P.tris([[i+j,i+k,i+4+k,i+4+j] for i in range(0,96,4)
                         for j,k in ((0,1),(1,2),(2,3),(3,0))]), 'c45536', 3)
    for i in range(10):
        a = 2*pi*i/10
        for s in (-1,1):
            for y,r,b,h,u,c in [(20.16,1.43,a,18.5,1.05,a+s*.61),
                                 (18.5,1.05,a+s*.61,17.35,.88,a+s*.94)]:
                P.quad([point(b-.03,y,r),point(b+.03,y,r),
                        point(c+.04,h,u),point(c-.04,h,u)], 'fcf5df', 3)


def _basket(z, s):
    post, board = z-4*s, z+6*s
    blue, steel = '398dc1', '667b84'
    # The pole and low tie are top-level solids so the walk cannot cross
    # the diagonal brace. The high arms, target and net are overhead.
    P.disk(361,post,.78,.88,20.1,blue,10)
    P.box(361,post-2.4*s,.55,5,4.5,.51,'9da75f')
    P.box(361,post-5*s,1.8,1.8,.9,.52,'aea895')
    # Straight braces in vertical YZ planes, pitched to their endpoints.
    def brace(y0,z0,y1,z1,w,tint):
        dy, dz = y1-y0, z1-z0
        length = np.hypot(dy,dz)
        rot = np.array([[1,0,0],[0,dy/length,dz/length],[0,-dz/length,dy/length]])
        P.push((P.cube*[w,length,w]) @ rot + [361,(y0+y1)/2,(z0+z1)/2], P.ct, tint, 3)

    brace(1.2,post-5*s,15.2,post,.52,'abb360')
    brace(20.45,post,25.68,board,.33,steel)
    brace(16.38,post,19.17,board,.32,steel)
    P.box(361,z+s,.84,10,20.03,.95,blue)
    P.box(361,board,11,.36,19,6.85,steel)
    P.box(361,board+s*.21,10.43,.1,19.3,6.27,'aec0c4')
    for x in (359.2,362.8):
        P.box(x,board+s*.32,.24,.16,20.3,2.78,'fffaf0')
    for y in (20.28,22.92):
        P.box(361,board+s*.32,3.8,.16,y,.24,'fffaf0')
    P.box(361,board+s*.48,1.08,.96,19.94,.35,'bd5032')
    _rim(board+2*s)


YARD = [(175.5,357.6),(309.5,331.4),(311.7,355),(311.7,403),(176,403)]
NET = (253,374)            # middle of the badminton court
TREES = [(195,361),(195,382),(281,370)]      # invented trees that stood on the yard


def badminton():
    """Badminton court on the concrete yard beside H Block.

    The place, floor and blue sheet are real. The net and lines follow the standard sizes, 13.4 x 6.1 m, at the
    model's unverified .16 m per unit.
    """
    P.group('Badminton court')
    P.surface(YARD,.86,'cfccc2',3,.8)
    X,Z=NET;m=1/.16;white='f7f6ef'
    L,W,single=13.4*m/2,6.1*m/2,5.18*m/2
    short,back=1.98*m,L-.76*m
    def mark(x0,z0,x1,z1):
        w=.36                                    # 40 mm lines would be .25, too thin to read
        P.surface([(X+min(x0,x1)-w/2,Z+min(z0,z1)-w/2),(X+max(x0,x1)+w/2,Z+min(z0,z1)-w/2),
                   (X+max(x0,x1)+w/2,Z+max(z0,z1)+w/2),(X+min(x0,x1)-w/2,Z+max(z0,z1)+w/2)],.93,white,3)
    for s in (-1,1):
        mark(-L,s*W,L,s*W);mark(-L,s*single,L,s*single)
        for x in (short,back,L):mark(s*x,-W,s*x,W)
        mark(s*short,0,s*L,0)
        P.box(X,Z+s*W,.5,.5,.86,1.55*m,'2f4f8c')
        P.box(X,Z+s*W,3,2.2,.86,.5,'4b5054')
    # Net: 1.55 m at the posts, .76 m deep, with a white tape along the top.
    top=.86+1.53*m;low=top-.76*m
    P.box(X,Z,.22,2*W,top-.4,.45,white)
    def cord(z,y,d,h):P.push(P.cube*[.09,h,d]+[X,y+h/2,Z+z],P.ct,'5b3f33',3)
    for z in np.linspace(-W+.4,W-.4,40):cord(z,low,.09,top-low)
    for y in np.linspace(low,top-.5,8):cord(0,y,2*W-.8,.09)
    # Blue sheet tied along the boundary wall and up to a fence post.
    wall=lambda x:326+(321-x)*29/148+2.6
    edge=[(251,8.6),(258,9.8),(266,9),(275,8.3),(284,9.4),(292,12.4),(299,17.4)]
    pts=[(x,y,wall(x)+.7*(i%2)) for i,(x,h) in enumerate(edge) for y in (1,h)]
    faces=[f for i in range(0,2*len(edge)-2,2) for f in ((i,i+1,i+3),(i,i+3,i+2),(i,i+3,i+1),(i,i+2,i+3))]
    P.push(pts,faces,'71819c',3)
    P.box(299.6,wall(299.6),.8,.8,.86,17,'4b3a38')


def fence(path):
    """Tall wire mesh on dark posts with four rails. The rails stop the walk."""
    from campus.buildings.canteen import net
    dark='46302e'
    for a,b in zip(path,path[1:]):
        a,b=np.array(a,float),np.array(b,float);L=np.hypot(*(b-a));deg=np.degrees(np.arctan2(*(b-a)[::-1]));n=max(1,round(L/20))
        for k in range(n+1):P.box(*(a+(b-a)*k/n),.8,.8,.5,28,dark,deg)
        for y in (3.8,12,20,28):P.box(*((a+b)/2),L,.35,y,.35,dark,deg)
        net((0,0,0,0,0,0),a,b,1,28,28,'5d5a58')


def brick_edge(path):
    """Low red brick edge, one step high."""
    for a,b in zip(path,path[1:]):
        a,b=np.array(a,float),np.array(b,float);deg=np.degrees(np.arctan2(*(b-a)[::-1]))
        P.box(*((a+b)/2),np.hypot(*(b-a))+1,3,.1,2.5,'a5483c',deg)


def corner():
    """Mesh fence, brick edges and green netting round the court corner"""
    P.group('Court corner · mesh fence and brick edge')
    wall=lambda x:326+(321-x)*29/148+2.3
    fence([(284,408),(306,408),(306,538)]);brick_edge([(284,405.6),(308.8,405.6)]);brick_edge([(308.8,405.6),(308.8,538)])
    fence([(179,wall(179)),(299.6,wall(299.6)),(318,346),(345,350.6),(411,350.6)])
    brick_edge([(299.5,336.5),(316.5,348.6),(344.5,353.2),(411,353.2)])
    # Loose green netting hung along the stone wall. Folds are invented.
    rng=np.random.default_rng(138);xs=np.arange(319,412,4.)
    pts=[(x,y,327.9-(x-321)*4/119) for x in xs for y in (rng.uniform(4,6.4),rng.uniform(7.6,9.6))]
    P.push(pts,[f for i in range(0,2*len(xs)-2,2) for f in ((i,i+1,i+3),(i,i+3,i+2),(i,i+3,i+1),(i,i+2,i+3))],'2f8f6b',3)


def draw():
    P.group('Basketball court · traced position')
    P.box(361,446,99,181,.08,.81,'aca89e',-1)
    _paving()
    P.box(361,446,90,168,.89,.38,'dad6cb')
    _markings()
    _basket(367,1)
    _basket(525,-1)
    # Keep the original Research-side fence and the open Library stair approach.
    # The fence turns back to H Block at its corner, so the concrete yard beyond is open to the court
    corner()
    badminton()
    P.label('Court',360,447,8)
