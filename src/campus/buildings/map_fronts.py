"""E Block, Architecture and B Block, drawn from the college's campus map and the maintainer's recordings.

The 2D plan gives the outlines and roof shapes, the 3D map the storeys. Every size is an estimate.
"""
import numpy as np
from campus.core import nature
from campus.core.primitives import push, local, disk, box, group, core
from campus.core.lettering import text_mesh
from campus.buildings.photo_fronts import sheet, bar, words, world, GREEN

BRICK='b0563f';PIER='96402f';WHITE='f3f0e8';GLASS='3b525b';WINE='9b3340';CREAM='f0e4bf'
SILL=10            # E Block's ground floor, up one flight from the lane
LANDING=(-10,20.5) # along the wall, in E Block coordinates
RAIL=10.6          # outer rail, measured out from the wall
TREADS,RUN=11,1.9


def wall(site,b,face):
    """Drawing function for one wall: '+z', '-z', '+x' or '-x'. u runs along the wall."""
    W,D=site[2:4];s=1 if face[0]=='+' else -1
    if face[1]=='z':return lambda u,out,w,depth,y,h,t:b(u,s*(D/2+out),w,depth,y,h,t)
    return lambda u,out,w,depth,y,h,t:b(s*(W/2+out),u,depth,w,y,h,t)


def end_words(site,text,z,y,out,e,w,h,tint):
    xy,tri=text_mesh(text,0,0,w,h,'sans')
    push(world(site,[(e*out,y+c,z-a*e) for a,c in xy]),tri,tint,1)


def window(put,u,y,w,h,frame=WHITE,n=2,transom=.68):
    put(u,.3,w+.7,.8,y-.35,h+.7,frame)
    put(u,.72,w,.2,y,h,GLASS)
    for t in range(1,n):put(u+w*(t/n-.5),.88,.35,.2,y,h,frame)
    if transom:put(u,.88,w,.2,y+h*transom,.4,frame)
    from campus.buildings.details import rim
    rim(put,u,y,w,h,frame)


def gable(site,x0,x1,z0,z1,y,rise,tint,wall_tint,over=2.5,along='x'):
    """Low two-sided roof with closed ends, ridge along x or z."""
    if along=='x':
        m=(z0+z1)/2
        for z,s in ((z0,-1),(z1,1)):
            drop=rise*over/abs(z-m)
            sheet(site,[(x0-over,y+rise,m),(x1+over,y+rise,m),(x1+over,y-drop,z+s*over),(x0-over,y-drop,z+s*over)],.8,tint)
        ends=[[(x,y,z0),(x,y,z1),(x,y+rise,m)] for x in (x0,x1)]
    else:
        m=(x0+x1)/2
        for x,s in ((x0,-1),(x1,1)):
            drop=rise*over/abs(x-m)
            sheet(site,[(m,y+rise,z0-over),(m,y+rise,z1+over),(x+s*over,y-drop,z1+over),(x+s*over,y-drop,z0-over)],.8,tint)
        ends=[[(x0,y,z),(x1,y,z),(m,y+rise,z)] for z in (z0,z1)]
    for e in ends:push(world(site,e),[[0,1,2],[0,2,1]],wall_tint,1)


def hip(site,x0,x1,z0,z1,y,rise,tint,over=2):
    x0-=over;x1+=over;z0-=over;z1+=over;k=min(x1-x0,z1-z0)/2
    if x1-x0>z1-z0:r=[(x0+k,(z0+z1)/2),(x1-k,(z0+z1)/2)]
    else:r=[((x0+x1)/2,z0+k),((x0+x1)/2,z1-k)]
    p=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),(r[0][0],y+rise,r[0][1]),(r[1][0],y+rise,r[1][1])]
    f=[[0,1,5],[0,5,4],[2,3,4],[2,4,5],[1,2,5],[3,0,4]] if x1-x0>z1-z0 else [[1,2,5],[1,5,4],[3,0,4],[3,4,5],[0,1,4],[2,3,5]]
    push(world(site,p),[g for q in f+[[0,1,2],[0,2,3]] for g in (q,q[::-1])],tint,1)


# E Block

