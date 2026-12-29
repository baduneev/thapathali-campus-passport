"""Robotics and Automation Center, signed "Automation and Incubation Center".

The official plan gives the outline and the name Robotics & Automation. Facing the front from the
yard, x runs left to right: three windows, the white door, then the taller annex. Sizes are estimates.
"""
import numpy as np
from campus.buildings.photo_fronts import sheet, bar, words, world
from campus.core import nature
from campus.core.primitives import push, box, disk, local, surface, line, group, core
from campus.buildings.map_fronts import wall, window

DOOR=(1,25.6,6.6,'Robotics center entrance')     # wall side, x, width, name
CREAM,BROWN,STEEL,GREEN='f3e9d2','5e2f2a','4a3532','0b7f45'
RISE=5.5


def center(site,b):
    W,D,H=site[2],site[3],site[5];put=wall(site,b,'+z')
    for u,w,n in ((-20,9.5,3),(-4,10.5,4),(13,8.5,3)):
        window(put,u,7.4,w,7.2,BROWN,n,0)
        for y in np.arange(8.4,14.4,1):put(u,.86,w,.08,y,.12,'2b3033')
    put(5.2,.4,2.2,.15,9.4,4.2,'eef0ee');put(5.2,.5,1.7,.1,11.5,1.4,'3b4042')
    put(19.4,.4,1.3,.12,10.4,2,'f7f7f3')
    # White door frame, with one leaf folded back inside the opening.
    x=DOOR[1]
    for s in (-1,1):put(x+s*3.3,.75,.8,1.5,3,12.5,'eef1f3')
    put(x,.75,7.4,1.5,15.2,.8,'eef1f3')
    push(world(site,[(x-2.7,3.1,D/2-.4),(x-2.7,3.1,D/2-5.6),(x-2.7,15,D/2-5.6),(x-2.7,15,D/2-.4)]),[[0,1,2],[0,2,3],[2,1,0],[3,2,0]],'dfe5ea',1)
    side=wall(site,b,'-x')
    window(side,6,7.4,8,7.2,BROWN,3,0)
    # Mesh gap between the wall and the raised roof, then the roof sheet rising to the back.
    at=lambda z:H+3.4+RISE*(D/2-z)/D
    put(0,-.4,W,.3,H,3,'aeb3b0')
    for u in np.arange(-W/2+.4,W/2,1.6):put(u,-.15,.12,.12,H,3,'7a7f7d')
    for u in np.linspace(-W/2+.4,W/2-.4,6):put(u,0,.6,.7,H,3.2,STEEL)
    for y in (H,H+2.8):put(0,.05,W,.6,y,.5,STEEL)
    for e in (-1,1):
        q=[(e*(W/2-.3),H,D/2-.4),(e*(W/2-.3),H,-D/2+.4),(e*(W/2-.3),at(-D/2),-D/2+.4),(e*(W/2-.3),at(D/2),D/2-.4)]
        push(world(site,q),[[0,1,2],[0,2,3],[2,1,0],[3,2,0]],'9da29f',1)
        for z in np.linspace(-D/2+.6,D/2-.6,6):bar(site,(e*W/2,H,z),(e*W/2,at(z),z),.28,STEEL)
    b(0,-D/2+.5,W,1,H,3.3+RISE,CREAM)
    z0,z1=-D/2-2.5,D/2+3.2
    sheet(site,[(-W/2-2.5,at(z0),z0),(W/2+.6,at(z0),z0),(W/2+.6,at(z1),z1),(-W/2-2.5,at(z1),z1)],.45,'5a4c49')
    for u in np.arange(-W/2-2,W/2+.6,2.2):bar(site,(u,at(z0)+.55,z0),(u,at(z1)+.55,z1),.16,'75655f')
    for u in (-29.5,-19.5,-9.5,.5,22.5,29.5):bar(site,(u,H+.3,D/2+.3),(u,at(z1)-.1,z1-.3),.22,STEEL)
    # Sign as recorded, with the campus star.
    sx=11.5;put(sx,1,19,.5,H-.3,4.3,GREEN)
    words(site,'AUTOMATION AND INCUBATION CENTER',sx+1.7,H+2.15,D/2+1.35,1,14.2,1.3,'ffe94a')
    words(site,'THAPATHALI CAMPUS',sx+1.7,H+.65,D/2+1.35,1,7,.85,'ffffff')
    for turn,tint in ((0,'d9483b'),(np.pi,'4a62b8')):
        push(world(site,[(sx-7.3+1.6*np.sin(turn+k*2*np.pi/3),H+1.85+1.6*np.cos(turn+k*2*np.pi/3),D/2+1.36+.03*(turn>0)) for k in range(3)]),[[0,2,1],[0,1,2]],tint,1)


