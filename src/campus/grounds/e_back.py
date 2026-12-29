"""Paved yard and bench behind E Block, on the river side.

The official plan shades the whole strip from the lab end past the inner corner. Bench, gate and balcony
spacing is an estimate.
"""
import numpy as np
from campus.core import primitives as P
from campus.grounds import roads
from campus.grounds import workshop_green

YARD=[(646,277.5),(739.5,254.5),(747,238),(832,219),(846,228),(838,250),(833,325),(740,340),(700,325),(673.5,331),(650,331)]
BENCH=6     # the bench the walk's place looks at


def at(wing,u,d):
    """u runs along the wing's river wall, d out from it."""
    return P.local(wing,u,-wing[3]/2-d)


def draw(wing,east):
    P.group('E Block · back yard')
    P.surface(YARD,.87,'b9b7ac',3,.87)     # just over the building's own ground pad
    # Shrinkage joints in the concrete, on a grid square to the wing.
    for along in (True,False):
        for a in np.arange(-84,140,14):
            s=np.arange(-84,140,1.);q=np.array([at(wing,*((v,a) if along else (a,v))) for v in s])
            keep=roads.inside(q,YARD)
            for i,j in roads.runs(keep):
                if j-i>1:roads.strip(q[[i,j-1]],-.1,.1,.91,'979589')
    def seats(site,places):
        def slab(u,d,w,depth,y,h,tint):P.box(*at(site,u,d),w,depth,y,h,tint,site[4])
        def detail(u,d,w,depth,y,h,tint):
            x,z=at(site,u,d);P.push((P.cube*[w,h,depth])@P.axis(site[4])+[x,y+h/2,z],P.ct,tint,3)
        for u in places:workshop_green.bench(slab,detail,u,6.5)
        return slab,detail
    # Dark grille gates meet at a white post in the inner corner, with open balconies above.
    for site,places,a,b in ((wing,(-26,-10,BENCH,22),37,48.6),(east,(9,25,41,57),-11.6,0)):
        slab,detail=seats(site,places);m,w=(a+b)/2,b-a
        slab(m,1.6,w,.5,.95,27,'2a2423')
        for u in np.linspace(a+.3,b-.3,11):detail(u,2,.28,.3,.95,27,'54433d')
        for y in (6,12.5,19,25.5):detail(m,2,w,.3,y,.4,'54433d')
        for y in (49.5,68.7):
            detail(m,2.5,w,.6,y+4.6,11,'37322f');detail(m,2.9,w,1,y,5,'a5533c');detail(m,3,w,1.2,y+5,.5,'d8cbb8')
    slab(-13.4,2.6,2.6,2.6,.95,27,'eeeade')
