"""Building fronts drawn from the maintainer's photos and video. Every size is an estimate.

No photograph, person or decoration from the photos enters the model.
"""
import numpy as np
from campus.core import nature
from campus.core.primitives import push, local, disk, box, group, label, core
from campus.core.lettering import text_mesh

RED='9b3b30'
GREEN='0b8f4d'
BASE='1c6b45'
FACES=[f for q in ([0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]) for f in ([q[0],q[1],q[2]],[q[0],q[2],q[3]])]


def world(site,points):
    return [(u,y,v) for x,y,z in points for u,v in [local(site,x,z)]]


def sheet(site,corners,thick,tint):
    """Thin sloping panel. Corners are (x, y, z) in building coordinates, listed around the edge."""
    a,b,c=np.array(corners[:3],float)
    if np.cross(b-a,c-a)[1]<0:corners=corners[::-1]
    push(world(site,[(x,y+t,z) for t in (0,thick) for x,y,z in corners]),FACES,tint,1)


def bar(site,p,q,r,tint):
    """Straight square bar between two points, for struts, handrails and grilles."""
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.linalg.norm(q-p)
    u=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]);u*=r/np.linalg.norm(u);w=np.cross(d,u)
    push(world(site,[e+k for e in (p,q) for k in (u+w,u-w,-u-w,w-u)]),FACES,tint,1)


def words(site,text,x,y,out,s,w,h,tint):
    xy,tri=text_mesh(text,0,0,w,h,'sans')
    push(world(site,[(x+a*s,y+c,s*out) for a,c in xy]),tri,tint,1)


def facer(site,b):
    D=site[3]
    def face(s,x,out,w,depth,y,h,tint):b(x,s*(D/2+out),w,depth,y,h,tint)
    return face


def bush(site,x,z,r):
    u,v=local(site,x,z)
    core(u,v,.6,.9,3.4);core(u,v,r*.6,3.4,r*.5);core(u,v,r*.96,3.4+r*.5,r*.9)
    nature.tube([(u,.9,v),(u,4.6,v)],[.5,.35],'634528',nature.BARK)
    nature.shrub(u,v,3.2,r*1.02,r*1.75,('4d6d38','718f3a','5f7f3a'),5)


