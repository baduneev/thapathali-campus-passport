"""Car parking: Library bays, central car row and the motorcycle strip behind D Block.

Dimensions and occupancy are approximate. All vehicles are generic, with blank plates.
"""
import numpy as np
from campus.core import primitives as P
from campus.grounds.vehicles import car as vehicle, two_wheeler as bike

WHITE='f5f2e6'
YELLOW='e8c477'


def draw(lib,d):
    P.group('Car parking · Library and rear of D Block')
    P.label('Car parking',544,439,24)
    P.surface([(488,359),(672,329),(568,552),(482,535)],.66,'777f7c',3,.44)     # the same tarmac as the lane
    bounds=[]
    def line(a,b,tint=WHITE,w=.68):
        P.line([a,b],w,.71,tint,.05,3)
    def L(u,v):
        return P.local(lib,u,v)
    def D(u,v):
        return P.local(d,u,-80-v)
    # Retain the opening opposite the Library steps.
    for u in (-70,-54,-38,-22,2,18,34,50,66):
        line(L(u,30),L(u,62))
    for a,b in ((-70,-22),(2,66)):
        line(L(a,62),L(b,62))
    for u in range(-68,70,7):
        if abs(u+10)>11:
            line(L(u,29),L(u+4,29),YELLOW)
    for u,c,style in [(-62,'43464c','suv'),(-46,'c0c7c6','suv'),
                      (-30,'854540','compact'),(10,'e9ece8','compact'),
                      (26,'a8b2bc','compact'),(42,'d8dbd6','suv'),(58,'713633','sedan')]:
        bounds.append(vehicle(*L(u,46.6),2,c,style))
    # Centre island. The blue hatchback and the Library row face the same way.
    for z in range(390,487,16):
        line((551,z),(582,z))
    for x in (551,582):
        line((x,390),(x,486))
    for j,(c,style) in enumerate([('6796b4','compact'),('ac303d','suv'),
                                  ('c4cacf','compact'),('e7dfcf','compact'),
                                  ('899499','suv'),('dce2e0','suv')]):
        bounds.append(vehicle(566.5,398+16*j,0,c,style))
    for z in range(385,526,20):
        line((542,z),(542,z+10),WHITE,.83)
    # Drain along the Makerspace walk. Keep the signed doorway accessible.
    for a,b in [(496,527),(544,594)]:
        z=lambda x: 373-.14*(x-496)
        line((a,z(a)),(b,z(b)),'414844',1.44)
        line((a,z(a)+2),(b,z(b)+2),YELLOW)
    # Narrow bays and motorcycles facing the rear window grilles.
    line(D(-99,3),D(102,3),'bcbab0',2)
    line(D(-54,21),D(88,21))
    for i in range(21):
        u=-53+i*7
        line(D(u,5),D(u,21),WHITE,.46)
        if i in (0,6,13,18,20):
            continue
        x,z=D(u+3.5,13)
        angle=26.5+(i%5-2)*3
        bike(x,z,angle,['913b33','323847','2d3038','394e79'][i%4],i%3==0,
             '292e35' if i%2 else None)
        bounds.append((x,z,11.9,3.65,angle))
    return bounds
