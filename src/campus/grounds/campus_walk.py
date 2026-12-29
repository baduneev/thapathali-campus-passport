"""Details checked against a full walk round the campus: water points, sheds, stairs and small fittings.

Visible surfaces only. Every size and spacing is an estimate. People, vehicles in use, notices and
building rubble are left out.
"""
import numpy as np
from campus.core import primitives as P
from campus.core import nature
from campus.core.primitives import local, disk
from campus.buildings.photo_fronts import sheet, bar, words
from campus.buildings.map_fronts import wall, window

RED,DEEP='b5332f','8f2a2c'
CREAM,GREEN,KERB='f3e6c0','0f9a4c','1f7a57'
TILE,TROUGH,LEG='eef0ec','4f565a','85898a'


def solid(site):
    """Boxes in a building's own directions that the walk treats as solid."""
    def put(x,z,w,d,y,h,tint,k=1):
        u,v=local(site,x,z);P.box(u,v,w,d,y,h,tint,site[4],k)
    return put


def trim(site):
    """The same, for thin decoration the walk can ignore."""
    turn=P.axis(site[4])
    def put(x,z,w,d,y,h,tint,k=1):
        u,v=local(site,x,z);P.push((P.cube*[w,h,d])@turn+[u,y+h/2,v],P.ct,tint,k)
    return put


def flat(site,points,tint):
    n=len(points);f=P.tris([list(range(n))])
    P.push([(u,y,v) for x,y,z in points for u,v in [local(site,x,z)]],f+[t[::-1] for t in f],tint,1)


# ---------------------------------------------------------------- water points

def tap_wall(site,face,u,n,w):
    """White tiles, a patterned grey trough on two legs and a row of taps"""
    s=wall(site,solid(site),face);t=wall(site,trim(site),face)
    s(u,.25,w,.4,1,10.2,TILE)
    for y in np.arange(5.6,11,1.7):t(u,.47,w,.05,y,.07,'c3c9c6')
    for x in np.arange(-w/2+1.7,w/2-.3,1.7):t(u+x,.47,.07,.05,1,10.2,'c3c9c6')
    s(u,1.95,w+.5,3.4,4.2,1.35,TROUGH);t(u,1.95,w-.7,2.6,5.52,.06,'33393b')
    for y in (4.45,4.85,5.25):
        for x in np.arange(-w/2+.3,w/2-.2,1.05):t(u+x+(y==4.85)*.5,3.68,.55,.06,y,.14,'aeb4b4')
    for x in (-1,1):s(u+x*(w/2-.55),1.95,1.3,3,.9,3.3,LEG)
    for i in range(n):
        x=u+(i-(n-1)/2)*w/(n+.3)
        t(x,.7,.7,.12,7.35,.7,'b9c3c6');t(x,1.05,.3,1,7.6,.28,'98a5a9');t(x,1.5,.28,.28,7.1,.6,'98a5a9');t(x,.95,.7,.2,8,.18,'98a5a9')
        t(x,.5,1.7,.06,9.8,.55,GREEN)


def tank(site,x,z,frame,skirt=None):
    """Black tank on a steel stand. skirt fills the lower half with painted sheet."""
    s,t=solid(site),trim(site);u,v=local(site,x,z)
    disk(u,v,3.3,12.6,6.6,'23282a',14,1);disk(u,v,3.3,19.2,1.1,'1c2022',14,1,.45)
    for y in (14,15.6,17.2):disk(u,v,3.42,y,.3,'2f3537',14,1)
    t(x,z,7.2,7.2,12,.6,frame)
    for a in (-3.3,3.3):
        for c in (-3.3,3.3):s(x+a,z+c,.45,.45,.6,11.4,frame)
    if skirt:s(x,z,6,6,.9,6.4,skirt)