def d_block(site,b,doors,bays):
    """D Block: one storey under a gable roof, with a yellow band."""
    X,Z,W,D,_,H=site;face=facer(site,b);span=(W-6)/bays;band=19.4
    at=lambda i:-W/2+3+span*(i+.5)
    pale='ddd9e6'
    def casement(s,x,y,w,h):
        face(s,x,.35,w+.9,.9,y-.45,h+.9,pale)
        face(s,x,.78,w,.2,y,h,'33474f')
        for t in range(1,8):face(s,x+w*(t/8-.5),.92,.1,.1,y,h,'5c6d72')
        for t in (-.19,.19):face(s,x+w*t,1.05,.6,.35,y,h,pale)
        for t in (.27,.75):face(s,x,1.05,w,.35,y+h*t,.55,pale)
        for t in (-.35,.35):face(s,x+w*t,1.05,.5,.35,y+h*.27,h*.5,pale)
        face(s,x,1,w+1.5,1.7,y-.9,.5,'cfc9d6')
    def vent(s,x):
        face(s,x,.3,5,.8,22.6,4.4,'8b9296');face(s,x,.72,4.2,.12,23,3.6,'2c363b')
        for t in (-1,0,1):face(s,x+t*1.4,.82,.16,.1,23,3.6,'6c767b')
    for s in (-1,1):
        cuts=sorted(at(i) for t,i in doors if t==s);left=-W/2-.4
        for x in cuts+[None]:
            right=W/2+.4 if x is None else x-span*.355
            face(s,(left+right)/2,.3,right-left,1.1,3,3.2,'f3ecdc')     # cream down to a low green base
            face(s,(left+right)/2,.5,right-left,1.3,.95,2.3,BASE)
            left=right if x is None else x+span*.355
        for y in (band,band+1.5):face(s,0,.5,W+1,.8,y,.7,RED)
        for i in range(bays):
            x=at(i)
            vent(s,x)
            if (s,i) in doors or (s,i)==(1,bays-1):continue      # drinking water stands in the last lane bay
            casement(s,x,8,span*.6,10)
            if s==-1:
                # Rear grilles facing the car park
                for t in np.linspace(-.29,.29,11):
                    face(s,x+t*span,1.34,.12,.16,8,10,'b7c8c7')
                for h in range(9,18):
                    face(s,x,1.36,span*.60,.16,h,.12,'bed0cc')
            for t in (-1,1):face(s,x+t*span*.355,.7,1.5,1.5,1.2,band-1.2,RED)
    # Lane side: laboratory sign between bays 5 and 6, block plate below, message board to the right.
    x=-W/2+3+span*5;sx=lambda px:x+px
    face(1,x,.9,15,.5,21.4,6.4,GREEN)
    words(site,'COMPUTING AND DIGITAL',sx(1.6),26.1,D/2+1.25,1,10.6,1.35,'ffe94a')
    words(site,'SYSTEMS LABORATORY',sx(1.6),24.3,D/2+1.25,1,10.6,1.35,'ffe94a')
    words(site,'DEPARTMENT OF ELECTRONICS AND COMPUTER ENGINEERING',sx(.6),22.5,D/2+1.25,1,12.6,.6,'ffffff')
    star=[(sx(-5.7)+(1.5 if k%2 else .85)*np.sin(k*np.pi/6),25.1+(1.5 if k%2 else .85)*np.cos(k*np.pi/6),D/2+1.25) for k in range(12)]
    push(world(site,star+[(sx(-5.7),25.1,D/2+1.25)]),[[12,(k+1)%12,k] for k in range(12)]+[[12,k,(k+1)%12] for k in range(12)],'e8e2f4',1)
    face(1,x,.7,5.4,.3,16.7,1.7,GREEN);words(site,'BLOCK-D',x,17.55,D/2+.95,1,4.6,1,'ffe94a')
    x=-W/2+3+span*6
    face(1,x,1.2,11,1.6,21.6,4.2,'2b2422')
    for k in range(4):face(1,x-(.8 if k%2 else 0),2.03,8.4-(k%2)*1.6,.08,22.2+k*.85,.36,'d63a35')
    for t,i in doors:
        x=at(i);z=t*D/2
        sheet(site,[(x-9.6,20.2,z),(x+9.6,20.2,z),(x+9.6,18.7,z+t*9),(x-9.6,18.7,z+t*9)],.35,'9aa0a1')
        for k in np.arange(-9,9.5,1.5):bar(site,(x+k,20.6,z+t*.2),(x+k,19.1,z+t*9),.16,'b7bcbc')
        for e in (-1,1):bar(site,(x+e*9,9,z+t*.8),(x+e*9,18.6,z+t*8.4),.28,'59666b')
        # Folding grille pushed to one side, then the green ramp.
        for k in range(6):bar(site,(x+span*.31-k*.55,3.1,z-t*1.2),(x+span*.31-k*.55,17,z-t*1.2),.13,'a8b2b8')
        for k in range(9):b(x,z+t*(4.4+k*2),span*.8,2.05,.9,2.05-k*.2,'25a24f',3)
    for i,o in ((1.1,17),(4.6,15),(5.7,17),(6.55,15)):bush(site,-W/2+3+span*i,D/2+o,4.4 if i>2 else 3.6)
    b(0,D/2+3.4,W,.9,.8,.5,'8f8f86',3)
    # End walls. The one facing the gate has a wide grilled window and a small vent in the gable.
    for e in (-1,1):
        for y in (band,band+1.5):b(e*(W/2+.5),0,.8,D+1,y,.7,RED)
        b(e*(W/2+.3),0,1.1,D+.8,3,3.2,'f3ecdc');b(e*(W/2+.5),0,1.3,D+1.6,.95,2.3,BASE)
        for z in (52,17,-17,-52):
            b(e*(W/2+.35),z,.9,19,7.5,11,pale);b(e*(W/2+.8),z,.2,18,8,10,'33474f')
            for t in np.linspace(-9,9,13):b(e*(W/2+.95),z+t,.12,.14,8,10,'7d8b90')
            for t in (-5,0,5):b(e*(W/2+1.05),z+t,.3,.6,8,10,pale)
            b(e*(W/2+1.05),z,.3,18,15.6,.5,pale)
            for t in (-1,1):b(e*(W/2+.7),z+t*11,1.5,1.7,1.2,band-1.2,RED)
        for z in (-34,0,34):
            b(e*(W/2+.3),z,.8,4.6,25,4.6,'8b9296');b(e*(W/2+.75),z,.12,3.8,25.4,3.8,'2c363b')


