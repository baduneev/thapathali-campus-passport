"""Library wall facing the court: stair tower, covered walkway and spiral stair to the roof.

x runs north along the wall and out is measured from it, in Library coordinates. Sizes are estimates.
"""
from campus.core.primitives import *
from campus.buildings.photo_fronts import sheet, bar, world
from campus.buildings.map_fronts import wall, window, WHITE, WINE, GLASS

FLOOR,MID,LOW=26,14.5,2.4      # first floor, halfway landing, tower floor
RUN,STEPS=2.4,7
INNER,PARTITION,OUTER=4.2,8.4,16.4
TOWER=(-27.4,-18)              # cream entrance tower
HALF=(-1.2,7)                  # halfway landing, where the climb splits
END=52.4                       # north end of the walkway
SPIRAL=(46.5,9.8,5.2)          # x, out, radius
CREAM,GREEN,RED,STEEL='f1e8c9','2f9a56','b23c34','5b3b35'
BRICK='b25b43'


def treads():
    """(x, lane centre, top) for the shared first flight, the one back south and the one on north."""
    up=(MID-LOW)/STEPS;on=(FLOOR-MID)/STEPS;out=(PARTITION+OUTER)/2
    rows=[(TOWER[1]+RUN*(k+.5),out,LOW+up*(k+1)) for k in range(STEPS)]
    rows+=[(HALF[0]-RUN*(k+.5),INNER,MID+on*(k+1)) for k in range(STEPS)]
    return rows+[(HALF[1]+RUN*(k+.5),out,MID+on*(k+1)) for k in range(STEPS)]


TOP=HALF[1]+RUN*STEPS          # where the north flight meets the walkway


def back_wall(site,b):
    """Windows, doors and piers behind the stairs."""
    W,D,H=site[2],site[3],site[5];put=wall(site,b,'-z')
    put(0,.4,W+.8,.9,.95,2.6,'1f7a57')
    edges=[-73,-57.5,-42,-27.4,.4,15,29.3,39.2,45,58.5,73]
    for x in edges:put(x,.9,1.9,1.8,3,H-3,'9c4c39')
    put(-50,2,47,4,FLOOR-2.4,1.5,WINE);put(62.6,2,20.6,4,FLOOR-2.4,1.5,WINE)
    for p,q in ((-73,-57.5),(-57.5,-42),(-42,-27.4),(45,58.5),(58.5,73)):
        for y in (8,30.5):window(put,(p+q)/2,y,q-p-3.4,12.5,WHITE,3,.76)
    for p,q in ((.4,15),(15,29.3)):window(put,(p+q)/2,30.5,q-p-3.4,12.5,WHITE,3,.76)
    window(put,-8,34,3.6,6.5,WHITE,2,0)
    for x,tint in ((-23.4,'20282b'),(34.2,'e4e7ea')):
        put(x,.3,6.6,.8,FLOOR,16.2,WHITE);put(x,.75,5.6,.2,FLOOR,11.6,tint);put(x,.75,5.6,.2,FLOOR+12.2,3.4,GLASS)
    put(34.2,.5,6,.6,3,13,'2b2f31')


def roof(site,b):
    """Projecting slab and brick parapet, with a gap where the spiral stair arrives."""
    W,D,H=site[2],site[3],site[5];x=SPIRAL[0]
    b(0,0,W+8,D+8,H-1.2,1.5,'ddd2c4');b(0,0,W+8.4,D+8.4,H-.9,.9,'a9473f')
    b(0,0,W-1,D-1,H+.3,.3,'c9c4b6')
    def rail(u,z,w,d):b(u,z,w,d,H+.3,5.4,BRICK);b(u,z,w+.5,d+.5,H+5.7,.5,'8f4a3a')
    rail(0,D/2-.8,W,1.6)
    for p,q in ((-W/2,x-3.4),(x+3.4,W/2)):rail((p+q)/2,-D/2+.8,q-p,1.6)
    for s in (-1,1):rail(s*(W/2-.8),0,1.6,D)
    for u in np.linspace(-W/2+1,W/2-1,11):
        for s in (-1,1):
            if s==1 or abs(u-x)>5:b(u,s*(D/2-.6),2.2,2.4,H+.3,6.4,BRICK)