def tree(site,x,z,h=15,r=5.5,planter=0,stems=1):
    """Trunk with the campus's white and red paint bands."""
    u,v=local(site,x,z);y=.9
    if planter:
        disk(u,v,planter,.9,3,KERB,20,1);disk(u,v,planter-.5,3.9,.15,'7d7444',18,1);y=3.9
    for i in range(stems):
        a=u+(i-(stems-1)/2)*1.9
        P.core(a,v,.72,y,h);P.core(a,v,.8,y+.1,1.5);P.core(a,v,.79,y+1.6,1.7)
        rng=nature.seeded(a,v)
        at=nature.trunk(a,v,y,h,.7,'5f4a38',((i-(stems-1)/2)*1.6,0),((0,1.6,'8e2b30'),(1.6,3.3,'efece2')),rng)
    top=y+h
    for dx,dz,k,q in ((0,0,1,0),(r*.5,r*.3,.72,-2),(-r*.5,-r*.25,.75,-1.2)):
        P.core(u+dx,v+dz,r*k*.6,top-3+q,r*.55);P.core(u+dx,v+dz,r*k*.96,top-3+q+r*.55,r*.8)
    nature.crown(u,v,top-3,r*1.15,r*1.5,('3f5a35','587640','4b6a3a'),rng,at,5,reach=.34)


def water_points(sites):
    arch,d,civil=sites[2],sites[12],sites[11]
    # Architecture corner
    W,D=arch[2:4]
    tap_wall(arch,'+x',-28.8,2,8.6)
    sheet(arch,[(W/2+.3,15.6,-35.5),(W/2+.3,15.6,-22),(W/2+5.6,14.5,-22),(W/2+5.6,14.5,-35.5)],.35,'d9ddd0')
    P.surface([local(arch,*q) for q in ((W/2,-D/2-3),(W/2+15,-D/2-3),(W/2+16,D/2-4),(W/2,D/2-4))],.75,'a9a79d',3)      # concrete apron
    tank(arch,W/2-7,-D/2-6,'3b3436');tree(arch,W/2+.5,-D/2-7,13,4,3.6)
    # D Block, right of the last window
    W,D=d[2:4]
    tap_wall(d,'+z',86.8,4,11.4)
    P.surface([local(d,*q) for q in ((63,D/2+1),(W/2,D/2+1),(W/2,D/2+23),(63,D/2+23))],.45,'b0ada2',3)      # concrete
    tank(d,W/2-8.5,D/2+4.6,'7a4034','1f7a57')
    t=trim(d);t(W/2-9.5,D/2+8,2.7,1.2,7.6,3.6,'b9c9d2');t(W/2-9.5,D/2+8.65,2.3,.08,7.9,1.9,'2f8fd0')
    for x in np.arange(1,12,1.6):t(W/2-4.7,D/2+8.2,1.6,.2,x,.2,'7a4034')      # ladder
    tree(d,W/2-10,D/2+16.5,17,6.5,5,2)
    s=solid(d);s(72.8,D/2+5,11,2.6,3.6,.35,'2c6ea8')
    for x in (-5,5):s(72.8+x,D/2+5,.35,2.4,.9,2.7,'2b3437')
    t(72.8,D/2+3.7,11,.3,5,1.6,'2c6ea8')
    # B Block courtyard
    tap_wall(civil,'+x',-civil[3]/2+3.9,3,7)


def canteen_sinks(site):
    """Three double steel sinks on a dark counter. The mirror stays blank."""
    s,t=solid(site),trim(site);x=site[2]/2+1.5;c=site[3]/2-8.8
    s(x+.1,c,2.9,15.6,5,.5,'4c4f51');s(x-.2,c,2.2,15,.95,4.05,'d9cfae')
    t(x-1.35,c,.2,15.6,5.5,9.5,CREAM)
    for i in (-5.1,0,5.1):
        t(x+.2,c+i,2,4.4,5.5,.1,'c9ced0')
        for k in (-1.05,1.05):t(x+.25,c+i+k,1.5,1.8,5.6,.04,'7d868a')
        t(x-.85,c+i,.25,.25,5.5,1.5,'aeb8bc');t(x-.4,c+i,1.1,.22,6.9,.2,'aeb8bc')
    t(x-1.2,c-1.6,.1,2.6,8.6,4,'a9c0c6');t(x-1.1,c+1.4,.5,.8,8.6,1.5,'e8e6f2')
    for i in (-4.6,4.6):t(x-1.2,c+i,.1,4,12.2,1.1,GREEN)
    t(x-1,c-3.4,.35,.35,5.5,9.5,'26292b')


