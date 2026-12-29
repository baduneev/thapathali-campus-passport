"""Student Canteen: an open hall behind low steel panels and diamond net.

The net runs round the whole boundary. North is local +x, the yard is local -z. The back wall and the
kitchen end are solid. Sizes, table count and net spacing are estimates. People, food and brand names are left out.
"""
import numpy as np
from campus.core.primitives import push
from campus.buildings.photo_fronts import world, sheet, bar, words, facer, FACES

STEEL,PANEL,LIGHT,WIRE='7f93a6','8fa3b5','a9b8c5','8794a0'
LOW,TOP=7.7,13.4          # net starts above the low panel and stops under the front beam
AISLE=3.6                 # half the clear way between the two rows of tables


def part(site,x0,x1,z0,z1,y0,y1,tint):
    """Box drawn without a solid, for things inside the hall and thin steel."""
    push(world(site,[(x,y,z) for y in (y0,y1) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))]),FACES,tint,1)


def net(site,p,q,low,top0,top1,tint=WIRE):
    """Diamond net between two plan points, seen from both sides. Its top edge may slope."""
    p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);d=(q-p)/L
    pts,faces=[],[];h0,rise=top0-low,(top1-top0)/L;r=.055;step=1.45;slope=.8     # slope: run per unit of rise
    for s in (-slope,slope):
        n=np.hypot(1,s)
        for c in np.arange(-slope*max(h0,h0+rise*L)-step,L+slope*max(h0,h0+rise*L)+step,step):
            # Wire u=c+s*v, kept where 0<=u<=L and 0<=v<=h0+rise*u.
            a,b=sorted(((0-c)/s,(L-c)/s));lo,hi=max(0,a),b
            k=1-rise*s;hi=min(hi,(h0+rise*c)/k)
            if hi-lo<.15:continue
            i=len(pts)
            for v in (lo,hi):
                for e in (-r,r):pts.append((*(p+d*(c+s*v+e*n)),low+v))
            faces+=[[i,i+1,i+3],[i,i+3,i+2],[i,i+3,i+1],[i,i+2,i+3]]
    if pts:push(world(site,[(x,y,z) for x,z,y in pts]),faces,tint,1)


def gate(site,x,half):
    """Grey barred leaf swung inward beside the sign"""
    D=site[3];hinge,length,lean=x-half+.5,8.6,.13
    at=lambda t,y:(hinge+t*lean,y,-D/2+.3+t)
    for t in (0,length):bar(site,at(t,3.2),at(t,12.8),.17,'c3ced7')
    for t in np.linspace(.95,length-.95,8):bar(site,at(t,3.2),at(t,12.8),.08,'c3ced7')
    for y in (3.3,5.6,8,10.4,12.7):bar(site,at(0,y),at(length,y),.1,'c3ced7')


def booth(site,x,side):
    """Blue table with a red bench each side, reaching from the wall to the aisle."""
    z0,z1=(AISLE,13.2) if side>0 else (-13.2,-AISLE)
    part(site,x-2.1,x+2.1,z0,z1,7.35,7.7,'2f7fc4')
    for e in (-1,1):
        part(site,x+e*3.5-.75,x+e*3.5+.75,z0,z1,5.45,5.8,'c8281f')
        for z in (z0+.8,z1-.8):
            part(site,x+e*3.5-.12,x+e*3.5+.12,z-.12,z+.12,3.1,5.45,'33383d')
            part(site,x+e*1.7-.12,x+e*1.7+.12,z-.12,z+.12,3.1,7.35,'33383d')