def stairs(site):
    group('Library back stairs')
    D,a,H=site[3],site[4],site[5]
    def b(x,out,w,d,y,h,t):
        u,v=local(site,x,-(D/2+out));box(u,v,w,d,y,h,t,a,1)
    def at(x,y,out):return (x,y,-(D/2+out))
    def rails(x0,y0,x1,y1,out,levels=(2.4,4.4,6.4),gap=5):
        for k in levels:bar(site,at(x0,y0+k,out),at(x1,y1+k,out),.22,STEEL)
        for t in np.linspace(0,1,max(2,round(abs(x1-x0)/gap)+1)):
            x,y=x0+(x1-x0)*t,y0+(y1-y0)*t;bar(site,at(x,y,out),at(x,y+6.4,out),.25,STEEL)
    lane=(PARTITION+OUTER)/2;wide=OUTER-PARTITION-.6
    # Tower floor, halfway landing, south landing and walkway.
    b(sum(TOWER)/2,OUTER/2,TOWER[1]-TOWER[0],OUTER,.95,LOW-.95,'b4b3ac')
    b(sum(HALF)/2,OUTER/2,HALF[1]-HALF[0],OUTER-.6,MID-1.4,1.4,'b4b3ac')
    b(sum(TOWER)/2,OUTER/2,TOWER[1]-TOWER[0],OUTER,FLOOR-1.4,1.4,'c9c7bf')
    b((TOP+END)/2,OUTER/2,END-TOP,OUTER,FLOOR-1.4,1.4,'c9c7bf')
    for i,(x,out,top) in enumerate(treads()):
        low=.95 if i<STEPS else top-3.4
        d=wide if out!=INNER else 7.4
        b(x,out,RUN,d,low,top-low-.25,GREEN);b(x,out,RUN+.12,d,top-.25,.25,'86c29c')
    # Low cream blocks beside the north flight
    b((HALF[1]+TOP)/2,PARTITION/2,TOP-HALF[1],PARTITION-.8,.95,FLOOR-3.4,CREAM)
    # Red screen wall with a barred window, cream stair side and porch columns.
    b(-2.2,OUTER,31.4,.9,.95,FLOOR-2.95,RED)
    b(-9,OUTER+.5,14,.3,6.4,11.6,'3a2f2e');b(-9,OUTER+.75,13,.2,6.9,10.6,GLASS)
    for u in np.linspace(-15,-3,9):b(u,OUTER+.95,.25,.2,6.9,10.6,STEEL)
    for y in (9.4,14.4):b(-9,OUTER+.95,13,.2,y,.3,STEEL)
    b(14.3,OUTER+.1,1.8,1.4,.95,FLOOR-2.95,CREAM)
    for x,out,top in treads()[2*STEPS:]:
        if x>14:b(x,OUTER,RUN+.02,.7,.95,top-3.4,CREAM)
    for x in (30.2,40.4,51.4):b(x,OUTER-.7,1.8,1.8,.95,FLOOR-2.35,CREAM)
    b(-2.2,OUTER+.1,31.4,1.2,FLOOR-2,2,WINE);b((13.5+END)/2,OUTER+.1,END-13.5,1.2,FLOOR-2,2,WINE)
    # Entrance tower with an open gate below and a solid cream parapet above.
    for x in (TOWER[0],TOWER[1]-.3):b(x,OUTER,1.5,1.5,.95,FLOOR-1,CREAM)
    b(TOWER[0],OUTER/2,.8,OUTER,.95,FLOOR+5.6,CREAM)
    b(sum(TOWER)/2,OUTER,8,.8,17,FLOOR-17,CREAM);b(sum(TOWER)/2,OUTER+.5,7,.3,15,3.6,'5b3b35')
    for k in range(5):b(TOWER[0]+1.3+k*.32,OUTER+1.2,.14,1.6,2.4,12.4,'2b2f31')
    b(-19.6,OUTER+.1,16.6,1,FLOOR,6.6,CREAM);b(-19.6,OUTER+.1,17,1.4,FLOOR+6.6,.5,'ddd3b2')
    # Railings.
    rails(-11,FLOOR,END,FLOOR,OUTER-.2);rails(END,FLOOR,END-.1,FLOOR,OUTER-.2)
    for y in (2.4,4.4,6.4):bar(site,at(END,FLOOR+y,.4),at(END,FLOOR+y,OUTER-.2),.22,STEEL)
    rails(TOWER[1],LOW,HALF[0],MID,PARTITION,gap=4);rails(HALF[0],MID,TOWER[1],FLOOR,PARTITION-.5,gap=4)
    rails(TOWER[0],FLOOR,TOWER[1],FLOOR,PARTITION,gap=4)
    # Corrugated canopy on steel posts.
    edge=(-25,42)
    sheet(site,[at(edge[0],45.4,.5),at(edge[1],45.4,.5),at(edge[1],42,OUTER+2.4),at(edge[0],42,OUTER+2.4)],.45,'d9c3a6')
    for x in np.arange(edge[0]+1,edge[1],2.2):bar(site,at(x,45.8,.5),at(x,42.4,OUTER+2.4),.28,'c4a988')
    for x in (-17.5,-3,11,25,39):bar(site,at(x,FLOOR,OUTER-.2),at(x,42,OUTER-.2),.4,STEEL)
    # Spiral stair to the roof, with a small roof and red sheet beside it.
    cx,cz,r=SPIRAL;top=H+.6;n=17
    turn=lambda t:-np.pi/2-2*np.pi*1.25*(1-t)     # ends facing the wall
    ring=lambda t,q:(cx+q*np.cos(turn(t)),cz+q*np.sin(turn(t)))
    bar(site,at(cx,FLOOR,cz),at(cx,top+8,cz),.55,STEEL)
    last=None
    for k in range(n):
        y=FLOOR+(top-FLOOR)*(k+1)/n;p,q=ring(k/n,r),ring((k+1)/n,r)
        pts=[at(cx,y-c,cz) for c in (0,.4)]+[at(u,y-c,v) for u,v in (p,q) for c in (0,.4)]
        f=[[0,2,4],[1,3,5],[2,3,5],[2,5,4],[0,1,3],[0,3,2],[0,1,5],[0,5,4]]
        push(world(site,pts),f+[t[::-1] for t in f],'7a5148',1)
        for lift in (3,6.4):
            bar(site,at(p[0],y+lift-(top-FLOOR)/n,p[1]),at(q[0],y+lift,q[1]),.2,STEEL)
        bar(site,at(q[0],y,q[1]),at(q[0],y+6.4,q[1]),.2,STEEL)
    b(cx,(cz-r)/2+.4,5.6,cz-r+1.6,top-.5,.5,'7a5148')
    for x in (cx-2.8,cx+2.8):
        for y in (3,6.4):bar(site,at(x,top+y,-1),at(x,top+y,cz-r),.2,STEEL)
        bar(site,at(x,top,cz-r),at(x,top+6.4,cz-r),.2,STEEL)
    for x in (32,END-.6):bar(site,at(x,FLOOR if x>40 else 43,OUTER-.6),at(x,63,OUTER-.6),.4,STEEL)
    sheet(site,[at(29,64.6,1),at(END+1,64.6,1),at(END+1,63,OUTER+1),at(29,63,OUTER+1)],.5,'6d5a50')
    b(34.6,OUTER-.6,10.6,.4,46,16.4,RED)