def c_block(site,b):
    """C Block, Administration: brick front, balcony, folded roof and outside stair."""
    X,Z,W,D,_,H=site;face=facer(site,b);wood='4a2d26';cream='f4e6bf'
    n=9;span=(W-6)/n;at=lambda i:-W/2+3+span*(i+.5);deck=19
    def window(s,x,y,w,h):
        face(s,x,.3,w+1,.9,y-.5,h+1,wood);face(s,x,.78,w,.15,y,h,'35474e')
        for t in (-.17,.17):face(s,x+w*t,.95,.5,.25,y,h,wood)
        face(s,x,.95,w,.25,y+h*.7,.45,wood)
    def door(s,x,y,h):
        face(s,x,.3,7,.9,y,h+.6,wood);face(s,x,.8,5.4,.15,y,h,'1f2526')
    for i in range(n):
        x=at(i)
        if i==0:
            face(1,x,.4,10,.8,6,9,wood);face(1,x,.85,8.8,.12,6.6,7.8,'b9b8ad')
        elif i in (2,4,7):
            door(1,x,3,12)
            if i==2:
                for t in (-1,1):face(1,x+t*6,.4,3.4,.5,6,8.6,'8d1d3c')
        else:window(1,x,6.6,10.4,8)
        window(-1,x,6.6,9,7.4)
        window(-1,x,deck+5,9,8)
    # Upper wall behind the balcony is red with dark windows.
    face(1,0,.2,W+.4,.5,deck+1,H-deck-1,'a5473b')
    for i in range(n):
        if i%3==1:door(1,at(i),deck+1.3,12)
        else:window(1,at(i),deck+5,10,8)
    # Arcade and balcony. Brown steel posts.
    b(0,D/2+4.8,W+1,9.6,.95,1.35,'b4b5af',3)
    b(0,D/2+5,W+2,10,deck-1,1.6,'efe2be')
    b(0,D/2+9.8,W+2,1.1,deck-2.2,6,cream)
    for x in np.linspace(-W/2+2,W/2-2,8):b(x,D/2+8.4,1.3,1.3,1,deck-2,wood)
    for x in np.linspace(-W/2,W/2,19):b(x,D/2+9.8,.35,.35,deck+3.8,4.6,'a9b0b2')
    for y in (1.5,3,4.5):b(0,D/2+9.8,W+1,.3,deck+3.8+y,.3,'a9b0b2')
    for x in (20,40,60):
        b(x,D/2+8.4,15,2.6,1,4,'1d7a50');b(x,D/2+8.4,14.4,2.4,5,1.3,'6f9150')
    # Recorded sign, on the balcony front.
    x=-6;face(1,x,10.6,26,.5,deck-1.9,5.6,GREEN)
    words(site,'THAPATHALI CAMPUS',x,deck+2.85,D/2+10.95,1,11,.9,'ffffff')
    words(site,'ADMINISTRATION',x,deck+1.2,D/2+10.95,1,23,2,'ffe94a')
    words(site,'BLOCK-C',x,deck-.9,D/2+10.95,1,8,1.1,'ffffff')
    # Folded roof: six ridges running front to back, reaching over the balcony.
    m=6;f=(W+4)/m;z0,z1=-D/2-4,D/2+14
    for i in range(m):
        l=-W/2-2+i*f;c=l+f/2;r=l+f
        for a,ya,q,yq in ((l,H+.2,c,H+8),(c,H+8,r,H+.2)):
            sheet(site,[(a,ya,z0),(a,ya,z1),(q,yq,z1),(q,yq,z0)],.18,'e9e7df')
            sheet(site,[(a,ya+.2,z0-.4),(a,ya+.2,z1+.6),(q,yq+.2,z1+.6),(q,yq+.2,z0-.4)],.5,'87949c')
        for z in (D/2,-D/2):
            push(world(site,[(l+.6,H-.2,z),(r-.6,H-.2,z),(c,H+7.6,z)]),[[0,1,2],[0,2,1]],'a5473b',1)
        bar(site,(c,H-3,D/2+.5),(c,H+7.2,z1-1),.45,'8c3d33')
    # Outside stair at the shrine end: up from the front, turn, then back up to the balcony.
    l=-W/2;rail=lambda p,q:[bar(site,(p[0],p[1]+k,p[2]),(q[0],q[1]+k,q[2]),.22,wood) for k in (2.4,4.8)]
    for k in range(10):
        b(l-11,18-k*2.8,7,2.9,1,1+k*.95,'cdbf9a')
        b(l-3.7,-7+k*2.8,6.6,2.9,10.6+k*.95,1.2,'cdbf9a')
    b(l-7.4,-13.5,14.4,8,1,9.8,cream)
    b(l-3.7,D/2+1,7,18,deck-1,1.6,'efe2be')
    b(l-3.7,D/2+9.8,7,1.1,deck-2.2,6,cream)
    b(l-7,20,1.4,5,1,deck+3,cream)
    rail((l-14.4,2.5,19),(l-14.4,11,-9));rail((l-7.2,11.5,-7),(l-7.2,20.5,19))
    rail((l-14.4,11,-9),(l-14.4,11,-17));b(l-22,-4,1.4,12,1,8,cream)
    sheet(site,[(l+1,H-2,-D/2-2),(l+1,H-2,D/2+4),(l-15,H-6,D/2+4),(l-15,H-6,-D/2-2)],.5,'59656c')
    for z in (-16,20):bar(site,(l-14,1,z),(l-14,H-5.6,z),.4,wood)
    for z,y in ((-18,24),(-6,24),(-19,7)):
        b(l-.35,z,.9,9,y-.5,8.4,wood);b(l-.85,z,.15,7.8,y,7.4,'35474e')
    for y in (6.6,24):
        for z in (-14,10):b(W/2+.35,z,.9,12,y-.5,8.4,wood);b(W/2+.85,z,.15,10.8,y,7.4,'35474e')


