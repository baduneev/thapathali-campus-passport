"""Fittings at the water points and wash stands.

Dimensions and plumbing routes are estimated. All geometry is visual only.
"""
import numpy as np
from campus.core import primitives as P
from campus.buildings.details import Face
from campus.grounds.campus_walk import trim
from campus.core.nature import lathe, GLOSS

STEEL, LIGHT, DARK = '95a6ae', 'd6dfe2', '434e53'


def fountains(site, side, center, count, width):
    f = Face(site, side)
    b = f.block
    # Existing taps were partly buried by the painted wall. Bring the whole
    # tile face forward and leave space in the old trough for the outlets.
    b(center, 1.05, 5.55, width, 1.25, 5.65, 'adb4b4')
    pitch = width / (count + 1)
    for i in range(count + 1):
        u = center + (i - count / 2) * pitch
        for j, tint in enumerate(('d4d2c7', 'e4e4df', 'ecece6')):
            b(u, 1.69, 5.57+j*1.88, pitch-.038, .05, 1.84, tint)
    b(center, 3.47, 5.55, width+.5, .55, .33, '85888a')
    for s in (-1, 1):
        b(center+s*(width/2-.03), 2.45, 5.55, .56, 1.55, .33, '888a89')
    # Alternate upright and transverse stone insets on the apron.
    for row in range(3):
        for i, u in enumerate(np.arange(center-width/2+.2, center+width/2, .52)):
            if (i+row) % 2:
                b(u, 3.73, 4.28+.43*row, .15, .052, .35, '777d7e')
    f.line([(center, 2.2, 4.24), (center, 2.2, 3.7),
            (center, 2, 3.45), (center, 1.4, 3.45),
            (center, 1.3, 3.18), (center, 1.3, .85)], .17, 'a8a99e')
    for i in range(count):
        u = center + (i-(count-1)/2)*width/(count+.3)
        # Chrome escutcheon, bib tap, cross handle and waste.
        f.line([(u,1.7,7.65),(u,1.81,7.65)], .255, STEEL, 10, GLOSS)
        f.line([(u,1.8,7.65),(u,2.04,7.65),(u,2.15,7.51),(u,2.15,7.05)], .12, LIGHT, 8, GLOSS)
        f.line([(u,2.15,7.07),(u,2.15,7.22)], .15, STEEL, 8, GLOSS)
        f.line([(u,2,7.7),(u,2,7.98)], .08, STEEL, 6, GLOSS)
        f.line([(u-.24,2,7.98),(u+.24,2,7.98)], .075, LIGHT, 6, GLOSS)
        f.line([(u,2.15,5.57),(u,2.15,5.61)], .21, STEEL, 8, GLOSS)
        f.line([(u,2.15,5.61),(u,2.15,5.63)], .12, '21292c')
        if count != 2 or i == 0:
            b(center if count == 2 else u, 1.55, 11.15, 1.65, .24, .5, '37675b')
    return f


def plumbing(sites):
    arch = fountains(sites[2], '+x', -28.8, 2, 8.6)
    x, _, z = arch.at(-30.7, 3.45, 5.88)
    lathe(x, z, 5.88, [(.19,0),(.26,.45),(.21,.45),(.17,.08)], '31ac76')
    civil = fountains(sites[11], '+x', -40.1, 3, 7)
    civil.line([(-43.94,1.5,.92),(-43.94,1.5,14.2)], .23, 'd3c7a2', 8)
    for y in (2.9, 7.7, 12.6):
        civil.line([(-43.94,1.5,y),(-43.94,1.5,y+.19)], .275, 'b5a580', 8)
    d = fountains(sites[12], '+z', 86.8, 4, 11.4)
    # Green garden hose on the concrete around the tree
    route = [(94.8,3),(92.4,3.9),(90.2,5.7),(89.7,8.4),(90,12.7),
             (89,15),(86.6,15.6),(83.2,14.5),(80.1,12),(76,10.9),
             (73.4,11),(69.8,12.9),(69,14.1),(69.4,15.1),(71.7,15.3)]
    d.line([(u,v,.57) for u,v in route], .104, '3f895d', 7)
    d.line([(71.45,15.28,.57),(71.86,15.31,.57)], .13, 'ac9b6d')
    d.line([(95.2,1,5.1),(95.2,1,7.4),(94.91,1,7.65),(92.4,1,7.65)], .13, 'd3d0b8')
    d.line([(95.2,1.3,1.4),(95.2,7.4,6.9)], .105, '8d5446')