def annex(site,b):
    """Taller room at the garden end: flat roof with a dark red edge, small windows and two white pipes."""
    W,D,H=site[2],site[3],site[5];put=wall(site,b,'+z')
    window(put,-3,11.2,4,3.2,BROWN,2,0);window(wall(site,b,'+x'),2,11.2,3,3.6,BROWN,1,0)
    b(0,0,W+5,D+5,H,1,'7a2f35');b(0,0,W+4.4,D+4.4,H+1,.25,'a9a49a')
    for a,c in ((5.4,6.6),(8.6,8.6)):bar(site,(c,1,D/2+1),(a,H+.4,D/2+1),.32,'e9ebea')


def transformer(site):
    """Transformer on a steel stand behind the annex"""
    x,z=43,-7
    def put(dx,dz,w,d,y,h,t):
        u,v=local(site,x+dx,z+dz);box(u,v,w,d,y,h,t,site[4],1)
    for a in (-4,4):put(a,0,.9,.9,.6,33,'4b5054')
    put(0,0,10,5,33.6,.6,'4b5054');put(0,0,7.5,4,34.2,6.4,'a7ab98')
    for a in np.linspace(-3.4,3.4,8):put(a,0,.3,5,34.8,5.2,'8c917f')
    put(0,0,8,4.5,40.6,.4,'8c917f')
    for a in (-2,0,2):put(a,0,.5,.5,41,1.9,'6b4335')


def yard(site):
    """Pale paving with yellow bands and red panels, conifers, and brick benches holding marigolds."""
    group('Robotics center yard')
    P=lambda x,z:local(site,x,z)
    edge=lambda x:np.interp(x,[-6,6,33,72],[37.5,45.5,65,60])
    front=site[3]/2+2.2
    surface([P(-6,front),P(-6,edge(-6)),P(6,edge(6)),P(33,edge(33)),P(72,edge(72)),P(72,front)],.62,'cfccc2',3)
    surface([P(60.5,8),P(60.5,front),P(72,front),P(72,8)],.62,'cfccc2',3)
    for x in (2,14,26,38,50,62):line([P(x,front+.5),P(x,edge(x)-1)],1.3,.7,'d3b36a',.03,3)
    for x in (8,20,32,44,56,67):
        for z in np.arange(front+4,edge(x-3)-5,11):line([P(x,z),P(x,z+4.5)],6,.7,'b8605a',.03,3)
    line([P(-6,edge(-6)-.5),P(6,edge(6)-.5),P(33,edge(33)-.5),P(72,edge(72)-.5)],1,.7,'b8605a',.03,3)
    # Clipped conifers and a flowering shrub on the grass, then two on the paving.
    for x,z,r,h in ((-26,36,2.3,8),(-16,36,2.6,9),(69,43,2,7),(24,56.5,2.7,9)):
        u,v=P(x,z);core(u,v,.4,.6,2);core(u,v,r,1.8,h*.35);core(u,v,r*1.12,1.8+h*.35,h*.65);nature.trunk(u,v,.6,1.8,.35);nature.conifer(u,v,1.3,r*1.1,h+.5)
    u,v=P(-21,36);core(u,v,1.9,.7,4.4);core(u,v,2.3,5.1,1.6);nature.shrub(u,v,.6,2.2,6,('4d7f3f','62934a'),5)
    for k in range(7):q=(u+2.1*np.cos(k*.9),v+2.1*np.sin(k*.9));core(u+2*np.cos(k*.9),v+2*np.sin(k*.9),.4,3+k%3*1.1,.6);nature.blob([q[0],3.3+k%3*1.1,q[1]],[.4,.32,.4],'c43a63',nature.PETAL,None,3,7)
    # Two brick benches facing the lawn: one across the paving's edge, one with its back to the street wall
    from campus.grounds import garden
    rng=np.random.default_rng(1475)
    for x,z,l,a in ((997,865.5,15,-83.7),(970,869.5,20,7.9)):garden.bed(x,z,l,a,rng,box,0)