def brick_block(site,b,levels,sides,doors=(),small=()):
    """sides maps a wall to the bay centres that carry windows, with the bay width."""
    X,Z,W,D,_,H=site;level=(H-SILL)/levels
    for face,(cells,span) in sides.items():
        put=wall(site,b,face);length=W if face[1]=='z' else D
        put(0,.5,length+2.7,1.7,.9,SILL-1,WHITE);put(0,.7,length+3.2,1.9,SILL-.5,1.1,'dedacf')
        put(0,.55,length+3,1.9,.9,3.4,'7d8784')      # grey-painted foot
        for u in cells:
            for t in (-.22,.22):put(u+t*span,1.4,span*.3,.2,3.8,3.9,'39403f')
        for j in range(levels):
            y=SILL+level*j
            if j<levels-1:put(0,1.1,length+4.6,3.2,y+level-1.4,1.7,WHITE)
            for i,u in enumerate(cells):
                if not j and (face,i) in doors:continue
                if not j and face in small:window(put,u,y+level*.36,span*.3,level*.42);continue
                for t in (-1,0,1):window(put,u+t*span*.285,y+level*.27,span*.225,level*.56)
        for u in sorted({round(v,3) for c in cells for v in (c-span/2,c+span/2)}):
            put(u,1.1,2.1,2.4,SILL,H-SILL+5,PIER)
        # Brick parapet, and the tiled sunshade below the top windows.
        put(0,.6,length+3.8,2.8,H-.6,6.4,BRICK);put(0,.6,length+4.2,3.2,H+5.8,.6,'d8cbb8')
        y=SILL+level*(levels-1);s=1 if face[0]=='+' else -1;half=length/2
        at=lambda u,out:(u,s*(D/2+out)) if face[1]=='z' else (s*(W/2+out),u)
        q=[(-half-.6,.6,y+3.4),(half+.6,.6,y+3.4),(half+5,5.2,y+.9),(-half-5,5.2,y+.9)]
        sheet(site,[(at(u,o)[0],h,at(u,o)[1]) for u,o,h in q],.4,'a65a42')
        for u in np.arange(-half,half+.1,2.6):
            (x0,z0),(x1,z1)=at(u,.7),at(u,5.2);bar(site,(x0,y+3.8,z0),(x1,y+1.4,z1),.2,'bd715a')


def e_block(site,b,doors,bays):
    X,Z,W,D,_,H=site;span=(W-6)/bays;level=(H-SILL)/4
    cells=[-W/2+3+span*(i+.5) for i in range(bays)]
    ends=([-27,0,27],25)
    # The wing covers the first two bays of the river side.
    brick_block(site,b,4,{'+z':(cells,span),'-z':(cells[2:],span),'+x':ends,'-x':ends},{('+z' if s>0 else '-z',i) for s,i in doors},('-z',))
    x=cells[doors[0][1]];put=wall(site,b,'+z');w=span*.86
    put(x,1.3,w,2.6,SILL+level*.74+.9,2.7,WHITE)
    words(site,'E BLOCK',x,SILL+level*.74+2.2,D/2+2.7,1,10,1.6,'a5382b')
    # Tiled canopies over the entrance bay at two storeys
    for j,out in ((1,11),(2,8)):
        y=SILL+level*j
        put(x,out/2,w+4,out,y-1.3,1.5,WHITE)
        l,r,m=x-w/2-3,x+w/2+3,4.6
        p=[(l,y+.3,D/2+out+1),(r,y+.3,D/2+out+1),(r-5,y+m,D/2+.5),(l+5,y+m,D/2+.5),(l,y+.3,D/2+.5),(r,y+.3,D/2+.5)]
        push(world(site,p),[g for q in ([0,1,2],[0,2,3],[4,0,3],[1,5,2]) for g in (q,q[::-1])],'b0563f',1)
    # Pale roof terrace with the hipped stair head shown on the plan.
    b(6,-25,46,20,H+2,7,CREAM);hip(site,-17,29,-35,-15,H+9,6,'b65a48')
    for u in (-9,3,15):b(u,-14.8,6,.5,H+4,3.6,GLASS)


def e_wing(site,b,bays):
    X,Z,W,D,_,H=site;span=(W-6)/bays
    cells=[-W/2+3+span*(i+.5) for i in range(bays)]
    brick_block(site,b,4,{'+z':(cells,span),'-z':(cells,span),'-x':([-14,14],25)})
    # Cream storey with a low roof, set back on the wing.
    b(6,0,82,46,H+2,14,CREAM)
    for s in (-1,1):
        for x in np.linspace(-28,40,6):
            b(x,s*23.3,8.6,.8,H+7,6.4,'e8ebec');b(x,s*23.7,7.6,.3,H+7.5,5.4,GLASS);b(x,s*23.9,.4,.3,H+7.5,5.4,'e8ebec')
    for z in (-12,12):b(47.3,z,.8,8,H+7,6.4,'e8ebec');b(47.7,z,.3,7,H+7.5,5.4,GLASS)
    gable(site,-46,47,-23,23,H+16,6,'9b5a4c',CREAM,4)
    for z in (-21,0,21):b(-45,z,1,1,H+2,14,'d8cbb8')


