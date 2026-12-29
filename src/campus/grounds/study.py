"""Open study shelter beside F Block.

Local u follows the boundary wall toward F Block. v points from the mural to the trees.
Dimensions and furniture counts are estimates.
"""
import math
import numpy as np
from campus.core import primitives as P

ANGLE = math.degrees(math.atan2(576,-264))
FRAME = (1347-283*264/576,600,0,0,ANGLE,0)
STEEL = '293237'

def point(u,v):
    return P.local(FRAME,u,v)

def box(u,v,w,d,y,h,tint):
    P.box(*point(u,v),w,d,y,h,tint,ANGLE)

def beam(a,b,size,tint=STEEL):
    # Rectangular steel sections between two local (u,height,v) points.
    delta = np.subtract(b,a)
    side = np.cross(delta,[0.,1.,0.])
    side *= size/np.linalg.norm(side)
    up = np.cross(side,delta)/np.linalg.norm(delta)
    vertices = (P.cube @ np.array([delta,up,side]) + np.add(a,b)/2) @ P.axis(ANGLE)
    P.push(vertices+[FRAME[0],0,FRAME[1]],P.ct,tint,3)

def desk(u,v,length):
    box(u,v,4.6,length,5.32,.45,'44494b')
    box(u,v,4.68,length+.08,5.77,.09,'67676a')
    box(u,v,.34,length-.5,2,.35,STEEL)
    for s in (-1,1):
        end = v+s*(length/2-.65)
        for side in (-1,1):
            beam((u+side*2.1,5.32,end),(u-side*2.2,1,end),.31)
        seat=u+s*4.7
        box(seat,v,2.1,length,3.45,.44,'854b36')
        for j in (-1,1):
            box(seat+j*.52,v,1.01,length,3.89,.1,'ad694c')
        box(seat,v,.27,length-.65,1.82,.27,STEEL)
        for j in (-1,1):
            for k in (-1,1):
                z=v+j*(length/2-.67)
                beam((seat+k*.95,3.45,z),(seat-k*.95,1,z),.24)
    box(u,v,11.7,length,1.003,.01,'a19a8b')

def mural():
    from campus.art import study_mural
    study_mural.draw(P.axis(ANGLE),[FRAME[0],0,FRAME[1]],box)

def draw():
    P.group('Study shelter')
    P.label('Study shelter',*point(0,19),29)
    mural()
    box(-24,19,118,34,.3,.64,'a59e92')
    for j in range(10):
        for i in range(20):
            box(-80.05+i*5.9,3.7+j*3.4,5.83,3.34,.94,.06,
                ('d0cabe','c7c1b6','d8d0c3','ccc7bf')[(i*7+j*j+i*j)%4])
    for u in (-19,0,19):
        desk(u,9,10.3)
        desk(u,29,12)
    # Cantilever trusses land on a central line of columns with concrete shoes.
    for u in (-28,-9.5,9.5,28):
        box(u,16.25,2,2,1,2.5,'bcb5a7')
        box(u,16.25,1,1,3.5,16,STEEL)
        box(u,19,.6,34,15.45,.56,STEEL)
        for s in (-1,1):
            beam((u,19.6,19),(u,16,19+s*17),.55)
            beam((u,15.85,19+s*4),(u,18,19+s*8),.36)
        box(u,19,.41,.44,16,3.6,STEEL)
    for s in (-1,1):
        for d in (0,4,10,16.8):
            if d or s==1:
                box(0,19+s*d,61,.46,19.76-d*3.6/17,.44,STEEL)
        for d,e,tint in [(0,4,'c4e3e5'),(4,17,'acb3b1')]:
            pts=[(x,20.4-z*3.6/17,19+s*z) for x,z in [(-31,d),(31,d),(31,e),(-31,e)]]
            if s==1: pts.reverse()
            P.quad(np.array(pts)@P.axis(ANGLE)+[FRAME[0],0,FRAME[1]],tint,3)
        for x in range(-31,32):
            beam((x,19.57,19+s*4),(x,16.84,19+s*17),.155,'818c8e')
        box(0,19+s*17,62.3,.3,16,.94,'703b34')
        for x in (-31,31):
            beam((x,20.36,19),(x,16.8,19+s*17),.48,'754139')
    box(0,19,62.5,.9,20.31,.36,'69797a')
