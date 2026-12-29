"""Garage and teacher canteen beside C Block, with the yard in front.

Roof, outline and yard follow the college's maps. Seen from the yard, x runs left to right: closed bay,
bus bay, canteen bay. Sizes are estimates.
"""
import numpy as np
from campus.buildings.photo_fronts import sheet, bar, words
from campus.core.primitives import surface, line, box, disk, local
from campus.buildings.map_fronts import wall
from campus.buildings.makerspace import grille

DOOR=(1,33.8,9,'Teacher canteen entrance')     # wall side, x, width, name
CREAM,BASE,STEEL,DARK,ROOF='f3e6c0','7d93a5','93a3ae','3b4042','6f9cc4'
PILLARS=(-41.2,-13.7,13.7,41.2)


def shell(site,b):
    """Hollow hall, so the bus can be seen inside. It stays closed to the walk."""
    W,D,H=site[2],site[3],site[5];put=wall(site,b,'+z');rise=6
    b(0,0,W,D,3.04,.12,'9b9c97')
    b(0,-D/2+.6,W,1.2,3,H+rise-3.4,'c3c7c6');b(0,-D/2+1.4,W-2,.4,3.2,H+rise-4,DARK)
    n=8
    for s,tint in ((-1,CREAM),(1,'b9c4cc')):
        b(s*(W/2-1.1),0,.4,D-2,3.2,H-3.4,DARK)
        for k in range(n):
            z=-D/2+D*(k+.5)/n;b(s*(W/2-.5),z,1,D/n,3,H-3+rise*(1-(k+1)/n),tint)
    for x in PILLARS:
        put(x,-1.2,4.6,3.6,.95,H-1.2,CREAM);put(x,-1.1,4.9,3.9,.95,6.6,BASE)
    put(0,-1,W,1.6,H-2.2,2,'59646b')
    # Blue sheet roof falling to the yard.
    at=lambda z:H+rise*(D/2-z)/D
    z0,z1=-D/2-1.5,D/2+6
    sheet(site,[(-W/2-1.5,at(z0),z0),(W/2+1.5,at(z0),z0),(W/2+1.5,at(z1),z1),(-W/2-1.5,at(z1),z1)],.5,ROOF)
    for x in np.arange(-W/2-1,W/2+1.5,2.6):bar(site,(x,at(z0)+.6,z0),(x,at(z1)+.6,z1),.2,'8db4d6')
    bar(site,(-W/2-1.5,at(z1),z1),(W/2+1.5,at(z1),z1),.45,'4f7fa8')
    # Flat red fascia across the two garage bays.
    l,r=-W/2-1.6,PILLARS[2]+2.3
    put((l+r)/2,6.6,r-l,.7,22.4,4.6,'b8302f');put((l+r)/2,6.7,r-l+.4,1,26.9,.5,'8f2a2c')
    for t in (-.9,.9):put(-13.7+t*1.4,7.05,1.5,.12,23.8,1.6,'f2efe6')
    bays(site,b,put);bus(b,D/2-7)