def treads():
    """(centre, top) for both flights, counted down from the landing."""
    rise=(SILL-.9)/TREADS
    return [(edge+way*RUN*(k+.5),SILL-rise*(k+1)) for edge,way in ((LANDING[1],1),(LANDING[0],-1)) for k in range(TREADS)]


def e_stair(site):
    """Landing on a dark open base with a flight at each end and one railing along the lane."""
    group('E Block entrance stair')
    D,a=site[3],site[4];mid=D/2+RAIL/2
    def b(x,z,w,d,y,h,t):
        u,v=local(site,x,z);box(u,v,w,d,y,h,t,a,1)
    l,r=LANDING;reach=TREADS*RUN;out=D/2+RAIL
    b((l+r)/2,mid,r-l,RAIL,SILL-1.3,1.3,'d9d6cc')
    b((l+r)/2,D/2+1.4,r-l,1,.9,SILL-2.2,'59605e')
    for x in (l+.8,r-.8):b(x,mid,1.6,RAIL,.9,SILL-2.2,'c9c6bc')
    for x,top in treads():
        b(x,mid,RUN,RAIL,max(.5,top-2.6),top-max(.5,top-2.6),'c9c6bc');b(x,mid,RUN+.1,RAIL+.1,top-.22,.22,'e2dfd6')
    low=.9;top=lambda x:SILL if l<=x<=r else SILL-(SILL-low)*(min(abs(x-l),abs(x-r)))/reach
    for z in (out,D/2+1.5):
        runs=[(l-reach,l),(r,r+reach)]+([(l,r)] if z==out else [])
        for p,q in runs:
            for lift,thick in ((5.6,.28),(.9,.16)):bar(site,(p,top(p)+lift,z),(q,top(q)+lift,z),thick,'5f514c')
            for x in np.linspace(p,q,max(2,round((q-p)/1.5))):bar(site,(x,top(x),z),(x,top(x)+5.6,z),.11,'6d5e58')


def e_walk(site):
    """Raised floors and the outer rail for the walk, in the building frame: (x, z, w, d[, top])."""
    D=site[3];mid=D/2+RAIL/2;l,r=LANDING;reach=TREADS*RUN
    floors=[((l+r)/2,mid,r-l,RAIL+1,SILL)]+[(x,mid,RUN+.02,RAIL+1,top) for x,top in treads()]
    return floors,[((l+r)/2,D/2+RAIL,r-l+2*reach,.8)],(l-reach-7,D/2+7)


# Architecture

def architecture(site,b,bays):
    X,Z,W,D,_,H=site;span=(W-6)/bays;split=36
    def grid(put,u,y,w,h,cols,rows):
        put(u,.75,w+1,.7,y-.5,h+1,'7f2a37');put(u,1.15,w,.2,y,h,'9aa3aa')
        for t in range(1,cols):put(u+w*(t/cols-.5),1.32,.42,.2,y,h,WINE)
        for t in range(1,rows):put(u,1.32,w,.2,y+h*t/rows,.42,WINE)
    for face,length in (('-z',W),('+z',W),('+x',D),('-x',D)):
        put=wall(site,b,face)
        put(0,.3,length+1.2,.7,1,split-1,WINE);put(0,.6,length+1.6,1.3,split-.6,1.2,'7f2a37')
    for face in ('-z','+z'):
        put=wall(site,b,face)
        for i in range(bays):
            u=-W/2+3+span*(i+.5)
            if face=='-z':
                for y in (5,20.5):grid(put,u,y,span*.72,12.5,5,4)
            if face=='-z' or i<bays-1:window(put,u,41,span*.5,8,'e9e3d2',3,0)
    # Way out to the steel stair, over the workshop roof.
    put=wall(site,b,'+z');put(W/2-14,.5,6.4,1,39.5,11,'7a5547');put(W/2-14,1.05,5.2,.3,39.5,10.2,'26302f')
    # End wall toward the canteen road
    put=wall(site,b,'+x')
    for z in (-6,-23.5):
        for y in (5,20.5):grid(put,z,y,13.5,12.5,6,5)
    grid(put,26,5,6,12.5,3,5);grid(put,20,20.5,14,12.5,6,5)
    put(16.5,.9,5.6,.8,1.2,15.6,'5e2530');put(16.5,1.35,4.6,.2,1.2,11.6,'1f2728');put(16.5,1.35,4.6,.2,13.4,3,'9aa3aa')
    put(16.5,2,11,.5,17.2,4,GREEN);put(27,2,5,.5,17.2,3,GREEN);put(9.4,.9,1.8,.3,7,3.6,'e6e3dc')
    end_words(site,'THAPATHALI CAMPUS',16.5,20.2,W/2+2.4,1,8.4,.9,'ffffff')
    end_words(site,'DEPARTMENT OF ARCHITECTURE',16.5,18.6,W/2+2.4,1,10,.9,'ffe94a')
    for z in (-20,0,20):window(put,z,41,10,8,'e9e3d2',3,0)