# ---------------------------------------------------------------- Architecture

def lattice(site,u,y,w,h,cols,rows):
    """Red concrete grid on the end wall. Each cell has a red corner triangle with a round hole over glass."""
    t=wall(site,trim(site),'+x');X=site[2]/2
    t(u,.55,w,.2,y,h,'8b979c')
    cw,ch=w/cols,h/rows
    for i in range(cols+1):t(u-w/2+i*cw,.95,.42,1,y-.2,h+.4,RED)
    for i in range(rows+1):t(u,.95,w+.4,1,y+i*ch-.21,.42,RED)
    for i in range(cols):
        for j in range(rows):
            a,b=u+w/2-i*cw-.2,u+w/2-(i+1)*cw+.2;p,q=y+j*ch+.2,y+(j+1)*ch-.2
            flat(site,[(X+.8,p,a),(X+.8,p,b),(X+.8,q,a)],'744a49')
            c,e,r=a+(b-a)*.3,p+(q-p)*.3,min(cw,ch)*.13
            flat(site,[(X+.84,e+r*np.sin(k*np.pi/3),c+r*np.cos(k*np.pi/3)) for k in range(6)],'20282c')


def architecture(site,b,bays):
    W,D,H=site[2],site[3],site[5];span=(W-6)/bays;split=36
    # Red concrete on the workshop side and both ends. Cream above, and along the C Block lane.
    for face,length in (('+z',W),('+x',D)):
        put=wall(site,b,face)
        put(0,.3,length+1.2,.7,1,split-1,RED);put(0,.6,length+1.6,1.3,split-.6,1.2,DEEP)
    put=wall(site,b,'+z')
    for i in range(bays-1):window(put,-W/2+3+span*(i+.5),41,span*.5,8,'e9e3d2',3,0)
    put(W/2-14,.5,6.4,1,39.5,11,'7a5547');put(W/2-14,1.05,5.2,.3,39.5,10.2,'26302f')      # to the steel stair
    # End wall toward the canteen road.
    for u,y,w,c in ((19.5,3.8,18,6),(-12,3.8,18,6),(15,20.5,27,9),(-12,20.5,18,6)):lattice(site,u,y,w,14.3 if y<9 else 13.6,c,5)
    put=wall(site,b,'+x')
    put(4.2,.9,8.6,.8,1.2,15.4,DEEP);put(4.2,1.35,7.6,.2,3,12.8,'1f2728')
    for k in np.arange(-3.4,3.5,.85):put(4.2+k,1.5,.16,.12,3,12.8,'5d6668')
    for y in (6,9.5,13):put(4.2,1.5,7.6,.12,y,.2,'5d6668')
    for k,h in ((4.6,.7),(3,1.4)):put(4.2,k/2+.4,11,k,.95,h,'a9a79d')
    put(7.5,2,12.5,.5,16.6,4.2,GREEN);put(20.5,2,9.5,.5,17.6,3.4,GREEN)
    from campus.buildings.map_fronts import end_words
    end_words(site,'THAPATHALI CAMPUS',7.5,19.7,W/2+2.4,1,8.6,.95,'ffffff')
    end_words(site,'DEPARTMENT OF ARCHITECTURE',7.5,17.9,W/2+2.4,1,11.4,1.05,'ffe94a')
    end_words(site,'DEPARTMENT OF ARCHITECTURE',20.5,19.3,W/2+2.4,1,8.4,.7,'ffe94a')
    for z in (-20,0,20):window(put,z,41,10,8,'e9e3d2',3,0)
    put(-2.6,.9,2,.3,7,2.4,'e6e3dc')
    # Lane side.
    put=wall(site,b,'-z')
    put(0,.3,W+.8,.7,1,3,'cdbf98')
    for y in (15.2,33.2,49.6):put(0,1.3,W+1,2.4,y,1.1,RED)
    for i in range(bays):
        u=-W/2+3+span*(i+.5)
        for y in (6.2,20.5,38):window(put,u,y,span*.56,8.4,'e9e3d2',3,.68)
    for i in range(0,bays+1,2):put(-W/2+3+span*i,.9,2.6,1.8,1,H-3,RED)
    # Grass strip, long green kerb and painted trees.
    s=solid(site);z=-D/2
    s(-8,z-6.2,W-20,10.6,.6,.45,'8f9a5c',3);s(-8,z-12,W-20,1.1,.6,2,KERB)
    for i in range(6):tree(site,-W/2+14+i*17.5,z-7.5,14+(i%3),4.6)


