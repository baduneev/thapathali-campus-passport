"""Illustrative street edge outside the wall.

Railings, saplings and utility spans are approximations, not survey data. Street furniture borders the mural walk.
"""
import numpy as np
from campus.core import primitives as P

STEEL = '485852'


def box(x, z, w, d, y, h, tint, angle=0):
    P.push((P.cube * [w, h, d]) @ P.axis(angle) + [x, y+h/2, z], P.ct, tint, 3)


def rod(a, b, width, tint):
    start, end = np.array(a), np.array(b)
    along = end-start
    side = np.cross(along, [0, 1, 0])
    side *= width/np.linalg.norm(side)
    up = np.cross(side, along)/np.linalg.norm(along)
    P.push(P.cube @ np.array([along, up, side]) + (start+end)/2, P.ct, tint, 3)


def frontage(start, end, slope):
    def edge(x):
        return 874+(x-410)*slope if x < 625 else 866.5+(x-791)*slope
    for left, right in zip(np.linspace(start,end,4)[:-1],np.linspace(start,end,4)[1:]):
        for h in (3.5, 6.6):
            rod([left,h,edge(left)], [right-6,h,edge(right-6)], .48, STEEL)
        for x in np.linspace(left, right-6, 6):
            box(x, edge(x), .53, .53, .5, 6.4, STEEL)
        # Sapling within a welded square cage on the pavement margin.
        x = (left+right)/2
        z = edge(x)+2.25
        # Put the cage on the street side of the rail, clear of the mural walk.
        P.core(x,z,2.6,.5,9)
        box(x,z,4.45,4.45,-3.6,4.15,'736757')
        for dx in (-2,2):
            for dz in (-2,2):
                box(x+dx,z+dz,.17,.17,.5,9,'396451')
        for y in (3,6,9):
            for offset in (-2,2):
                box(x,z+offset,4,.18,y,.18,'396451')
                box(x+offset,z,.18,4,y,.18,'396451')
        box(x,z,.68,.68,.5,13,'715941')
        for dx,dz,y,r in [(-1,0,11,3.4),(1.5,1,12,2.8),(0,0,15,2.5)]:
            P.disk(x+dx,z+dz,r,y,4.6,'68864f' if dx else '819d60',6,top=.43)
    previous = None
    for x in np.linspace(start+5,end-10,3):
        z = edge(x)+.95
        P.box(x,z,1.6,1.6,-3.6,51.1,'918f83')
        box(x,z,.8,7,44,.7,STEEL)
        for offset in (-2.7,0,2.7):
            box(x,z+offset,.6,.6,44.7,1.2,'343e40')
        if previous is not None:
            for offset, height, sag in [(-2.7,46,2),(0,46,2.4),(2.7,46,2),(0,36,3.6)]:
                points = [[u,height-4*sag*t*(1-t),edge(u)+.95+offset]
                          for t,u in zip(np.linspace(0,1,7),np.linspace(previous,x,7))]
                for a,b in zip(points,points[1:]):
                    rod(a,b,.18 if height==46 else .38,'32393a')
        previous = x


def draw():
    original = P.object_name
    P.group('Street edge · distant ground')
    P.quad([[-1080,-3.5,-1280],[-1080,-3.5,2320],[2520,-3.5,2320],[2520,-3.5,-1280]],'aaa898',3)
    P.group('Street edge · railings, saplings and utilities')
    frontage(422,607,-.034)
    frontage(810,1066,.139)
    P.group(original)