STEEL=(149,117,48,12)   # solid outline of the steel stair in workshop coordinates

def steel_stair(shop):
    """Covered steel stair at the workshop corner. Shown only, since the upper floor is not modeled."""
    group('Architecture steel stair')
    dark,D='56302c',shop[3];far,near=121,114.5
    flights=[((171,1),(136,20),far),((136,20),(168,40),near)]
    for (x0,y0),(x1,y1),z in flights:
        for e in (-2.6,2.6):
            bar(shop,(x0,y0,z+e),(x1,y1,z+e),.4,dark)
            for lift in (2.6,5.4):bar(shop,(x0,y0+lift,z+e),(x1,y1+lift,z+e),.2,dark)
            for t in np.linspace(0,1,7):
                x,y=x0+(x1-x0)*t,y0+(y1-y0)*t;bar(shop,(x,y,z+e),(x,y+5.4,z+e),.16,dark)
        for t in np.linspace(.03,.97,16):
            x,y=x0+(x1-x0)*t,y0+(y1-y0)*t
            sheet(shop,[(x-.9,y,z-2.6),(x+.9,y,z-2.6),(x+.9,y,z+2.6),(x-.9,y,z+2.6)],.2,'6b4a44')
        # Yellow sheeting on red rails.
        sheet(shop,[(x0,y0+12,z-3.4),(x1,y1+12,z-3.4),(x1,y1+12,z+3.4),(x0,y0+12,z+3.4)],.2,'d8b95f')
        for t in np.linspace(0,1,9):
            x,y=x0+(x1-x0)*t,y0+(y1-y0)*t+12.3;bar(shop,(x,y,z-3.4),(x,y,z+3.4),.18,'a8323a')
        for e in (-3.4,3.4):bar(shop,(x0,y0+12.2,z+e),(x1,y1+12.2,z+e),.35,'b3262f')
    for x0,x1,z0,z1,y in ((128,137,111.5,124,20),(167,176.5,98,117.5,40)):
        sheet(shop,[(x0,y-.5,z0),(x1,y-.5,z0),(x1,y-.5,z1),(x0,y-.5,z1)],.5,'6b4a44')
        for lift in (2.8,5.4):
            for p,q in (((x0,z0),(x0,z1)),((x0,z1),(x1,z1))):bar(shop,(p[0],y+lift,p[1]),(q[0],y+lift,q[1]),.2,dark)
    for x,z,y in ((128.5,112,32),(128.5,123.6,32),(137,123.6,32),(152,123.6,11),(168,112,52),(168,117.4,52),(152,117.4,30)):
        bar(shop,(x,.5,z),(x,y,z),.45,dark)
    for x,t in ((176,'2f9a49'),(179.4,'c22536')):
        u,v=local(shop,x,125);box(u,v,2.6,2.6,1,4.6,t,shop[4],1)


# B Block