def bays(site,b,put):
    D,H=site[3],site[5];top=H-2.4;front=D/2-1
    l,r=PILLARS[0]+2.4,PILLARS[1]-2.4
    grille(site,l,r,front,3.1,top,1.55,STEEL)
    put((l+r)/2,-1,.6,.5,3.1,top-3.1,STEEL)
    # Middle bay: both leaves folded back against the pillars.
    l,r=PILLARS[1]+2.4,PILLARS[2]-2.4
    for p,q in ((l,l+2.2),(r-2.2,r)):grille(site,p,q,front,3.1,top,.45,STEEL)
    # Teacher canteen: sign, half-open grille and a plain wall behind it.
    l,r=PILLARS[2]+2.4,PILLARS[3]-2.4;c=(l+r)/2
    grille(site,l,DOOR[1]-DOOR[2]/2,front,3.1,17.6,1.3,STEEL)
    b(c,D/2-8.4,r-l+3,.5,3,top-3,'d9c78d')
    for x,s in ((l-1.6,1),(r+1.6,-1)):b(x,D/2-4.4,.4,7.6,3,top-3,'d9c78d')
    put(c,.6,r-l+1.6,.5,17.8,5.6,'2f9a49')
    words(site,'THAPATHALI CAMPUS',c,21.9,D/2+.95,1,13,1.25,'fff04a')
    words(site,'TEACHER & STAFF CANTEEN',c,19.5,D/2+.95,1,19.6,1.75,'fff04a')
    # Paving, one blue table and green chairs, kept clear of the opening.
    b(c,D/2+6.5,r-l+5,11,.9,.7,'a59d92',3)
    x,z=c-7,D/2+7
    b(x,z,9,3.6,5.9,.35,'2f86c8')
    for u in (-3.9,3.9):
        for v in (-1.3,1.3):b(x+u,z+v,.3,.3,1.6,4.3,'3a6f9c')
    for u,s in ((-2.4,1),(2.4,1),(-2.4,-1),(2.4,-1)):
        v=z+s*3.7;b(x+u,v,2.2,2,3.9,.3,'2f9a55');b(x+u,v+s*1,2.2,.25,4.6,2.3,'2f9a55')
        for p in (-.9,.9):
            for q in (-.8,.8):b(x+u+p,v+q,.2,.2,1.6,2.3,'2a6b45')


def bus(b,front):
    """Cream campus bus with maroon and orange stripes. No number plate is drawn."""
    w,d=13.6,46;z=front-d/2
    b(0,z,w,d,4.8,14.6,'f1ead6');b(0,z,w-1,d-1,19.4,.6,'e2dac4')
    for y,h,t in ((8.6,1.2,'7c2432'),(9.8,.7,'e08a2c')):b(0,z,w+.2,d+.2,y,h,t)
    b(0,front+.1,w-2,.3,11.6,5.6,'33454f');b(0,front+.3,.3,.2,11.6,5.6,'f1ead6')
    b(0,z,w+.15,d-6,12,4.4,'33454f')
    for t in np.linspace(-.42,.42,8):b(0,z+t*d,w+.3,.6,12,4.4,'f1ead6')
    b(0,front+.3,w,.5,5,1.1,'5a5f61')
    for s in (-1,1):
        b(s*5.3,front+.25,1.6,.4,6.6,1.1,'b9402f')
        for t in (-.34,.3):b(s*(w/2-1),z+t*d,2,5.4,3.2,5,'25292b')


def yard():
    """Asphalt up to the garage, following the plan. It stops short of the road's centre line."""
    surface([(1199,324),(1204,321.5),(1277,364),(1275,390),(1266,412),(1221,412),(1234,371),(1207,331)],.57,'777f7c',3)
    line([(1207,328),(1271,365.5)],.54,.6,'f1cf83',.03,3)


def fitting(site):
    """Boxes in a building's own directions, but solid to the walk: (x, z, w, d, y, h, tint)."""
    def put(x,z,w,d,y,h,tint):
        u,v=local(site,x,z);box(u,v,w,d,y,h,tint,site[4],1)
    return put


def tap(put,x,z,y,dx):
    put(x,z,.35,.35,y,1.5,'9aa8ad');put(x+dx*.6,z,1.4,.35,y+1.3,.35,'c9d1d4');put(x+dx*1.15,z,.3,.3,y+.9,.45,'c9d1d4')


def wash(site):
    """Wash basin, drinking water and a chest-high counter in the covered passage. Fittings are illustrative."""
    put=fitting(site);x=site[2]/2+1.5;z0=site[3]/2
    put(x,z0-6.4,2.6,11,.95,5.1,CREAM);put(x,z0-6.4,2.8,11.4,6.05,.35,'8f9698')
    put(x-1.3,z0-6.4,.25,11,6.4,5.2,'dfe7e8')
    for y in (8.1,9.8):put(x-1.15,z0-6.4,.1,11,y,.1,'aebabd')
    # Basin at the yard end: rim and dark bowl, one tap.
    put(x+.1,z0-3.9,2.4,4.6,6.4,.55,'f7f8f6');put(x+.2,z0-3.9,1.7,3.5,6.95,.06,'9fb0b5')
    tap(put,x-1,z0-3.9,6.9,1)
    # Steel drinking-water tank with two taps above a drip tray.
    put(x-.4,z0-9.1,1.5,4.6,8,3.7,'b9c3c8');put(x-.4,z0-9.1,1.7,4.8,11.7,.3,'98a4aa')
    for t in (-1.3,1.3):put(x+.5,z0-9.1+t,.6,.35,8.5,.35,'5f6b70');put(x+.75,z0-9.1+t,.3,.3,8.1,.4,'5f6b70')
    put(x+.4,z0-9.1,1.7,4.4,6.4,.3,'7e8a8f')


