"""Build the campus model. Run it through build.py in the project root.

Coordinates follow the campus plan: x runs right, z runs down, y is up. One plan unit is about 0.16 m, unverified.
"""
from campus.buildings import details
from campus.buildings import map_fronts
from campus.buildings import makerspace
from campus.buildings import garage
from campus.buildings import robotics
from campus.grounds import roads
from campus.core.primitives import *
import cv2 as cv
sites={}
bike_bounds=[]
carpark_bounds=[]
LIBRARY=(469,437,146,40,-88,49)
D_BLOCK=(697,468,214,160,-63.5,29)
# The wall is straight from the guard post to the F Block side corner. The board and official plan draw a step there.
OUTLINE=[(173,355),(321,326),(440,322),(740,251),(747,235),(907,200),(1120,156),(1254,244),(1347,317),(1083,893),(791,852.5),(410,860),(421,553),(176,558)]
CORNER_TREE=(789,665)
APRON=[(1151-i*11,480+i*23) for i in range(7,12)]     # open concrete before the workshop shutters
MOVED={(1242,449):(828,416),(1028,231):(1046,212),(947,201):(1034,194),(1198,303):(830,800),(998,830):(980,833)}  # clear of the new fronts
def buildings():
    def add(n,title,site,style,levels,confidence='provisional',show=True,**roof):
        sites[n]=block(n,title,site,style,levels,confidence,show,**roof)
    add(1,'A · Workshop',(967,539,355,218,-63.7,34),'hall',1,'likely',doors=[(-1,2)])
    add(2,'Architecture',(1103.7,368.3,123,68,26.3,54),'red',3,'strong',gable_rise=9)
    add(3,'Auditorium',(1003,303,83,75,-63.7,43),'cream',3,'likely',doors=[(-1,1)])
    add(5,'C · Administration',(1143.5,245.8,151,56,26,38),'ivory',2,'likely')
    add(6,'Garage',(1256,311,87,69,30,25),'cream',1,'strong',narrow=[garage.DOOR])
    add(7,'Canteen',(1269,445,108,29,-65,16),'cream',1,'student confirmed',doors=[(-1,4),(-1,1)])
    add('7a','Service annex',(1302,370,56,33,-65,20),'muted',1,show=False)
    add(8,'F · Drawing',(1152,702,145,30,114,23),'red',1,'likely',gable_rise=5)
    add(9,'09 · Robotics and Automation Center',(1083,814,61,61,114,18.6),'ivory',1,'student confirmed',narrow=[robotics.DOOR])
    add('9a','Robotics annex',(1049.9,848.0,28,31,114,25.5),'muted',1,show=False)
    add(11,'B · Civil',(645,663,96,88,-63.5,66),'ivory',3,'probable',gable_rise=9)
    # Outlines of the parts below come from the official plan, fitted to the model.
    add('11e','Entrance ridge',(599.5,714.1,36,120,-63.5,74),'cream',3,'probable',show=False)
    add('11a','Courtyard west',(541,634,85,44,-63.5,58),'cream',3,show=False,gable_rise=7)
    add('11b','West block',(487,678,88,80,26.5,78),'cream',4,show=False,gable_rise=10)
    add('11c','Courtyard north',(558,588,132,34,26.5,26),'muted',1,show=False,doors=[(-1,4)],
        narrow=[(-1,*t) for t in map_fronts.TOILETS])
    add('11d','Lower annex',(566,748,70,43,26.5,52),'cream',3,show=False)
    add(12,'D Block',D_BLOCK,'cream',1,'student confirmed',
        gable_rise=28,doors=[(1,3),(1,7)])
    add(13,'E Block',(833,325,135,85,-63.5,87),'brick',4,'strong',doors=[(1,3)],sill=10)
    add('13a','E Block wing',(731,320,101,55,26.5,87),'brick',4,'strong',show=False)
    add(14,'Library',LIBRARY,'brick',2,'strong')
    add(15,'15 · Materials lab',(542,315,197,35,-10,27),'lab',1,'board label',gable_rise=6,narrow=[makerspace.LAB_DOOR])
    add('15a','G · Makerspace',(527,346,133,21,-8,22.4),'ivory',1,'strong',narrow=[makerspace.DOOR])
    add(16,'H · Research',(237,451,97,80,-91,65),'red',3,'strong')
    add('16a','Service wing',(239,513,24,21,-91,21),'muted',1,show=False)
    from campus.buildings.photo_fronts import shrine, tennis
    shrine()
    from campus.buildings.map_fronts import e_stair, steel_stair
    e_stair(sites[13]);steel_stair(sites[1])
    from campus.buildings import library_back
    library_back.stairs(sites[14])
    group('Transformer behind the robotics annex')
    robotics.transformer(sites[9]);robotics.yard(sites[9])
    group('Wash basin and water points')
    from campus.grounds import campus_walk
    campus_walk.canteen_sinks(sites[6]);campus_walk.water_points(sites)
    campus_walk.workshop_passage(sites)
    campus_walk.bamboo_shelter(sites[8]);campus_walk.generator(sites[5])
    group('A street edge · workshop detail')
    for i in range(2,5):      # the first bays are shutters
        x,z=local(sites[1],-138+i*69,111)
        box(x,z,20,3,3,15,'743d2e',-63.7,1)
    # Bins by the notice panel, and a tree in a round green planter at the corner.
    for t,c in ((-143,'2f9a49'),(-139.6,'c22536')):
        x,z=local(sites[1],t,-114);box(x,z,2.6,2.6,2.6,4.6,c,-63.7,1);box(x,z,.4,2.9,1.2,6.4,'3b4042',-63.7,1)
    campus_walk.apron(sites[1])
    x,z=CORNER_TREE
    disk(x,z,6.2,.9,3.6,'1f7a57',16,1);disk(x,z,5.6,4.5,.2,'6f6a45',16,1)
    from campus.grounds import garden
    garden.draw()
    group('Library porch')
    def porch(out,w,d,y,h,c):
        box(*local(sites[14],-10,20+out),w,d,y,h,c,-88,1)
    porch(4,23,8,22.25,.53,'acb9b5')
    porch(7.9,23,.34,21.95,.56,'81928d')
    for i in range(3):
        porch(6.5-i*2.45,20,2.48,.72,.77+i*.74,'197754')
        porch(6.5-i*2.45,20,2.48,1.49+i*.74,.12,'c4c3ae')
    from campus.grounds.gate import entrance
    entrance()
    tennis()
    group('Campus emblem, podium and map board')
    from campus.buildings.facades import monument
    monument(sites[1])
    from campus.grounds import workshop_green
    workshop_green.draw(sites[1])
    from campus.grounds import e_back
    e_back.draw(sites['13a'],sites[13])
    from campus.buildings import pavilion
    pavilion.draw()
    from campus.art import street_murals
    street_murals.draw()
    from campus.grounds import bike_parking
    bike_bounds[:] = bike_parking.draw()