def civil(site,b,bays):
    X,Z,W,D,a,H=site;span=(W-6)/bays
    cells=[-W/2+3+span*(i+.5) for i in range(bays)]
    front=wall(site,b,'+z')
    for u in cells:
        window(front,u,6.6,span*.84,7.4,WHITE,6,0);front(u,.7,span*.84,.3,15,2.4,'465156')
        window(front,u,26.4,span*.84,9,WHITE,6,0);front(u,.7,span*.84,.3,36.4,2.2,'465156')
        front(u,2.2,span*.93,4.2,39.4,1.9,WINE)
        window(front,u,50.5,span*.84,9.6,WHITE,6,0)
        for y in (15,36.4):
            for t in (-.17,.17):front(u+t*span,.9,.4,.2,y,2.3,WHITE)
    for i in range(bays+1):front(-W/2+3+span*i,.8,2,1.6,2,16.4,'efe4c8')
    front(0,2.2,W+2,4.2,18.4,1.4,WINE);front(0,.9,W+.8,1.4,1,2.4,'d8cbb0')
    # Department sign below the first-floor windows
    x=cells[1]+span*.42
    front(x,1.4,13.5,.4,20.3,5.4,GREEN)
    words(site,'DEPARTMENT OF CIVIL ENGINEERING',x,23.1,D/2+1.75,1,12.4,.95,'ffe94a')
    words(site,'[ BLOCK B ]',x,22,D/2+1.75,1,4.6,.8,'ffffff')
    words(site,'THAPATHALI CAMPUS',x,20.95,D/2+1.75,1,9.6,.85,'ffffff')
    star=[(x+(.95 if k%2 else .55)*np.sin(k*np.pi/6),24.65+(.95 if k%2 else .55)*np.cos(k*np.pi/6),D/2+1.7) for k in range(12)]+[(x,24.65,D/2+1.7)]
    push(world(site,star),[f for k in range(12) for f in ([12,(k+1)%12,k],[12,k,(k+1)%12])],'e8e2f4',1)
    # End wall toward D Block: hooded windows above, one door below.
    side=wall(site,b,'+x');side(0,.6,D+1,1,1,2.4,'d8cbb0')
    for z,w in ((29,10),(3,5.6),(-25,8)):
        window(side,z,26,w,10.5,WHITE,3 if w>9 else 2,.7);window(side,z,49,w,9.5,WHITE,3 if w>9 else 2,.7)
    for z,w in ((26,34),(3,10),(-25,12)):side(z,2.4,w,4.6,38.6,1.9,WINE)
    side(-13,1.3,14,.4,19.6,5.2,GREEN)
    end_words(site,'THAPATHALI CAMPUS',-13,23.1,W/2+1.65,1,9,1,'ffffff');end_words(site,'DEPARTMENT OF CIVIL ENGINEERING',-13,21.2,W/2+1.65,1,12.6,1,'ffe94a')
    side(-16,3,13,5.6,15.4,1.5,WINE);side(-16,.7,8,.8,1.2,12.6,'5f5851');side(-16,1.15,6.6,.2,11.4,1.7,'26302f')
    # Closed pale double door with four rows of panels and a dark light above
    side(-16,1.15,6.6,.2,1.2,9.9,'8f848b')
    for e in (-1,1):
        side(-16+e*1.65,1.3,3.1,.2,1.3,9.7,'d9ccd5')
        for y in (1.8,4.2,6.6,9):
            for q in (-.7,.7):side(-16+e*1.65+q,1.42,1,.1,y,1.7,'c5b6c0')
    side(-15.6,1.5,.3,.3,6.1,.5,'4a4648')
    # Barred window behind the tanks
    window(side,-29.2,5.6,5,6.4,WHITE,3,0)
    for q in np.linspace(-2.2,2.2,8):side(-29.2+q,1.4,.12,.12,5.6,6.4,'2b3033')
    for y in (7.2,8.8,10.4):side(-29.2,1.4,5,.12,y,.12,'2b3033')
    # Water tanks on a steel stand, shrubs in a green kerb, and a red flowering bush.
    # One large and one small tank, in a small grass bed with a green kerb, and two bins by the wall
    for z,r,y,h in ((-32.4,3,12,7.4),(-27,2.2,13.6,5.6)):
        u,v=local(site,W/2+4.4,z);disk(u,v,r,y,h,'23282a',12,1,.94)
    side(-31.3,4.4,10.6,6,11.2,.6,'3c4448');side(-27,4.4,4.6,5,13.1,.5,'3c4448')
    side(-29,4.2,14.4,6.2,.9,1.5,'1f7a57');side(-29,4.2,13.2,5,2.2,.35,'7f9a4d')
    for z,tint in ((-22.95,'c8323c'),(-25.3,'1f9a4c')):
        side(z,2.6,2,2,2.9,4.2,tint);side(z,2.6,2.2,2.2,7.1,1.1,tint);side(z,1.3,2.2,.3,9.2,1.7,tint)
        for q in (-.9,.9):side(z+q,1.5,.25,.25,2.5,8.4,'2b3233')
    side(-22.5,3.1,43,6.6,.8,.09,'a3a29b')      # concrete underfoot
    for z in (-26.8,-35.8):
        for o in (2,6.6):side(z,o,.5,.5,2.5,8.8,'3c4448')
    for z,o,y in ((-24.9,6.6,2.5),(-24.9,4.3,2.5),(-28.8,6.6,11.7),(-28.8,2.2,11.7)):side(z,o,.4,.4,y,13.2-y,'3c4448')
    # Water cooler on a brown frame, and a ladder up to the large tank
    from campus.buildings.photo_fronts import bar
    side(-33.6,2.9,2.9,2.2,3.4,2.9,'e9f1f5');side(-33.6,4.04,2.5,.1,3.7,2.3,'2d8fcb');side(-33.6,4.1,2.5,.06,4.5,.5,'e9f1f5')
    side(-33.6,2.9,2.9,2.2,6.3,3,'a3a9ab');side(-33.6,4.04,1.9,.1,7.9,.9,'4a5154')
    for q in (-.7,.7):side(-33.6+q,4.25,.25,.5,6.9,.3,'d5d9da')
    for q in (-1.6,1.6):
        for o in (1.7,4.1):side(-33.6+q,o,.25,.25,2.5,7.4,'6b4234')
    side(-33.6,2.9,3.5,2.7,3.1,.3,'6b4234')
    foot,head=W/2+4.6,W/2+3.4
    for z in (-31,-29.2):bar(site,(foot,2.5,z),(head,11.3,z),.13,'2b3134')
    for k in range(1,7):
        t=k/7;x=foot+(head-foot)*t;bar(site,(x,2.5+8.8*t,-31),(x,2.5+8.8*t,-29.2),.11,'2b3134')
    side(18,3.6,38,6,.9,1.5,'1f7a57');side(18,3.6,37,5,2.2,.35,'6b5a3f')
    for z,r,h,tint in ((34,1.9,4,'4d7a45'),(22,3,7,'4f7f43'),(13,2.7,4.6,'3f6b3d'),(5,2.4,4,'4d7a45')):
        u,v=local(site,W/2+3.8,z);core(u,v,r*.7,2.5,h);core(u,v,r,2.5+h,r);nature.shrub(u,v,2.4,r*1.05,h+r*.9,(tint,'5d8246'),5)
    for k in range(9):
        u,v=local(site,W/2+3.8+2.4*np.cos(k*2.4),22+2.8*np.sin(k*2.4));core(u,v,.55,8.4+k*.25,.7);nature.blob([u,8.4+k*.25,v],[.5,.38,.5],'b3202c',nature.PETAL,None,3,7)
    back=wall(site,b,'-z')
    for u in cells:
        for y in (6,26,47):window(back,u,y,span*.7,9,WHITE,4,0)
    for y in (18.4,39.4):back(0,1.4,W+1,2.6,y,1.3,WINE)
    # Low green beds with small shrubs. The map draws trees here.
    for i,h in enumerate((1.6,2.2,1.4,3.6,2.4)):
        u,v=local(site,-W/2+9+i*20,D/2+8)
        disk(u,v,4.4,.9,2.1,'1f7a57',16,1);disk(u,v,4.5,3,.3,'e9ece4',16,1);disk(u,v,3.9,3.31,.1,'6b5a3f',16,1)
        core(u,v,1.2+h*.3,3.4,h*.6);core(u,v,1.4+h*.36,3.4+h*.6,h*.7);nature.shrub(u,v,3.3,1.5+h*.38,h*1.35,('4d7a45','6f9348'),4)