# ---------------------------------------------------------------- Workshop entrance from the C Block lane

def auditorium_side(site,b):
    """Blank cream wall along the passage, with a small brown door and a red pier at the lane."""
    W,D,H=site[2],site[3],site[5];put=wall(site,b,'+z')
    put(0,.4,W+.6,.8,.95,4.4,KERB)
    put(W/2-4.5,.7,9.6,1.4,.95,H-3,RED)
    put(W/2-16,.7,7,1.2,4.6,12.4,'3a2220');put(W/2-16,1.35,6,.12,5.1,11.4,'5d2a27')
    put(W/2-16,1.45,.2,.1,5.1,11.4,'3a2220')


def workshop_passage(sites):
    """Concrete passage between Architecture and the Auditorium to a closed folding grille.

    The hall behind it is outside the walk.
    """
    P.group('Workshop entrance by Architecture')
    arch,shop=sites[2],sites[1];W,D=arch[2:4];s,t=solid(arch),trim(arch);x=-W/2
    P.surface([local(arch,*q) for q in ((x-20.2,D/2+2),(x-20.2,-D/2-21),(x-14,-D/2-22),(x+1,-D/2-18),(x+1,D/2+2))],.96,'aaa79c',3)
    # Architecture's side: cream above a green base, red pier at the lane.
    side=wall(arch,t,'-x')
    side(0,.4,D+.6,.8,.95,4.4,KERB);side(-D/2+4.5,.7,9.6,1.4,.95,50,RED)
    # Stepped landing with a dark door, and the white screen beside it.
    for k,w in ((0,5.4),(1,4),(2,2.6)):s(x-w/2-.3,8.5+k*1.2,w,9-k*2.4,.96,.75+k*.7,'8b8a84')
    side(10,.6,6,1,3.1,14,'3a2220');side(10,1.15,5,.12,3.1,13.2,'2a2f31')
    for u in np.arange(-2.2,2.3,.75):side(10+u,1.25,.14,.12,3.1,13.2,'6b5a54')
    side(1.5,.6,9,.8,13,5,'e9e3d2');side(1.5,1.05,8.2,.12,13.5,4,'33474f')
    s(x-2.9,14.6,5.8,.7,.96,11.5,'efeee9');s(x-5.6,13,.9,2.6,.96,7,'efeee9')
    # End wall of the workshop with the grille.
    X,ZD=shop[2]/2,-24.7;e,m=solid(shop),trim(shop)
    m(X+1,ZD,1.1,20.4,.95,27.5,CREAM)
    e(X+4.4,-35.6,8.8,1.6,.95,28,CREAM);e(X+1.2,-13.8,2.4,1.8,.95,28,CREAM)
    l,r=-34.4,-19.6;c,w=(l+r)/2,r-l
    e(X+1.6,c,.5,w,.95,17.6,'3c4447');m(X+2.3,ZD,2,20,18.6,1.4,'dccf9f')
    for u in (l,r):m(X+2.3,u,.8,.7,.95,17.7,'4a2b28')
    rows=np.linspace(1.6,18.2,10);cols=np.linspace(l+.3,r-.3,17)
    for u in cols:bar(shop,(X+2.4,.96,u),(X+2.4,18.6,u),.09,'5a3a35')
    for a,d in zip(rows,rows[1:]):
        for i,(u,v) in enumerate(zip(cols,cols[1:])):
            bar(shop,(X+2.4,a,u),(X+2.4,d,v),.07,'5a3a35');bar(shop,(X+2.4,d,u),(X+2.4,a,v),.07,'5a3a35')
    m(X+2.7,c,.3,1.2,9.6,1.3,'d9d9d2')
    bar(shop,(X+2.4,.96,-17.6),(X+2.4,28,-17.6),.32,'cdbd8c')
    tree(arch,x+4,-D/2-8,13,4,3.8,2)


