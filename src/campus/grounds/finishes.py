"""Small decorative geometry seen at walking height. Dimensions and motifs are estimates.

Everything here uses push or curved, never the solid helpers. Entrances, railings and walking surfaces
keep their collision behaviour.
"""
import numpy as np
from campus.core import primitives as P
from campus.core import nature
from campus.buildings import pavilion
from campus.buildings import temple
from campus.grounds.campus_walk import trim
from campus.buildings.photo_fronts import bar, world


def carved_posts():
    """Relief pattern inferred from the carved timber silhouettes."""
    P.group('Brick pavilion · timber relief · approximate')
    site = pavilion.SITE
    put = trim(site)
    for x in (-12,-4,4,12):
        put(x,7.87,1.28,.11,4.6,3,'713e2e')
        put(x,7.96,1.04,.1,4.79,2.62,'915034')
        for s in (-1,1):
            for t in (-1,1):
                bar(site,(x+s*.45,6.1,8.05),(x,6.1+t*1.04,8.05),.084,'c27b4f')
            put(x+s*.74,8.19,.23,.14,14.49,1.09,'6a3727')
        put(x,8.11,.32,.15,5.9,.4,'d58d58')
        for i in range(-2,3):
            put(x+.24*i,8.22,.13,.23,14.96-.16*abs(i),.55,'83442b')
    for x in np.linspace(-12.65,12.65,31):
        put(x,8.45,.42,.43,15.99,.71,pavilion.DARK)


def channel(site, a, b, offset):
    """Flush dark channel with concrete lips and periodic short access grates."""
    put = trim(site)
    z = -site[3]/2-offset
    put((a+b)/2,z,b-a,1.65,.91,.04,'3d403b',3)
    for s in (-1,1):
        put((a+b)/2,z+s*.92,b-a,.24,.91,.16,'aaa89a',3)
    for x in np.arange(a+3,b-2,16):
        for u in np.arange(-1.5,1.6,.5):
            put(x+u,z,.22,1.78,.96,.09,'767b75',3)


def service_passage(site):
    """Broken paving stripes, hose and cage returns at C Block."""
    P.group('C Block · generator passage · approximate')
    put = trim(site)
    z = -site[3]/2
    put(0,z-8.35,site[2],16.7,.65,.24,'bab7aa',3)
    for x in range(-70,71,10):
        put(x,z-9.6,.1,14,.89,.025,'97978d',3)
    for i in range(14):
        for j in range(3):
            if (i,j) in ((1,1),(5,2),(11,0)):
                continue
            put(48+i*2,z-12-j,1.92,.92,.91,.03,'ac6651' if j!=1 else 'd8b269',3)
    channel(site,-74,74,2.2)
    path = [(7,1.1,z-15),(6,1.1,z-11),(7.5,1.1,z-8),(11,1.1,z-8),
            (12,1.1,z-11),(9,1.1,z-12),(5,1.4,z-11),(1,1.1,z-12),(-3,1.1,z-15)]
    nature.tube(world(site,path),.16,'427051',n=6)
    for x in (9,43):
        for u in np.arange(1.5,9,1.5):
            put(x,z-16.5-u,.11,.11,5.1,10,'713d36')
        for h in np.arange(6.4,15,1.5):
            put(x,z-21,.11,9,h,.11,'713d36')
    for x in np.arange(16,28,.85):
        put(x,z-18.43,.42,.18,6.2,3,'353f42')


def shutter_hardware(site):
    """Workshop shutters. Match the raised and lowered shutter edges."""
    P.group('Workshop · shutter tracks and latches · approximate')
    put = trim(site)
    z = site[3]/2
    span = (site[2]-6)/round(site[2]/23)
    for i,low in ((3,1),(5,12.4)):
        x = -site[2]/2+3+span*(i+.5)
        w = span-5.4
        put(x,z+1.89,w,.41,low,.39,'6c7475')
        for s in (-1,1):
            edge = x+s*(w/2+.15)
            put(edge,z+1.59,.55,.72,1,19,'919996')
            put(edge,z+1.96,.23,.08,1,19,'535d60')
            for y in (2.6,9.4,17.6):
                put(edge,z+2.06,.39,.18,y,.31,'c1c5be')
            u = x+s*w*.29
            for v in (-.6,.6):
                put(u+v,z+1.95,.14,.7,low+.61,.17,'485152')
            put(u,z+2.27,1.34,.15,low+.61,.17,'485152')
        put(x,z+1.97,.8,.34,low+.28,1.25,'767e7f')
        put(x,z+2.23,.43,.22,low+.46,.52,'b08a48')


def drawing_porch(site):
    """F Block entrance. Fixture geometry, no additional runtime lights."""
    P.group('F Block · porch and doors · approximate')
    put = trim(site)
    z = site[3]/2
    for x in (16.6,27.4):
        for y in (3.3,8.6):
            put(x,z+1.09,4.92,.13,y,4.34,'331f1c')
            put(x,z+1.18,4.48,.12,y+.2,3.94,'603830')
        for y in (4,9,14):
            put(x-3.25,z+1.13,.29,.26,y,1,'a39578')
        put(x,z+1.2,.23,.16,13.6,2.6,'392522')
        put(x+2.45,z+1.43,.18,.44,9.42,.18,'bcb69d')
        put(x+2.08,z+1.66,.93,.18,9.42,.18,'d4cbb3')
    for x in (20.2,23.8):
        put(x,z+6,.13,.13,17.53,3.56,'6c5951')
    put(22,z+6,5,.94,17.17,.4,'747774')
    put(22,z+6,4.6,.69,16.87,.33,'ffefce')


def library_stair(site):
    """Folded metal edges and bracing follow the existing helix."""
    P.group('Library · spiral stair metalwork · approximate')
    put = trim(site)
    z = site[3]/2
    def at(k,r,h):
        a = np.pi*(.5+k*2.1/15)
        return (47.5+r*np.cos(a),h,z+8.2+r*np.sin(a))
    for k in range(15):
        h = 2.2+k*22.2/15
        bar(site,at(k,3.7,h-.13),at(k+.92,3.7,h-.13),.14,'884739')
        bar(site,at(k,.4,h-.12),at(k,3.7,h-.12),.11,'8e5443')
        bar(site,at(k,3.7,h+2.41),at(k+1,3.7,h+2.41+22.2/15),.075,'6a3833')
        bar(site,at(k+.42,.37,h-1.05),at(k+.42,2.65,h-.1),.1,'543431')
    put(40,z+1.79,4.72,.13,32.9,5.26,'87999f')
    put(40,z+1.91,.26,.18,32.9,5.26,'e4e6df')
    put(42,z+1.88,.23,.33,30.8,1.3,'796c58')
    put(40,z+2.11,6.5,1.4,24.7,.9,'c0bfb3')


def draw(sites):
    temple.furnish()
    carved_posts()
    service_passage(sites[5])
    P.group('E Block · rear yard drainage · approximate')
    # Stop before the two corner gates and stay inside the paved yard.
    channel(sites['13a'],-46,35,3.25)
    channel(sites[13],1,63,3.25)
    shutter_hardware(sites[1])
    drawing_porch(sites[8])
    library_stair(sites[14])