def walk():
    """For the walk: floors (x, out, w, d, top), solids (x, out, w, d) and the route points."""
    lane=(PARTITION+OUTER)/2;d=OUTER-PARTITION
    floors=[(sum(TOWER)/2,lane,TOWER[1]-TOWER[0],d,LOW),(sum(TOWER)/2,INNER,TOWER[1]-TOWER[0],PARTITION,FLOOR),
            (sum(HALF)/2,OUTER/2,HALF[1]-HALF[0]+.02,OUTER,MID),((TOP+END)/2,OUTER/2,END-TOP,OUTER,FLOOR)]
    floors+=[(x,out,RUN+.02,d if out!=INNER else PARTITION,top) for x,out,top in treads()]
    a,z=TOWER[1]-.6,END
    solids=[((a+z)/2,OUTER,z-a,.8),(TOWER[0],OUTER/2,.8,OUTER),(END,OUTER/2,.8,OUTER),
            ((TOWER[0]+HALF[0])/2,PARTITION,HALF[0]-TOWER[0],.6),
            ((HALF[1]+TOP)/2,PARTITION/2,TOP-HALF[1],PARTITION)]
    mid=sum(HALF)/2
    route=dict(up=[(-22.8,24),(-22.8,lane),(mid,lane),(TOP+4,lane),(34,INNER+1)],
               south=[(mid,lane),(mid,INNER+.6),(TOWER[0]+4,INNER+.6)])
    return floors,solids,route