# ---------------------------------------------------------------- F Block

def drawing_block(site,b):
    """Painted brick, twin doors under a gabled tin porch and barred white windows."""
    W,D,H=site[2],site[3],site[5];rows=np.arange(5,H-1,1.5)
    def barred(put,u,w):
        put(u,.5,w+1,1,7.6,10,'e9ece8');put(u,1.02,w,.1,8.1,9,'38565c')
        for t in (-.25,0,.25):put(u+w*t,1.1,.4,.2,8.1,9,'e9ece8')
        put(u,1.1,w,.2,14.2,.4,'e9ece8');put(u,1.2,w+1.4,1.6,6.9,.6,KERB);put(u,.7,w+2,1.3,17.6,1.1,'ece6d8')
        for t in np.linspace(-.5,.5,max(3,int(w/1.15))):put(u+w*t,1.62,.13,.13,7.6,10,'2b3033')      # black bars
        for y in (9.5,12,14.6):put(u,1.62,w,.13,y,.13,'2b3033')
    for face,length in (('+z',W),('-z',W),('+x',D),('-x',D)):
        put=wall(site,b,face)
        put(0,.35,length+.7,.7,1,2.8,'e6e1d5')
        for y in rows:put(0,.06,length+.1,.12,y,.13,'7f2326')
    put=wall(site,b,'+z')
    for u,w in ((-60.5,15),(-41,15),(-21.5,15),(-2.5,13),(43,15),(62,12)):barred(put,u,w)
    for u in (-71,-50.7,-31.2,-11.8,22,52.6,71):put(u,1,3,2,1,H-2.2,'a02c2b')
    for u in (16.6,27.4):
        put(u,.4,8.2,.8,2.4,15.4,'efe8db');put(u,.9,6.6,.3,2.4,14.6,'4a2c2a')
        put(u,1.1,5.6,.1,13.6,2.6,'6d7f86');put(u+2.4,1.1,.4,.3,8.8,1.4,'b9b9b4')
    # Landing with a long step, then the porch.
    put(22,4.8,31,9.6,.95,1.4,'b9b4a4');put(22,10.4,31,1.8,.95,.7,'d6d2c2')
    out=D/2+11.5
    for x in (7.6,36.4):bar(site,(x,.95,out-.6),(x,17,out-.6),.32,'6d3a34')
    for x0,x1,y0,y1 in ((6,22,17,21.6),(22,38,21.6,17)):
        sheet(site,[(x0,y0,D/2-1),(x1,y1,D/2-1),(x1,y1,out),(x0,y0,out)],.35,'86504a')
        for z in (D/2+3,out-.6):bar(site,(x0+.5,y0-.2,z),(x1,y1-.2,z),.22,'6d3a34')
    bar(site,(7.6,16.9,out-.6),(36.4,16.9,out-.6),.22,'6d3a34')
    put(31,2.3,17,.4,16.2,5.2,GREEN)
    words(site,'ENGINEERING DRAWING BLOCK',31,20,D/2+2.6,1,15.4,1.25,'ffe94a')
    words(site,'[ BLOCK F ]',31,18.5,D/2+2.6,1,6,.95,'ffffff');words(site,'THAPATHALI CAMPUS',31,17.2,D/2+2.6,1,11.5,1.05,'ffffff')
    put(16.6,1.2,6,.3,18.1,1.2,GREEN);words(site,'BLOCK-F',16.6,18.7,D/2+1.45,1,4.4,.8,'ffe94a')
    # The far side and ends were not filmed closely. Plain windows only.
    put=wall(site,b,'-z')
    for u in np.linspace(-58,58,6):barred(put,u,13)
    for face in ('+x','-x'):
        put=wall(site,b,face);barred(put,0,11)
        for u in (-D/2+1,D/2-1):put(u,1,3,2,1,H-2.2,'a02c2b')


