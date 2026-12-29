"""Painted wall at the study shelter, redrawn by hand.

Order runs from the canteen end toward F Block. Shapes are simplified and no photo texture is used.
The original artwork belongs to its painters.
"""
import numpy as np
from campus.core import primitives as P


def draw(point_turn,origin,box):
    rng=np.random.default_rng(8269)
    def paint(pts,k,tint):
        q=np.array([[u,y,1.87+k*.05] for u,y in pts])@point_turn+origin
        P.push(q,P.tris([list(range(len(pts)))]),tint,3)
    def rect(u,y,w,h,k,tint):paint([(u-w/2,y),(u+w/2,y),(u+w/2,y+h),(u-w/2,y+h)],k,tint)
    def oval(u,y,a,b,k,tint,n=14,s=0,e=2*np.pi):paint([(u+a*np.cos(t),y+b*np.sin(t)) for t in (np.linspace(s,e,n) if e-s<6 else np.linspace(s,e,n+1)[:-1])],k,tint)
    def ridge(l,r,y,amp,k,tint,step=2.2,floor=2,snow=0):
        """Mountain layer drawn as narrow strips so every piece stays convex."""
        us=np.arange(l,r+.01,step);h=[y+amp*(np.sin(u*.55+k)+rng.uniform(-.5,.6)) for u in us]
        for a,b,p,q in zip(us,us[1:],h,h[1:]):
            paint([(a,floor),(b,floor),(b,q),(a,p)],k,tint)
            if snow:paint([(a,p-snow*rng.uniform(.4,1)),(b,q-snow*rng.uniform(.4,1)),(b,q),(a,p)],k+.5,'eef1ee')
    def beads(a,b,sag,k,n=16):
        for i in range(n):
            t=(i+.5)/n;u=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t-sag*4*t*(1-t)
            oval(u,y,abs(b[0]-a[0])/n*.42,.24,k,'8f3040' if i%3 else 'd9a83c',7)
    box(-25,1.73,120,.24,1,11.6,'d7dcd2');box(-25,1.94,120,.53,.9,1.1,'2f7350');box(-25,1.2,120.4,2.6,12.4,.5,'5f8f78')
    # White elephant on yellow, with a lotus and a leaf rosette.
    rect(-77.7,2,14.4,10.5,1,'d9bf5a')
    for i in range(7):
        a=np.pi*i/6;paint([(-81.8,2.6),(-81.8+1.2*np.cos(a-.25),2.6+1.4*np.sin(a-.25)),(-81.8+2.5*np.cos(a),2.6+3.3*np.sin(a)),(-81.8+1.2*np.cos(a+.25),2.6+1.4*np.sin(a+.25))],2,'2f6b45' if i%2 else '3d8a52')
    oval(-81.8,2.6,1.4,1.4,3,'c23f6b',9,0,np.pi);oval(-81.8,2.6,.7,.7,4,'e6a23a',8,0,np.pi)
    oval(-76.3,6,2.7,1.7,2,'f4f0e4');oval(-73.4,7,1.35,1.4,2,'f4f0e4')
    for u in (-78.2,-77,-75.3,-74.3):rect(u,2.6,.85,3,2,'f4f0e4');rect(u,3,.9,.3,3,'8a4a3a')
    for i in range(9):
        a=-1.9+i*.42;oval(-71.9+.95*np.cos(a),8.7+1.15*np.sin(a)*1.1,.36,.36,2,'f4f0e4',8)
    paint([(-78,6.2),(-75,6.2),(-75.3,7.8),(-77.7,7.8)],3,'2f7a55');rect(-76.5,6.1,3,.35,4,'c23f4b');oval(-73.7,7.1,.65,.8,3,'e3d9c4',9);oval(-72.9,7.3,.14,.14,4,'222222',6)
    for i in range(5):a=np.pi*(.15+.7*i/4);paint([(-77.4,8),(-77.4+.9*np.cos(a-.2),8+1*np.sin(a-.2)),(-77.4+1.6*np.cos(a),8+1.9*np.sin(a)),(-77.4+.9*np.cos(a+.2),8+1*np.sin(a+.2))],3,'e7a7b4')
    # White temple above its pool, then a green hill.
    rect(-60.5,2,19.8,1.5,1,'5d7f8e');rect(-60.3,3.3,16,.9,2,'b98446')
    for u in (-69,-52.4):oval(u,4.5,1.9,2.6,1,'5d8a45',10)
    rect(-60.6,4.1,13,2.7,3,'eef1f6');rect(-60.6,6.8,13.2,.3,4,'c8876f')
    for u in np.arange(-66,-55,1.15):rect(u,5.7,.65,.4,4,'4b5a68')
    rect(-56.9,4.1,.75,1.5,4,'2e3338');rect(-61.6,7.1,3.2,1.2,3,'dfe6ef');rect(-61.6,8.3,3.4,.2,4,'9fb4cc')
    for i in range(3):rect(-61.6,8.5+i*.45,1.1-i*.33,.45,4,'d59a2f')
    for u,c in ((-66.6,'c23f4b'),(-54.6,'8f3040')):rect(u,7,.1,1.6,3,'555555');paint([(u,8.6),(u+.9,8.2),(u,7.8)],4,c)
    for u,r in ((-49.6,2.4),(-47.3,1.9),(-45.6,1.3)):oval(u,2,2.6,r+1.4,1,'5fae45',11,0,np.pi)
    # Stone temple with tiers of arches.
    ridge(-39,-27.5,7.4,.8,1,'8fbcc0');ridge(-39,-27.5,5.6,.7,2,'4f8f98')
    for i,(w,h) in enumerate(((7,.5),(6.3,1.9),(5.2,1.6),(4,1.3))):
        y=2+[0,.5,2.4,4][i];rect(-41.2,y,w,h,3+i*.4,'8b8a84' if i%2 else '6d6d69')
        if i:
            for u in np.linspace(-w/2+.5,w/2-.5,7-i):rect(-41.2+u,y+.2,.45,h-.6,4.6,'33373a')
            rect(-41.2,y+h-.25,w+.4,.25,4.7,'b1afa6')
    paint([(-42.9,7.3),(-39.5,7.3),(-39.9,9),(-40.9,10.3),(-41.5,10.3),(-42.5,9)],5,'8b8a84')
    for y in (7.9,8.6,9.3):rect(-41.2,y,2.7-(y-7.9)*.9,.14,5.5,'5a5a57')
    rect(-41.2,10.3,.3,1.2,5,'d59a2f')
    beads((-38.4,7.2),(-33.6,6.6),1,5,10)
    # Tiered pagoda.
    for i in range(5):
        w=4.6-i*.75;y=2.3+i*1.5
        rect(-31.8,y,w*.55,1.2,4,'9a5a3a');paint([(-31.8-w/2,y+.9),(-31.8+w/2,y+.9),(-31.8+w*.3,y+1.65),(-31.8-w*.3,y+1.65)],5,'6b3a30' if i%2 else 'a5603f')
    rect(-31.8,9.8,.25,1.3,5,'d9a83c');rect(-31.8,2,5.4,.4,5,'7a4a36')
    # Carved archway around the living goddess portrait.
    rect(-21,2,13,10.2,1,'b8c9c2')
    for u in (-26.9,-14.8):rect(u,2,.95,7.6,6,'a8743c');rect(u,9.4,1.5,.5,7,'d9a552');rect(u,2,1.4,.5,7,'7a4a2c')
    paint([(-28,9.9),(-13.7,9.9),(-13.7,12.4),(-28,12.4)],2,'8a3a32')
    oval(-20.9,9.8,5.2,2.4,3,'c9dbd6',13,0,np.pi)
    oval(-20.9,8.3,4.6,3.6,4,'a83a38',18);oval(-20.9,8,3.9,2.8,4.5,'d58a3f',18);oval(-20.9,7.5,3.4,2.4,5,'a83a38',18)
    for r,q in ((4.2,3.2),(3.6,2.55)):
        for a in np.linspace(.25,2.9,9):oval(-20.9+r*np.cos(a),8.1+q*np.sin(a),.28,.28,6,'e9e3d6',7)
    for s in (-1,1):
        for y in (3.2,4.3,5.4,6.4):oval(-20.9+s*(3.1+.15*(y%2)),y,.9,.8,5,'7e2630',9)
    oval(-20.9,5.6,2.35,3,6,'e2b083',18);paint([(-22.9,2),(-18.9,2),(-19.7,3.4),(-22.1,3.4)],5.5,'b07a4a')
    paint([(-23.2,7),(-18.6,7),(-19,8.4),(-22.8,8.4)],7,'b03a48');paint([(-21.4,7.7),(-20.9,7),(-20.4,7.7),(-20.9,8.4)],8,'8fc3cf');oval(-20.9,7.7,.2,.28,9,'22272c',7)
    for s in (-1,1):
        u=-20.9+s*.98;paint([(u-.7,6.1),(u,5.85),(u+.7,6.1),(u,6.4)],7,'f4efe6');oval(u,6.1,.22,.24,8,'2c2320',8);paint([(u-.8,6.6),(u+.8,6.6),(u+.6,6.85),(u-.6,6.85)],7,'4a2f28')
    paint([(-21.2,4.9),(-20.6,4.9),(-20.8,6),(-21,6)],7,'c98f64');oval(-20.9,4.1,.75,.26,7,'7a2c33',9)
    # Blue mountains behind the stupa, the tall tower and the garland.
    for y,amp,k,c in ((8,.8,.5,'a9cdcb'),(6.7,.8,1,'73a9ab'),(5.4,.7,1.5,'3f7d86'),(3.9,.6,2,'285866')):ridge(-14,22,y,amp,k,c)
    for u in np.arange(-13,24,.8):paint([(u-.45,2),(u+.45,2),(u+.1,2+rng.uniform(.8,1.7))],3,str(rng.choice(['a8a878','8f9a62','c4bd95'])))
    oval(-6.3,2.8,3.9,3.6,4,'f5f1e6',15,0,np.pi);rect(-6.3,2.1,8.4,.8,5,'8a7a68');rect(-6.3,6.3,1.8,1.1,5,'d59a2f')
    for s in (-.4,.4):oval(-6.3+s,6.9,.24,.15,6,'2c3a55',7)
    for i in range(6):rect(-6.3,7.4+i*.4,1.4-i*.2,.32,5,'c98a2c' if i%2 else 'e2b04a')
    oval(-6.3,10,.4,.35,5,'d59a2f',8)
    for i,c in enumerate(('c23f6b','e0b83c','d98aa0','e9dcc8','b03a48')):oval(-9.6+i*1.5,2.5,.7,.6,6,c,9)
    beads((-4,4),(4.5,7),.4,6,13)
    paint([(4.3,2.6),(6.9,2.6),(6.2,9.7),(5.2,9.7)],5,'3f6b3a');paint([(5,2.6),(6.2,2.6),(5.9,10),(5.5,10)],6,'c98a3c')
    for y in np.arange(3.4,9.4,.9):rect(5.6,y,.5,.35,7,'7a3a2c')
    rect(5.6,2,2.6,1,6,'7a4a36');oval(5.6,10.1,.5,.45,6,'8f3040',9);rect(5.6,10.4,.12,1.1,6,'b03a48')
    beads((6.6,7.3),(18.6,6.7),-.6,6,18)
    paint([(10.8,2.2),(11.9,2.2),(10.4,5.6)],5,'5a5a57');oval(16.6,3.6,.8,1,5,'b5673c',9)
    # Red wooden rest house.
    ridge(18,35,5.6,.5,3,'2f5f3a',1.6);ridge(23,35,9,1,1,'59686e',1.3,5,1.6);ridge(18,35,3.6,.5,3.5,'437a42',1.6)
    rect(20.6,2.6,6.4,1.3,5,'8a4a30')
    for u in np.linspace(17.8,23.4,5):rect(u,3.8,.4,3,6,'5a2a24')
    rect(20.6,3.9,5.4,1.1,5,'d9a552');rect(20,5,1.6,1.7,5,'8a5a34')
    paint([(16.4,6.7),(24.8,6.7),(23.2,8.2),(18,8.2)],6,'a5383a');rect(20.6,8.2,5.4,.35,7,'5a2a24')
    # White hill monastery.
    for u,y,w,h in ((30,4.2,5.4,2),(30.6,6.2,3.4,1.1),(30.9,7.3,1.5,.6)):
        rect(u,y,w,h,5,'ece7da');rect(u,y+h,w+.4,.25,6,'5a3a30')
    for u in np.arange(27.9,32.5,.85):rect(u,4.7,.4,.7,6,'4a3a34')