YELLOW='f3e2a4';BROWN='5a4238'

def yellow_wing(site,b,levels,faces,hoods=False):
    """Side and back wings: yellow walls, red columns and bands,
    brown windows with a dark light above, a pale blue base and small top-floor windows."""
    X,Z,W,D,a,H=site;level=(H-3)/levels
    for face,n in faces.items():
        put=wall(site,b,face);length=W if face[1]=='z' else D;span=length/n
        put(0,.4,length+1,.9,.95,2.6,'a9c4c8')
        for i in range(n+1):put(-length/2+span*i,.8,2,1.8,1,H-level-1,WINE)
        for j in range(levels):
            y=3+level*j;top=j==levels-1
            if top:
                # White slab with a red edge under the top storey, from the 3D map.
                put(0,2,length+5,4.4,y-.6,1.4,WHITE);put(0,4.3,length+5.4,.5,y-.8,1.7,WINE)
            elif j:put(0,.9,length+1,2,y-.6,1.5,WINE)
            for i in range(n):
                u=-length/2+span*(i+.5)
                if top:
                    for t in (-.24,.24):window(put,u+t*span,y+level*.36,span*.2,level*.42,BROWN,2,0)
                    continue
                window(put,u,y+level*.2,span*.68,level*.42,BROWN,3,0);window(put,u,y+level*.68,span*.68,level*.14,BROWN,3,0)
                if hoods:put(u,2,span*.78,3.6,y+level*.87,1.5,WINE)