def bamboo_shelter(site):
    """Bamboo frame over two orange clay seats at the Robotics end of F Block."""
    P.group('Bamboo shelter by F Block')
    s=solid(site);x,z=57,site[3]/2+20;cane='c9a964'
    for a in (-7,7):
        for c in (-5,5):
            s(x+a,z+c,.8,.8,.9,13,cane)
            bar(site,(x+a,11,z+c),(x+a*.6,14,z+c),.25,cane)
    for c in np.linspace(-5.6,5.6,4):bar(site,(x-8.4,14.2,z+c),(x+8.4,14.2,z+c),.28,cane)
    for a in np.linspace(-8,8,7):bar(site,(x+a,14.7,z-6.4),(x+a,14.7,z+6.4),.22,'d8bd7f')
    sheet(site,[(x-8.6,15,z-6.6),(x+8.6,15,z-6.6),(x+8.6,15,z+6.6),(x-8.6,15,z+6.6)],.12,'cfd5cf')
    for q in ((x-3.4,z-2.6,9,2.4),(x+.2,z+.4,2.2,3.8),(x+4.6,z+3,5.4,2.4)):s(*q,.9,2.7,'cf8455');s(q[0],q[1],q[2]+.2,q[3]+.2,3.6,.3,'dba27c')


# ---------------------------------------------------------------- Auditorium

def auditorium_fins(site,b):
    """Tall folded fins on the C Block side and the plain corner with its BLOCK-A plate."""
    W,D,H=site[2],site[3],site[5];put=wall(site,b,'+x')
    put(0,.7,D+1,1.6,.95,4,KERB)
    zs=np.linspace(-D/2+17,D/2-2,9)
    for z in zs:
        q=[(W/2+.2,z+2.6),(W/2+.2,z-2.6),(W/2+3.8,z-2.6)]
        lo=[(x,5,c) for x,c in q];hi=[(x,H-1,c) for x,c in q]
        flat(site,[lo[0],lo[2],hi[2],hi[0]],'eadcb2');flat(site,[lo[1],lo[2],hi[2],hi[1]],'a99c76');flat(site,hi,'efe3bd')
    put(1.5+8,1.9,D-17,3.8,H-1.4,1.6,CREAM)
    front=wall(site,b,'-z');u=W/2-5.5
    front(u,.4,10,.8,3,H-3,CREAM);front(u,1.9,6.4,.3,18,1.7,GREEN)
    words(site,'BLOCK-A',u,18.9,D/2+2.15,-1,4.8,1.05,'ffe94a')
    # Row of large clipped bushes in a green kerb.
    s=solid(site);z=-D/2-7
    s(14,z,53,11,.6,.4,'8f9a5c',3);s(14,z-5.9,55,1,.6,2,KERB)
    for x in (-13,41):s(x,z,1,11.6,.6,2,KERB)
    for i in range(6):
        u,v=local(site,-7+i*8.4,z)
        P.core(u,v,3.5,1,2.2);P.core(u,v,4.2,3.2,2.6);P.core(u,v,3.6,5.8,1.7)
        nature.blob([u,4,v],[4.2,3.5,4.2],'86a83c',nature.LEAVES,nature.seeded(u,v),5,12,.04)      # clipped round


# ---------------------------------------------------------------- Workshop road side