def canteen_annex(site,b):
    """Yellow building with a blue porch roof."""
    X,Z,W,D,_,H=site;face=facer(site,b)
    face(-1,-14,.4,11,.8,3,11.5,'3b2c26')
    for k in range(5):face(-1,-18+k*2,.9,.2,.2,3,11.5,'5d473d')
    face(-1,10,.4,9,.8,7,6.5,'3b2c26');face(-1,10,.85,7.6,.12,7.6,5.3,'35474e')
    sheet(site,[(-W/2-2,H-1,-D/2-9),(W/2+2,H-1,-D/2-9),(W/2+2,H+3,D/2+1),(-W/2-2,H+3,D/2+1)],.5,'4d86bb')
    b(0,D/2-.6,W,1.2,H,3,'ead08c')
    for x in np.arange(-W/2-1.5,W/2+2,2.6):bar(site,(x,H-.4,-D/2-9),(x,H+3.6,D/2+1),.2,'76a5cf')
    for x in (-W/2+1,W/2-1):b(x,-D/2-8,1,1,1,H-2,'5b4038')
    b(0,-D/2-5,W,9,.95,1.5,'b9b2a3',3)


def shrine():
    """Saraswati Temple. Offerings and festival decorations are left out."""
    site=(1003,198,17,15,14,0);W,D=site[2:4]
    group('Saraswati Temple · approximate')
    label('Saraswati Temple',1003,198,30)
    def b(x,z,w,d,y,h,c,k=1):
        u,v=local(site,x,z);box(u,v,w,d,y,h,c,site[4],k)
    wall='f3e6c8';blue='2f86c9'
    b(0,2,W+9,D+9,.9,1,'b4584a',3);b(0,1,W+4,D+5,1.9,1.1,'d9cbb2',3)
    for x in (-1,1):
        for z in (-1,1):b(x*(W/2-1.4),z*(D/2-1.4),2.8,2.8,3,14.6,wall)
    b(0,-D/2+.6,W-3,1,3,14.6,wall)
    b(0,0,W-3,D-3,15.6,2,wall)
    # Low tiled walls on both sides, open above
    for s in (-1,1):b(s*(W/2-1),0,.9,D-5.4,3,4.7,'d2bd97');b(s*(W/2-1),0,1.3,D-5.4,7.7,.3,'a98f78')
    # Blue frame of the front gate. temple.py draws the curved bars and the room behind.
    for x in (-5.6,-4,4,5.6):b(x,D/2-1,.36,.36,3,12.4,blue)
    for y in (3,13.2,15.1):b(0,D/2-1,W-5.4,.5,y,.5,blue)
    for x in np.arange(-3.2,3.3,1.6):u,v=local(site,x,D/2-1);core(u,v,.8,3,12)       # closed: the gate stops a walker
    for x in (-1,1):b(x*(W/2-1.4),D/2+.06,1.7,.12,9.4,2.6,'f6f1ea');b(x*(W/2-1.4),D/2+.14,1.1,.08,10,1.4,'c5433b')
    b(0,0,W+6,D+6,17.4,1.1,'f0e4cf');b(0,0,W+6.6,D+6.6,18.5,.6,'c04a45')
    r=[(sx*(W/2+2.6),19.1,sz*(D/2+2.6)) for sx,sz in ((-1,-1),(-1,1),(1,1),(1,-1))]
    t=[(sx*1.2,25.4,sz*1.2) for sx,sz in ((-1,-1),(-1,1),(1,1),(1,-1))]
    push(world(site,r+t),FACES,'ece6dc',1)
    u,v=local(site,0,0)
    disk(u,v,1.5,25.4,.7,'4d8fc4',8,1);disk(u,v,1,26.1,1.8,'d9a441',8,1,.25)
    for x in (-10.5,10.5):
        u,v=local(site,x,D/2+3);disk(u,v,1.1,1.9,1.8,'b9573a',8,1,1.25);disk(u,v,1.7,3.7,1.5,'7a4a4c',8,1,.5)
    group('Lawn sign beside the shrine · approximate')
    # Letters on a grass bank between a stone wall and dark tiles.
    site=(957,198,36,10,-11.7,0)
    def b(x,z,w,d,y,h,c,k=1):
        u,v=local(site,x,z);box(u,v,w,d,y,h,c,site[4],k)
    rng=np.random.default_rng(38)
    b(1,-5.6,44,1.6,0,10.5,'8c8579');b(1,-5.6,45,2.3,10.5,.7,'b5b0a4')
    for j in range(5):
        for k in range(15):
            tone=np.array([152,143,126])+rng.integers(-18,18)
            b(-19.4+k*2.9+(j%2)*1.2,-4.76,2.3,.12,.8+j*1.95,1.5,tone.astype('uint8'))
    b(0,4.6,36.6,.9,0,3.4,'4b5459')
    push(world(site,[(-18,3.2,4.2),(18,3.2,4.2),(18,8.4,-4.7),(-18,8.4,-4.7)]),[[0,1,2],[0,2,3]],'76a548',1)
    for e in (-18,18):push(world(site,[(e,0,4.2),(e,3.2,4.2),(e,8.4,-4.7),(e,0,-4.7)]),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],'7b7468',1)
    for text,t,w,h in (('THAPATHALI CAMPUS',.58,29,3),('ESTD 2023 B.S.',.24,15,1.9)):
        xy,tri=text_mesh(text,0,0,w,h,'sans')
        push(world(site,[(a,3.35+(t+c/10.3)*5.2,4.2-(t+c/10.3)*8.9) for a,c in xy]),tri,'fbfaf5',1)


