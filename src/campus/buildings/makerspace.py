"""Makerspace (Block G) front and the door of the building behind it, facing the parking.

x runs east along the wall. Sizes are estimates.
"""
import numpy as np
from campus.buildings.photo_fronts import sheet, bar, words, GREEN
from campus.buildings.map_fronts import wall

DOOR=(1,6,16,'Makerspace entrance')      # wall side, x, width, name
LAB_DOOR=(1,60,9,'Materials lab entrance')
CREAM,BASE,FRAME,DARK,ROOF='f3e6c0','1f7a4a','5f3630','2c3032','7b5248'


def mesh(put,p,q,y,h,step=2.6):
    """Dark opening behind a brown bar grid, without drawing the room inside."""
    c,w=(p+q)/2,q-p
    put(c,.45,w,.3,y,h,DARK)
    for t in np.linspace(p,q,max(2,round(w/step)+1)):put(t,.75,.28,.3,y,h,FRAME)
    for t in np.linspace(y,y+h,6):put(c,.8,w,.3,t-.12,.24,FRAME)


def low_wall(put,p,q):
    c,w=(p+q)/2,q-p
    put(c,.7,w,1.4,.95,2.5,BASE);put(c,.65,w,1.3,3.45,4.4,CREAM)


def front(site,b):
    W,D,H=site[2],site[3],site[5];put=wall(site,b,'+z');end=wall(site,b,'+x')
    _,x,w,_=DOOR;l,r=x-w/2,x+w/2;top=H-.4
    # Cream end next to the Library, with a small window.
    put(-50.5,.35,57,.7,3,top-3,CREAM);put(-50.5,.7,57,1.4,.95,2.5,BASE)
    put(-28,.8,6,.3,10,5,DARK)
    for t in (-3,0,3):put(-28+t,1,.3,.3,10,5,FRAME)
    for p,q in ((-22,l),(r,W/2)):
        low_wall(put,p,q);mesh(put,p,q,7.85,top-7.85)
    for u in (-22,l-.4,r+.4,r+13.5,r+26.5,r+39.5,W/2-.5):put(u,.9,1.1,1.3,.95,top-.95,FRAME)
    low_wall(end,-D/2,D/2);mesh(end,-D/2,D/2,7.85,top-7.85)
    # Mesh and green sign above the opening.
    mesh(put,l,r,16.1,top-16.1);put(x,1,w,.7,15.5,.7,FRAME)
    put(x,1.9,12,.4,15.9,6.4,GREEN)
    words(site,'MAKERSPACE',x,19.5,D/2+2.2,1,7.6,1.15,'ffe94a')
    words(site,'[ BLOCK G ]',x,18.1,D/2+2.2,1,4.4,.8,'ffffff')
    words(site,'THAPATHALI CAMPUS',x,16.9,D/2+2.2,1,9.6,.95,'ffffff')
    # Folding gates: the left leaf is pushed back, the right one covers part of the opening.
    grille(site,l+.3,l+2.8,D/2+.6,3,15.4,.42);grille(site,r-6,r-.3,D/2+.6,3,15.4,.95)
    # Sheet roof sloping from the building behind to the front eave.
    back,eave=26.6,H-.2
    sheet(site,[(-W/2,back,-D/2-2),(W/2+4,back,-D/2-2),(W/2+4,eave,D/2+6),(-W/2,eave,D/2+6)],.5,ROOF)
    for u in np.arange(-W/2+2,W/2+4,3):bar(site,(u,back+.6,-D/2-2),(u,eave+.6,D/2+6),.22,'8d6357')
    # Close the wedge between the flat wall top and the roof at the open end.
    n=6
    for k in range(n):
        z=-D/2+D*(k+.5)/n;rise=back-(back-eave)*(D*(k+1)/n+2)/(D+8)-H
        if rise>0:b(W/2-.6,z,1.2,D/n,H,rise,FRAME)


def grille(site,p,q,z,y0,y1,step,tint='8a4a3d'):
    n=max(2,round((q-p)/step))
    for u in np.linspace(p,q,n+1):bar(site,(u,y0,z),(u,y1,z),.09,tint)
    if step>.5:
        rows=np.linspace(y0+.6,y1-.4,8)
        for a,c in zip(rows,rows[1:]):
            for u,v in zip(np.linspace(p,q,n+1),np.linspace(p,q,n+1)[1:]):
                bar(site,(u,a,z),(v,c,z),.06,tint);bar(site,(u,c,z),(v,a,z),.06,tint)
    for y in (y0+.2,y1-.2):bar(site,(p,y,z),(q,y,z),.14,FRAME if tint=='8a4a3d' else tint)


def lab_end(site,b):
    """The visible east end of the building behind: grille door, mesh window and cream pillars."""
    W,D,H=site[2],site[3],site[5];put=wall(site,b,'+z');_,x,w,_=LAB_DOOR
    put(75,.15,W/2-52,.3,16,H-16.5,CREAM)
    for p,q in ((51.5,x-w/2),(x+w/2,W/2)):low_wall(put,p,q);put((p+q)/2,.15,q-p,.3,7.5,9,CREAM)
    mesh(put,69,94,7.85,14);mesh(put,x-w/2,x+w/2,16.2,5.6)
    for u in (54,66.6,W/2-1.4):put(u,1,2.6,1.6,.95,H-1.5,CREAM)
    grille(site,x-w/2+.3,x-w/2+3.6,D/2+.6,3,15.4,.9)