def apron(site):
    """Concrete in front of the first bays, and the round bush in its kerb at the gate corner."""
    D=site[3]/2
    P.surface([local(site,*q) for q in ((-172,D+1),(-40,D+1),(-40,D+32),(-150,D+32),(-172,D+24))],.5,'b3b0a5',3)
    s=solid(site);s(-168,D+13,11,11,.6,2.4,KERB);s(-168,D+13,10,10,3,.2,'7b8a4c')
    u,v=local(site,-168,D+13);P.core(u,v,5,3.2,3.6);P.core(u,v,6.4,6.8,4.4)
    nature.shrub(u,v,3,6.4,8.6,('45643a','587a3f'),6)


def workshop_bay(site,b,i,x,span):
    """Bays 1-5 from the gate end on the F Block side."""
    put=wall(site,b,'+z');D=site[3]
    put(x,.3,span-2,.7,21.6,5,'7e2a2b')
    if i in (1,4):put(x,.4,span-4,.8,1,20.6,CREAM);return
    if i in (3,5):
        put(x,.7,span-4,1.3,1,20.8,DEEP)
        low=3 if i==3 else 14.4
        put(x,1.4,span-5.4,.3,low-2,21.4-low+1,'e9e9e4')
        for y in np.arange(low-1.5,20.6,1.25):put(x,1.58,span-5.4,.1,y,.18,'c2c5c2')
        put(x,1.9,span-5,1.8,19.9,1.9,'dcdcd6')
        if i==5:
            put(x,1.35,span-5.4,.2,1,13.4,'23282b')
            for t in np.linspace(-.5,.5,15):put(x+t*(span-5.6),1.75,.2,.25,1,13.4,'59636a')
            for y in (4,8,12):put(x,1.75,span-5.6,.2,y,.25,'59636a')
        return
    # Lean-to: low cream wall, wire mesh and a pink sheet roof.
    w=span-3
    put(x,.4,w,.8,1,17,'3a3534')
    put(x,7.6,w,.8,.95,4.2,CREAM)
    for e in (-1,1):put(x+e*(w/2-.4),4,.8,7.6,.95,4.2,CREAM)
    for t in np.linspace(-.5,.5,12):put(x+t*(w-.6),7.6,.16,.16,5,9.6,'6b3631')
    for y in (7.4,9.8,12.2,14.4):put(x,7.6,w,.16,y,.16,'6b3631')
    put(x+w*.22,8.1,4.6,.3,.95,13.4,'2b2f31')
    sheet(site,[(x-w/2-1,17.6,D/2),(x+w/2+1,17.6,D/2),(x+w/2+1,14.8,D/2+9.6),(x-w/2-1,14.8,D/2+9.6)],.3,'c67f80')


# ---------------------------------------------------------------- Library front

def library_end(site,b,p,bond):
    """Spiral stair to a white first-floor door, and the brick shaft beside it"""
    D,H=site[3],site[5];brown='6a3833'
    p(40,1.45,6.4,.3,25.6,14.2,'e9ebe8');p(40,1.65,5.2,.12,26.4,12.4,'f8f8f4')
    p(43,4,12,5.2,24.1,.6,brown)
    for t in np.linspace(37.2,48.8,10):p(t,6.5,.16,.16,24.7,5.4,brown)
    for t in np.linspace(1.6,6.5,4):p(37.2,t,.16,.16,24.7,5.4,brown)
    for y in (27.4,30):p(43,6.5,11.8,.22,y,.22,brown)
    cx,cz=47.5,D/2+8.2;u,v=local(site,cx,cz);disk(u,v,.45,.95,29,brown,8,1)
    n=15;R=3.7
    at=lambda k:np.pi*.5+k/n*np.pi*2.1
    for k in range(n):
        a,c=at(k),at(k+.92);y=2.2+k*(22.2/n)
        flat(site,[(cx,y,cz),(cx+R*np.cos(a),y,cz+R*np.sin(a)),(cx+R*np.cos(c),y,cz+R*np.sin(c))],brown)
        q=(cx+R*np.cos(a),y,cz+R*np.sin(a));bar(site,q,(q[0],y+5,q[2]),.09,brown)
        e=at(k+1);bar(site,(q[0],y+5,q[2]),(cx+R*np.cos(e),y+22.2/n+5,cz+R*np.sin(e)),.13,brown)
    # Projecting shaft, green base and dark coping.
    x,w=58,11
    b(x,D/2+2.6,w,5.2,1,27.4,'a4543a');bond(x-w/2,x+w/2,4.8,28.2,5.26,[176,92,66])
    b(x,D/2+2.7,w+.4,5.6,1,3.8,'19785a');b(x,D/2+2.7,w+1.2,6.2,28.4,1,'54332d')
    for u in (28.9,51.6):p(u,2.2,.7,.7,1,46,'eceff0')