def washstand(site):
    """Sink bowls, taps and pipes of the canteen handwashing station."""
    f = Face(site, '+x')
    b = f.block
    c = site[3]/2 - 8.8
    for u in (c-5.1, c, c+5.1):
        for offset in (-1.05, 1.05):
            z = u+offset
            # Raised rolled lips and a darker inner floor suggest depth
            # without punching through the base model's existing countertop.
            b(z, 1.75, 5.64, 1.76, 1.46, .013, '66737a')
            for s in (-1, 1):
                b(z+s*.88, 1.75, 5.61, .08, 1.52, .18, LIGHT)
                b(z, 1.75+s*.74, 5.61, 1.7, .075, .18, STEEL)
            f.line([(z,1.7,5.65),(z,1.7,5.68)], .19, LIGHT, 8, GLOSS)
            f.line([(z,1.7,5.68),(z,1.7,5.69)], .115, DARK, 8)
        f.line([(u,.65,7),(u,1.4,7),(u,1.63,6.93),(u,1.7,6.8),(u,1.7,6.55)], .115, LIGHT, 8, GLOSS)
        f.line([(u-.31,.65,6.2),(u+.31,.65,6.2)], .085, STEEL, 6, GLOSS)
    for s in (-1, 1):
        b(c-1.6+1.35*s,.39,8.48,.13,.14,4.24,'272d31')
        b(c-1.6,.39,10.54+2.06*s,2.65,.14,.12,'272d31')
    for i in (0, .48):
        f.line([(c-2.8+i,.365,9.6),(c-1.15+i,.365,12.48)], .043, 'd3e4e5')
    b(c+1.4,.68,9.08,.44,.08,.45,'91a4b3')
    b(c+1.4,.5,8.36,.26,.24,.25,DARK)
    b(c+3.1,1,5.5,1.3,.82,.2,'49a754')
    b(c+3.1,1,5.7,.72,.45,.19,'f1efce')
    x, _, z = f.at(c+4.3,.98,5.5)
    lathe(x,z,5.5,[(.26,0),(.27,.82),(.13,1),(.13,1.24)],'7caf7e',GLOSS)
    b(c+4.44,.98,6.74,.53,.16,.1,LIGHT)


def hall(site):
    """Counter, blue jars and suspended fluorescent fittings"""
    t = trim(site)
    w, d, _, h = site[2:]
    kitchen = -w/2+3+5*(w-6)/round(w/15)-.1
    for x in (-41,-20,1,18):
        underside = h-.75+(d/2+5)*3.7/(d+6)
        for s in (-1,1):
            t(x+s*2.1,0,.075,.075,17.04,underside-17.04,DARK)
        t(x,0,5.6,.72,16.86,.2,'89949a')
        for z in (-.18,.18):
            t(x,z,5.35,.22,16.64,.22,'f4fff9')
    # Water stand against the back wall outside the central aisle.
    x = kitchen-3.4
    t(x,10.6,3.05,5.8,5.5,.28,'303738')
    for s in (-1,1):
        for q in (-1,1):
            t(x+s*1.28,10.6+q*2.65,.18,.18,3.1,2.4,'303738')
        u,v = P.local(site,x,10.6+s*1.3)
        lathe(u,v,5.78,[(.95,0),(1.06,.18),(1.06,.52),(.99,.6),(.99,1.95),
                        (1.06,2.04),(1.06,2.38),(.98,2.55),(.4,2.99),(.33,3.26)],'428ac2',GLOSS)
        lathe(u,v,9.04,[(.37,0),(.37,.26)],'225894',GLOSS)
    u,v = P.local(site,kitchen-1.6,-8.5)
    lathe(u,v,3.1,[(.84,0),(1,2.75),(1.08,2.75),(1.08,3),(.92,3),(.9,2.7)],'b73330')
    for y in (8.93,10.4,11.87):
        t(kitchen-.47,.55,.14,13.1,y,.1,DARK)
    for i,z in enumerate((-5.2,-4.35,-3.5,-2.65,2.8,4.1,5.4)):
        u,v = P.local(site,kitchen-1.15,z)
        r = .31 if i<4 else .52
        lathe(u,v,7.6,[(r*.82,0),(r,.79),(r*1.08,.83),(r*.91,.83),(r*.82,.2)],STEEL,GLOSS,10)
        if i>=4:
            lathe(u,v,8.44,[(r,0),(r,.08),(.14,.18),(.14,.29)],LIGHT,GLOSS,10)
    t(kitchen-1.16,.1,1.2,2.95,7.6,.16,'248a40')
    for s in (-1,1):
        t(kitchen-1.16,.1+1.4*s,1.2,.13,7.76,.8,'40bb55')
        for y in (7.81,8.12,8.46):
            t(kitchen-1.16+s*.55,.1,.1,2.84,y,.1,'40bb55')
        for z in np.arange(-1.12,1.45,.36):
            t(kitchen-1.16+s*.55,z,.1,.08,7.76,.8,'40bb55')


def draw(sites):
    P.group('Water points · taps, stone and plumbing')
    plumbing(sites)
    P.group('Canteen · washstand, jars, counter and fluorescent strips')
    washstand(sites[6])
    hall(sites[7])