def lean_roof(site,rise):
    """Single slope falling away from the entrance ridge."""
    X,Z,W,D,a,H=site
    sheet(site,[(-W/2-2.5,H+rise,-D/2),(W/2+2.5,H+rise,-D/2),(W/2+2.5,H-.4,D/2+3),(-W/2-2.5,H-.4,D/2+3)],.9,'b65a48')
    for x in (-W/2,W/2):push(world(site,[(x,H-.1,-D/2),(x,H-.1,D/2),(x,H+rise,-D/2)]),[[0,1,2],[0,2,1]],YELLOW,1)
    for x in np.arange(-W/2,W/2+1,5):bar(site,(x,H+rise+1,-D/2),(x,H+.6,D/2+3),.16,'d47f62')


def tower(site,b):
    """Entrance end of the long ridge: ribbed panel, round window, stair glazing and porch."""
    X,Z,W,D,a,H=site;put=wall(site,b,'+z');l=-W/2;pw=22;gx=l+pw+(W-pw)/2;gw=W-pw;top=60
    put(l+pw/2,.9,pw,2.2,3,top-3,'fbf9f2')
    for k in range(1,8):put(l+pw/2,2.05,pw,.12,18+k*(top-18)/8,.22,'d3cfc4')
    for k in range(1,6):put(l+pw*k/6,2.05,.2,.12,18,top-18,'dcd8ce')
    put(gx,.5,gw-2,1,19,top-20,'713c34');put(gx,1.05,gw-3,.2,19.6,top-21,GLASS)
    for k in range(1,5):put(gx+(gw-3)*(k/5-.5),1.25,.4,.25,19.6,top-21,'713c34')
    for k in range(1,8):put(gx,1.25,gw-3,.25,19.6+k*(top-21)/8,.4,'713c34')
    for x in (l+.4,l+pw,-l-.6):put(x,1.5,1.7,3.2,3,top-2,WINE)
    px=l+pw*.4
    ring=[(px+2.3*np.cos(t),35+2.3*np.sin(t),D/2+2.2) for t in np.arange(16)*np.pi/8]
    push(world(site,ring),[f for i in range(1,15) for f in ([0,i,i+1],[0,i+1,i])],'27231f',1)
    x=l+pw*.62
    put(x,2.2,12.4,.4,42,4.6,GREEN)
    words(site,'THAPATHALI CAMPUS',x,45.2,D/2+2.5,1,8.4,.9,'ffffff');words(site,'DEPARTMENT OF INDUSTRIAL ENGINEERING',x,43.5,D/2+2.5,1,11.4,.9,'ffe94a')
    deep=15
    put(0,deep/2+.6,W+2,deep,16.8,2.3,WINE);put(0,deep/2+.6,W+1,deep-.8,16.5,.4,WHITE)
    put(l+pw,deep+1.3,8,.4,17.1,1.8,'3f6670');words(site,'BLOCK-B',l+pw,18,D/2+deep+1.55,1,6.4,1.1,'f2f5ee')
    put(l+1.4,deep-1,1.8,1.8,1,15.6,WHITE)
    for k in range(3):put(2+k,7.5-k*1.5,W-5-k*3,14-k*3,.9+k*.7,.75,('cfc9bb','c6bfae','bdb5a2')[k])
    put(gx-1,.7,gw-5,.6,3,12.6,'26302f');put(gx-1,1.05,.5,.3,3,9,'6b4a3c');put(gx-1,1.05,gw-5,.3,12,.4,'6b4a3c')
    # Plain gable above, then the long roof running back.
    gable(site,-W/2,W/2,-D/2,D/2,H,8,'b65a48','f7efd9',2.6,'z')
    side=wall(site,b,'-x')
    # Only the stretch in front of the parking wing shows: brown windows, red bands and column.
    for z in (50,36):
        for y in (6,27):window(side,z,y,8,8.6,BROWN,2,0);window(side,z,y+9.8,8,2.4,BROWN,2,0)
    for y in (18.4,39.4):side(D/2-20,1,40,2,y,1.4,WINE)
    side(D/2-1,1,2,2,3,top-2,WINE)
    for z in (50,38,26,14):window(side,z,57,4.6,9,WHITE,2,0)
    side=wall(site,b,'+x')
    for z in (-26,-36,-46):window(side,z,57,5,9,WHITE,2,0)