def water_point(arch):
    """Roofed stand at Architecture's corner: pale back, grey counter, curved cover."""
    put=fitting(arch);x,z=arch[2]/2+3.5,-arch[3]/2-3.5
    put(x-1.8,z,.6,8,.6,12.4,'eceae0')
    for t in (-3.5,3.5):put(x+.2,z+t,3.4,1,.6,4.6,'8b8f8c')
    put(x+.3,z,3.8,8.2,5.2,1.3,'8b8f8c');put(x+.4,z,2.6,6.6,6.5,.06,'5f6664')
    for t in (-1.7,1.7):tap(put,x-1.4,z+t,7.6,1)
    # Shallow curved cover, higher in the middle.
    n=6
    for k in range(n):
        a=(k+.5)/n*2-1;put(x+.6,z+a*6.5,6.5,13/n+.05,13+1.5*(1-a*a),.4,'dedbc8')


def wall_taps(civil):
    """Row of taps over a grey trough on B Block's end wall"""
    put=fitting(civil);x,z=civil[2]/2,-civil[3]/2+3.1
    put(x+.5,z,.3,5.6,5.6,5,'dfe3e0')
    for y in (7.2,8.9):put(x+.68,z,.06,5.6,y,.08,'b4bdbc')
    for t in (-1.8,0,1.8):tap(put,x+.8,z+t,7.4,1)
    # Trough: solid block, raised rim, dark hollow in front.
    put(x+1.8,z,2.8,5.6,.95,3.6,'8c918f')
    for s in (-1,1):put(x+1.8,z+s*2.6,2.8,.4,4.55,.6,'9aa09d')
    put(x+3,z,.4,5.6,4.55,.6,'9aa09d');put(x+1.7,z,2.2,4.8,4.55,.06,'5b6362')
    put(x+3.24,z,.1,3.4,1.6,2,'3b4140')


def tank_water(d):
    """Tank on a steel stand past the second ramp, with a water unit and basin facing the ramp."""
    at=fitting(d);x,z=d[2]/2-14,d[3]/2+8
    put=lambda a,o,w,t,y,h,tint:at(x-o,z+a,t,w,y,h,tint)      # a along the front, o out toward the ramp
    u,v=local(d,x+.6,z);disk(u,v,3.3,12.6,7.6,'23282a',12,1,.94)
    put(0,-.6,7.4,7.4,12,.6,'3c4448')
    for a in (-3.4,3.4):
        for o in (-4,2.8):put(a,o,.45,.45,.6,11.4,'3c4448')
    put(0,-.6,7.2,7.2,.6,.4,'9b9c97')
    put(-1.7,1.4,3.6,.35,5.6,6,'1f7a57')                      # green backing
    put(1.7,1.5,2.6,1.4,6,5.6,'a9bcc6');put(1.7,2.25,2.2,.1,6.3,2.2,'2f8fd0')   # water unit, blue notice
    for a in (1.1,2.3):put(a,2.5,.3,.6,9,.35,'5f6b70')
    put(0,2.6,6.6,3.4,1,4.3,'2a6b52');put(0,2.6,6.8,3.6,5.3,.3,'8f9698')
    put(-1.7,2.8,2.8,2.4,5.6,.5,'f0f2f0');put(-1.7,2.8,2,1.7,6.1,.06,'9fb0b5')
    tap(at,x-1.7,z-1.7,6.2,-1)
    put(-4.6,2.2,2.2,2.6,.6,3.6,'7d8688')                     # grey bin or tank beside it