def tennis():
    """Covered table tennis area: two tables, broad steps to sit on, and a small hut.

    Post rows, bench depth and roof height were scaled from the standard 0.76 m table
    height, using the unverified 0.16 m per unit. The roof rises gently toward the boundary wall.
    """
    site=(449,583,66,46,-88,0)   # local x runs north, local z runs east
    W=site[2];yellow='ecd57f'
    group('Covered table tennis · approximate')
    label('Table tennis',449,583,31)
    def b(x,z,w,d,y,h,c,k=1):
        u,v=local(site,x,z);box(u,v,w,d,y,h,c,site[4],k)
    top=lambda z:21.3-z*.045
    b(0,4.5,W+8,31,.3,.9,'a8a79e',3);b(0,20.6,W+8,.9,.3,1.1,'6f706b',3)
    steel='6b2d2c'
    for x in np.linspace(-31,31,5):
        for z,y in ((19.3,1.2),(-10.3,1.2),(-21.2,8.4)):b(x,z,.8,.8,y,top(z)-y,steel)
        sheet(site,[(x-.3,top(22)-.7,22),(x+.3,top(22)-.7,22),(x+.3,top(-24)-.7,-24),(x-.3,top(-24)-.7,-24)],.7,steel)
    for z in np.linspace(-23,21,8):b(0,z,W+5,.45,top(z)-.35,.35,steel)
    sheet(site,[(-W/2-3,top(23),23),(W/2+3,top(23),23),(W/2+3,top(-25),-25),(-W/2-3,top(-25),-25)],.4,'9a9b99')
    for x in np.arange(-W/2-2.6,W/2+3,1.9):bar(site,(x,top(23)+.5,23),(x,top(-25)+.5,-25),.2,'b3b4b1')
    # Two broad yellow steps to sit on, then the back wall and its railing.
    for z,d,h in ((-14.6,6,3.6),(-20.2,5.4,7.2),(-23.6,1.6,10.6)):
        b(0,z,W+8,d,1.2,h-.3,yellow);b(0,z,W+8,d+.2,h+.9,.3,'bdb8a8')
    for x in np.linspace(-W/2-3,W/2+3,10):b(x,-23.6,1,.9,12,6.6,'c4bfb2')
    for y in (13,14.5,16,17.5):b(0,-23.6,W+7,.35,y,.4,'7d4a47')
    for x in (-15,15):
        z=3.2
        for t in (-7.6,0,7.6):
            b(x+t,z,1.5,8,1.2,2.9,yellow)
            for e in (-1,1):b(x+t,z+e*4.05,1.6,.25,1.2,2.9,'14784a')
        b(x,z,17.4,9.9,4.1,.8,'14784a');b(x,z,17,9.5,4.9,.1,'47685a')
        for t in (-1,0,1):b(x,z+t*4.6,17,.16 if t else .1,5,.04,'eef2ea')
        for t in (-1,1):b(x+t*8.4,z,.16,9.5,5,.04,'eef2ea')
        b(x,z,.12,11.2,5.05,.95,'9fb0b4')
        for t in (-1,1):b(x,z+t*5.5,.4,.4,4.4,1.8,'23292b')
    for x,c in ((28,'c22536'),(32,'2f9a49')):
        b(x,-9.2,2.6,2.6,2.6,4.6,c);b(x,-9.2,.4,2.9,1.2,6.4,'3b4042')
    # Cream hut east of the canopy, with the low yellow-edged slab beside it.
    site=(503,605,22,20,26.5,0)
    b(0,0,22,20,.8,15.6,'f1e3b6');b(0,0,22.4,20.4,.8,3,'8d8b78')
    sheet(site,[(-14,16.2,-13),(14,16.2,-13),(14,18.4,12),(-14,18.4,12)],.5,'3f3d3b')
    for x in (-8,0,8):b(x,-10.6,1.2,3,14.6,1.4,'33291f')
    b(4,-10.3,6.6,.5,1.6,12,'3b2523')
    for t in (-1.4,1.4):b(4+t,-10.65,2.2,.2,3,9.6,'533431')
    b(-16.5,3,10,15,.8,2,yellow,3);b(-16.5,3,9.2,14.2,2.8,.15,'b3afa2',3)