def hall(site,b,doors,bays):
    X,Z,W,D,_,H=site;face=facer(site,b);span=(W-6)/bays;at=lambda i:-W/2+3+span*(i+.5)
    half=span*.71/2;F=-D/2;kitchen=at(4)+span/2          # the serving counter stands just past the sign gate
    ends=(-W/2,W/2)
    # Floor, back wall and ceiling. The roof falls from the boundary wall to the yard.
    part(site,-W/2+.3,W/2-.3,F+.3,D/2-.3,3.05,3.1,'8a8781')
    b(0,D/2-.4,W,.8,3,H+.1,'dcca86')
    under=lambda z:H-.75+(z-F+5)*3.7/(D+6)
    sheet(site,[(ends[0]+.4,under(F+.6),F+.6),(kitchen,under(F+.6),F+.6),(kitchen,under(D/2-.9),D/2-.9),(ends[0]+.4,under(D/2-.9),D/2-.9)],.12,'e2e3df')
    # Kitchen end stays closed. Its front keeps the store door, the caged window and the serving hatch.
    b((kitchen+W/2)/2,.2,W/2-kitchen,D-.8,3,H-3,PANEL)
    x=at(5);face(-1,x,.35,span-1.4,.4,LOW,5.6,'2f3a42')
    for t in range(3):face(-1,x,.7,span-1.4,.25,8.8+t*1.5,.2,'c9cfd3')
    face(-1,x,1.1,span-1.2,1.6,LOW-.3,.35,'b9c4cd')
    x=at(6);face(-1,x+3.4,.35,5,.4,3,10.4,'23292e');face(-1,x-3.4,.35,6.6,.4,LOW,5.6,'2f3a42')
    for t in range(1,8):face(-1,x-6.7+t*.83,.62,.12,.12,LOW,5.6,'93a2af')
    for t in range(1,5):face(-1,x-3.4,.62,6.6,.12,LOW+t*1.12,.12,'93a2af')
    # Front: steel posts and beam, low panel, net above, and two barred gates standing open.
    for i in range(bays+1):face(-1,-W/2+3+span*i,.2,.8,.9,3,H-3.4,STEEL)
    face(-1,0,.2,W,.9,TOP,H-.4-TOP,'6f8292')
    posts=[]
    for i in range(5):
        x=at(i)
        if (-1,i) in doors:
            for e in (-1,1):
                jamb=x+e*(half+.35);part(site,jamb-.35,jamb+.35,F-.3,F+.4,3,TOP,LIGHT)
                a,c=sorted((x+e*(half+.7),x+e*span/2))
                part(site,a,c,F-.1,F+.2,3,LOW,PANEL);net(site,(a,F),(c,F),LOW,TOP,TOP)
            gate(site,x,half)
            b(x,F-2.4,2*half+1.6,2.4,.95,1.2,'b1aea2',3)
            continue
        part(site,x-span/2,x+span/2,F-.15,F+.25,3,LOW,PANEL)
        part(site,x-span/2,x+span/2,F-.35,F+.45,LOW-.15,LOW+.15,STEEL)
        net(site,(x-span/2+.4,F),(x+span/2-.4,F),LOW,TOP,TOP)
        part(site,x-.18,x+.18,F-.15,F+.2,LOW,TOP,STEEL)
    for c in (ends[0],):                                    # the strip between the corner and the first bay
        part(site,c,c+3,F-.15,F+.25,3,LOW,PANEL);net(site,(c+.4,F),(c+2.7,F),LOW,TOP,TOP)
    # Far end: low panel, three bays of net up to the roof, and a solid strip by the boundary wall.
    E=ends[0]+.1;solid=D/2-3.2
    part(site,E-.2,E+.2,F,D/2,3,LOW,PANEL)
    part(site,E-.4,E+.4,F,D/2,LOW-.15,LOW+.15,STEEL)
    sheet_top=lambda z:under(z)-.1
    push(world(site,[(E+k,y,z) for k in (-.2,.2) for z,y in ((solid,LOW),(D/2,LOW),(D/2,sheet_top(D/2)),(solid,sheet_top(solid)))]),FACES,PANEL,1)
    cut=[F+.2,F+(solid-F)/3,F+(solid-F)*2/3,solid]
    for z0,z1 in zip(cut,cut[1:]):
        net(site,(E,z0+.3),(E,z1-.3),LOW,sheet_top(z0+.3),sheet_top(z1-.3))
    for z in cut:part(site,E-.35,E+.35,z-.3,z+.3,3,sheet_top(z),STEEL)
    bar(site,(E,sheet_top(F),F),(E,sheet_top(D/2),D/2),.3,STEEL)
    # Hall: two rows of tables, thin posts along the aisle, low screens and the serving counter.
    free=lambda x:all(abs(x-at(i))>half+3.6 for s,i in doors)
    for x in np.arange(ends[0]+6,kitchen-5,9.6):
        booth(site,x,1)
        if free(x):booth(site,x,-1)
    for i in range(5):
        for z in (-AISLE+.5,AISLE-.5):
            x=at(i)-span/2+.6;part(site,x-.2,x+.2,z-.2,z+.2,3.1,under(z),'9aa8b3')
    x=at(2)+span/2
    for z0,z1 in ((F+.6,-AISLE),(AISLE,D/2-.9)):part(site,x-.2,x+.2,z0,z1,3.1,8.2,PANEL)
    x=kitchen-.1
    part(site,x-1.4,x,-6,7,3.1,7.2,'56636d');part(site,x-1.9,x,-6.3,7.3,7.2,7.6,'c08a4a')
    part(site,x-.25,x-.1,-6,D/2-1,7.7,13,'d9c987')
    for z in np.arange(-6,D/2-1,.9):part(site,x-.5,x-.38,z-.06,z+.06,7.6,13,'4b565f')
    # Sign, on the lower part of the net beside the gate.
    x=at(3);face(-1,x,.55,13.2,.35,LOW+.2,4.3,'12a052')
    words(site,'THAPATHALI CAMPUS',x,11.1,D/2+.95,-1,8.6,.85,'fff04a')
    words(site,'STUDENT CANTEEN',x,9.2,D/2+.95,-1,12.2,1.7,'fff04a')
    # Bottle crates stacked under the sign, unbranded.
    for j in range(4):
        for k in range(4):b(x+3.8-k*2.55,F-1.7,2.4,1.7,.95+j*1.5,1.05,'27367a' if (j,k)!=(1,3) else 'b3262b')
        b(x-.02,F-1.7,9.6,1.3,2+j*1.5,.45,'2f5c3c')
    # Stone paving runs from the study area right up to the far end
    for i in range(7):
        x=ends[0]-1.1-i*3.4;off=1.9*(i%2)
        for j in range(-1,8):
            z0,z1=max(-14.4,-14.4+j*3.8+off),min(14.6,-14.4+(j+1)*3.8+off)
            if z1>z0:part(site,x-3.3,x,z0+.05,z1-.05,.3,1,('c7c1b6','d0cabe','bdb8ae')[(i*2+j)%3])
    # Corrugated roof and the rough concrete edge.
    b(0,D/2-.6,W,1.2,H,3.2,'8ea0b0')
    push(world(site,[(W/2,H,-D/2),(W/2,H,D/2),(W/2,H+3.2,D/2)]),[[0,1,2],[0,2,1]],'8ea0b0',1)
    sheet(site,[(-W/2-2,H-.4,F-5),(W/2+2,H-.4,F-5),(W/2+2,H+3.3,D/2+1),(-W/2-2,H+3.3,D/2+1)],.4,'7896ad')
    for x in np.arange(-W/2-1.5,W/2+2,2.4):bar(site,(x,H+.1,F-5),(x,H+3.8,D/2+1),.2,'93adc1')
    b(-2,F-14,W+6,22,.38,.12,'777f7c',3);b(0,F-2,W,2.6,.9,.9,'b1aea2',3)