# ---------------------------------------------------------------- Smaller places

def river_style(x):
    """Stone behind E Block and the pavilion, sheet metal behind the temple and C Block."""
    return 'plain' if x<450 else 'stone' if x<1040 else 'sheet'


def stone_panel(x,z,w,deg,style,rng):
    """One wall panel. The stones are drawn on the campus side only."""
    P.box(x,z,w+.3,2.6,0,11.6,'6f6a60',deg,1);P.box(x,z,w+.5,3.4,11.6,.8,'9a968b',deg,1)
    turn=P.axis(deg)
    inner=1 if (np.array([0,0,1.])@turn)@[759-x,0,512-z]>0 else -1
    pts,cols=[],[]
    for j in range(5):
        a=-w/2+rng.uniform(0,1.5)
        while a<w/2-1:
            r=rng.uniform(2.2,4);c=min(a+r,w/2);y=.9+j*2.15
            m=rng.uniform(.1,.35,4);tone=np.array([134,126,112])+rng.integers(-24,25)
            pts+=[(a+.15,y+m[0],0),(c-.15,y+m[1],0),(c-.15-m[2],y+2.05-m[0],0),(a+.15+m[3],y+2.05-m[1],0)];cols+=[tone]*4;a=c
    if pts:
        q=np.array(pts)+[0,0,inner*1.36];n=len(q)//4
        f=(4*np.arange(n)[:,None]+[0,1,2,0,2,3]).reshape(-1,3)
        P.push(q@turn+[x,0,z],f if inner>0 else f[:,::-1],np.array(cols),1)
    if style=='sheet':
        P.box(x,z,w+.3,.3,12.4,7,'8fa3a3',deg,1)
        for k in np.arange(-w/2,w/2,1.6):
            v=np.array([k,0,inner*.22])@turn;P.push((P.cube*[.5,7,.18])@turn+[x+v[0],15.9,z+v[2]],P.ct,'a9bbb9',1)


def generator(site):
    """Caged generator shelter across the back passage from C Block."""
    P.group('Generator shelter behind C Block')
    s,t=solid(site),trim(site);x,z=26,-site[3]/2-21;w,d=34,9
    s(x,z,w,d,.95,4.2,CREAM);t(x,z,w-1.5,d-1.5,5.1,.1,'4b4b48')
    s(x-4,z,15,5,5.2,5,'5d6466');s(x+8,z,5,4,5.2,7.4,'7d8587')
    for a in np.linspace(-w/2,w/2,5):
        for c in (-d/2,d/2):s(x+a,z+c,.6,.6,5.1,10,'7a3a36')
    for a in np.arange(-w/2,w/2,1.5):t(x+a,z+d/2,.09,.09,5.1,10,'6d4a46')
    for y in np.arange(6.4,15,1.5):t(x,z+d/2,w,.09,y,.09,'6d4a46')
    sheet(site,[(x-w/2-1,17,z-d/2-1),(x+w/2+1,17,z-d/2-1),(x+w/2+1,15.2,z+d/2+2),(x-w/2-1,15.2,z+d/2+2)],.35,'6f8fa8')