def grounds():
    group('Campus grounds · estimated boundary')
    outline=OUTLINE
    from campus.grounds import verge
    verge.cut(outline)
    group('Context · perimeter streets')
    line([(160,900),(490,888),(785,885),(1100,928.5)],37,-3,'9c9f99',.8,0,True)
    line([(1093,909),(1430,170)],32,-3,'9c9f99',.8,0)
    line([(164,281),(603,213),(771,169),(935,146)],35,-3,'82b7b6',.8,0,True)
    roads.draw()
    verge.draw()
    garage.yard()
    from campus.grounds import car_park
    carpark_bounds[:] = car_park.draw(LIBRARY,D_BLOCK)
    # Only the adjacent lots and gardens are suggested, no navigation graph.
    group('Garden borders and lanes')
    for x,z,w,d,a in [(1111,550,184,12,-63.7)]:
        box(x,z,w,d,.8,1.8,'447b62',a)
        box(x,z,w-2,d-2,2.6,.65,'8ba359',a)
    from campus.grounds import court
    court.draw()

def perimeter():
    from campus.buildings.facades import boundary
    boundary(OUTLINE,sites)
    from campus.grounds import study
    study.draw()
    details.draw(sites)
    from campus.grounds import finishes
    from campus.grounds import water_details
    from campus.grounds import ground_finish
    from campus.grounds import neighbours
    finishes.draw(sites)
    water_details.draw(sites)
    ground_finish.draw()
    neighbours.draw()

# Muted leaf greens.
TONES={'458461':'4c7343','397a5a':'446b41','618e52':'628346','718f46':'708a45','47755a':'4d6f45'}

def planting():
    from campus.grounds import court
    from campus.grounds import bike_parking
    from campus.core import nature
    from campus.buildings.pavilion import CLEARED
    group('Schematic planting')
    rng=np.random.default_rng(41)
    sites_trees=[(195,z) for z in range(361,400,21)]+[(281,z) for z in range(370,542,43)]
    sites_trees+=[(1242-i*13,449+i*29) for i in range(11)]
    sites_trees+=[(1151-i*11,480+i*23) for i in range(12)]
    sites_trees+=[(847+i*20,221-i*4) for i in range(6)]+[(640,823),(665,834),(431,758),(412,331),(825,760),(913,808),(941,821),(1198,303),(1028,231),(998,830)]
    sites_trees=[MOVED.get(p,p) for p in sites_trees]+[CORNER_TREE]
    for x,z in sites_trees:
        r=float(rng.uniform(7.8,13.1));h=float(rng.uniform(14,24))
        tone=rng.choice(['458461','397a5a','618e52','718f46','47755a'])
        if (x,z) in ((825,760),(913,808),(941,821),(830,800)) or (x,z) in CLEARED or (x,z) in APRON or (x,z)==(828,416) or (x,z) in court.TREES or (x,z) in bike_parking.CLEARED:     # the real tree stands in D Block's planter
            continue
        beside_study = (x,z) in ((1203,536),(1190,565),(1177,594),(1164,623))
        if beside_study:
            x,z=x-6,z-3
            h=max(23,h)
            r=min(9,r)
        disk(x+4,z-5,r*1.12,.88,.09,'829364',10)
        core(x,z,1.25,1,h)
        if beside_study:
            core(x,z,1.31,1,3);core(x,z,1.3,4,3)
        core(x,z,r*.43,h-7,7)
        nature.tree(x,z,1,h,1.15,r*1.06,r*1.5,(TONES[str(tone)],'6b8a4a',TONES[str(tone)]),
                    ((0,3,'953e38'),(3,6,'eee8dc')) if beside_study else ())
    for x,z in [(966,828)]:
        core(x,z,6,.92,4)
        nature.shrub(x,z,.92,6,5.4,('638f4e','557f45'),6)
def draw():
    grounds();buildings();perimeter();planting()

if __name__=='__main__':
    draw();save()