# x along the wall, width and name
# The second is past the mesh window. The order is real, the spacing is stretched to the model's longer wall.
TOILETS=((5.5,7,"Men's toilet"),(-55.5,7,"Women's toilet"))


def toilet_wall(site,b):
    """Ground floor facing D Block, right of the courtyard entrance"""
    W,D=site[2:4];put=wall(site,b,'-z')
    put(-25,.9,82,1.8,19.6,2.2,WINE);put(41,.9,50,1.8,23.4,2.2,WINE)
    put(14.6,1,3.2,2,3,23,WINE);put(-64.6,1,2.8,2,3,16.7,WINE)
    window(put,20.4,16.4,4.6,4.4,BROWN,1,0)
    # Raised path along the wall with a green edge, one step lower at the men's door.
    put(38,4.6,54,9.2,.95,2.1,'1f7a57');put(38,4.5,53.4,8.8,3.05,.08,'b4b3ac')
    put(4.8,4.6,12.4,9.2,.95,1.4,'1f7a57');put(4.8,4.5,12,8.8,2.35,.08,'b4b3ac')
    put(-26.8,1.3,48,1,.95,2.3,'1f7a57')
    window(put,-33,7,22,9.4,WHITE,3,0);put(-33,1.3,23.6,2.2,5.8,1,WINE)
    for u in np.linspace(-43.4,-22.6,24):put(u,.95,.16,.16,7,9.4,'5f625f')
    put(-3.4,.5,8,.4,15.6,1.1,'c8323c')
    for (x,w,_),words in zip(TOILETS,('GENTS TOILET','LADIES TOILET')):
        put(x,.5,8,.4,16.7,2,'7c9a3c');put(x,.75,7.4,.2,16.95,1.5,'eef0f2')
        xy,tri=text_mesh(words,0,0,6.6,.95,'sans')
        push(world(site,[(x-a,17.7+c,-(D/2+.95)) for a,c in xy]),tri,'3a3560',1)
    for u,tint in ((-44.4,'1f9a4c'),(-48,'c8323c')):
        put(u,4.6,2.8,2.8,2.2,5.4,tint);put(u,4.6,3.1,3.1,7.6,1.5,tint)
        for q in (-1.2,1.2):put(u+q,4.6,.35,.35,.9,1.5,'2b3233')


def corner_block(site,b):
    """Upper floors with balconies over the lane to D Block"""
    toilet_wall(site,b)
    H=site[5];level=18;front=-16.5
    b(41,0,50,33,H,2*level,YELLOW)
    for j in range(2):
        y=H+level*j
        b(41,front-3,52,7,y,1.6,WINE);b(41,front-3,51,6.4,y+1.5,.3,'d8d2c2')
        for x in (25,41,57):
            b(x,front-.3,9,.8,y+1.8,12.4,BROWN);b(x,front-.75,7.8,.2,y+2.2,11.4,GLASS);b(x,front-.9,.4,.2,y+2.2,11.4,BROWN)
        for lift in (3.6,5.2,6.8):
            bar(site,(15.5,y+1.6+lift,front-6.2),(66.5,y+1.6+lift,front-6.2),.2,'7a3a30')
            for x in (15.5,66.5):bar(site,(x,y+1.6+lift,front),(x,y+1.6+lift,front-6.2),.2,'7a3a30')
        for x in np.linspace(15.5,66.5,18):bar(site,(x,y+1.6,front-6.2),(x,y+8.4,front-6.2),.16,'7a3a30')
    for x in (15.8,33,49,66.2):b(x,front-.6,1.5,1.5,H,2*level,WINE)
    for x in (28,41,54):
        for y in (H+6,H+6+level):b(x,16.8,8.4,.8,y-.4,8.8,BROWN);b(x,17.2,7.6,.3,y,8,GLASS)
    b(41,17.2,50,1.6,H+level,1.3,WINE)
    y=H+2*level
    sheet(site,[(13,y+5,17.5),(69,y+5,17.5),(69,y+.2,-24),(13,y+.2,-24)],.9,'b65a48')
    for x in (16,66):push(world(site,[(x,y-.1,16.5),(x,y-.1,-16.5),(x,y+4.8,16.5)]),[[0,1,2],[0,2,1]],YELLOW,1)
