"""Court-facing side of the Research block and parking-facing side of the Library.

Visible surfaces only, in estimated plan units. No photo textures or interiors.
"""
import numpy as np
from campus.core.primitives import axis, disk, local, push
from campus.core.lettering import text_mesh


class Front:
    def __init__(self,site,b):
        self.site,self.b=site,b
        self.z=site[3]/2
        self.rotation=axis(site[4])
        self.origin=np.array([site[0],0,site[1]])

    def put(self,x,d,w,t,y,h,c):
        self.b(x,self.z+d,w,t,y,h,c)

    def plane(self,xy,indices,d,c):
        p=np.column_stack((xy,np.full(len(xy),self.z+d)))
        push(p@self.rotation+self.origin,indices,c,1)

    def lettering(self,x,y,d,w,h,text,tint='fff5dc'):
        xy,ids=text_mesh(text,x,y,w,h,'sans')
        self.plane(xy,ids,d,tint)

    def bond(self,l,r,bottom,top,d,base):
        # One quad per exposed brick. Batch each wall panel and leave narrow mortar gaps.
        rng=np.random.default_rng(round((l+125)*83+bottom))
        rows,cols=np.mgrid[0:int(np.ceil((top-bottom)/1.06)),0:int((r-l)/2.66)+2]
        x=l+cols.ravel()*2.66-(rows.ravel()%2)*1.33
        y=bottom+rows.ravel()*1.06
        x0,x1=np.maximum(x,l)+.048,np.minimum(x+2.66,r)-.048
        y1=np.minimum(y+1,top-.04)
        keep=(x1>x0+.08)&(y1>y+.08)
        xy=np.stack([x0,y,x1,y,x1,y1,x0,y1],axis=1)[keep].reshape(-1,2)
        n=len(xy)//4
        if not n:return
        indices=(4*np.arange(n)[:,None]+[0,1,2,0,2,3]).reshape(-1,3)
        self.plane(xy,indices,d,np.repeat(base+rng.integers(-10,11,(n,1)),4,axis=0))


def library(site,b):
    f=Front(site,b);p=f.put
    # Entrance centred at -10, on the axis of the existing steps. Keep the stair wall intact.
    edges=np.arange(-70,71,20)
    for i,(l,r) in enumerate(zip(edges,edges[1:])):
        x=(l+r)/2
        if i!=3:
            p(x,.43,20,.98,1,3.8,'19785a')
        for low,high in ((4.8,23),(24.8,47.8)):
            if (i,low)==(5,24.8) or (i,low)==(6,4.8):
                f.bond(l,r,low,high,.06,[181,97,70]);continue      # stair door, brick shaft
            if i==3:
                if low>20:f.bond(l,r,low,high,.06,[180,98,69])
                continue
            y,h=(7.35,12.7) if low<20 else (29,14.3)
            for a,c in [(low,y-.7),(y+h+.7,high)]:
                f.bond(l,r,a,c,.06,[181,97,70])
            p(x,.36,16.7,.9,y-.65,h+1.3,'eee9d9')
            p(x,.88,15.7,.28,y,h,'425861' if i%2 else '526670')
            p(x,1.06,15.7,.12,y+h*.75,h*.25,'657880')
            for u in (-3.95,3.95):
                p(x+u,1.22,.39,.26,y,h,'faf6e8')
            for v in (.19,.73):
                p(x,1.22,15.9,.27,y+h*v,.37,'fef8ee')
            p(x,.99,17,2.12,y-.78,.39,'dfdacc')
            if low<20:
                # Painted grilles stand clear of the glazing.
                for u in np.linspace(-7.6,7.6,9):p(x+u,1.51,.145,.19,y,12.7,'dfdbce')
                for v in np.linspace(.45,12.3,10):p(x,1.56,15.4,.17,y+v,.13,'ece6d7')
    for x in edges:
        p(x,1.15,2.35,2.48,3,44.7,'8e4635')
        f.bond(x-1.17,x+1.17,4.8,47.7,2.43,[174,85,57])
        p(x,1.32,2.54,2.82,1,3.8,'19785a')
    p(0,1.83,148,4,22.82,1.5,'e4d7c6')
    p(0,3.88,148,.43,23.25,1.24,'9b2f35')
    from campus.grounds import campus_walk
    campus_walk.library_end(site,b,p,f.bond)
    for x in (-51,49):
        p(x,1.75,.65,.72,4.85,42.8,'d2d3cc')
        for y in (10,21,33,44):p(x,1.79,.92,.92,y,.31,'827569')
    p(-10,2.12,18,.72,25.5,8.25,'107550')
    f.lettering(-10,31.33,2.56,15,1.36,'THAPATHALI CAMPUS')
    f.lettering(-10,27.94,2.56,15.7,2.86,'LIBRARY','ffe364')
    # A shadowed entry, blue lower wall, steel tracks, folded shutter and crossed upper grille.
    p(-10,-3.65,18,.25,3,19,'16292d')
    p(-10,-3.48,17,.15,3.05,5,'254d66')
    for x in (-18.2,-1.8):
        p(x,.45,.74,1.7,3,19,'393334')
        for dx in (-.43,0,.43):p(x+dx,1.34,.14,.19,3,16.4,'877669')
    for y in np.arange(20,22.8,.4):p(-10,.44,16.5,.75,y,.31,'adb5b4')
    for x in np.arange(-17.6,-3,1.42):
        for direction in (-1,1):
            a=x if direction>0 else x+1.37
            c=a+direction*1.36
            f.plane([(a,17),(a+.19,17),(c+.19,20),(c,20)],[(0,1,2),(0,2,3)],.59,'707973')
    for y in (17,19.88):p(-10,.74,16.5,.39,y,.24,'32363a')


def research(site,b):
    f=Front(site,b);p=f.put
    # Narrow upper windows and the short low row above the court. Projecting brick piers.
    p(0,.51,97,.9,2.95,2.4,'874334')
    for j,(y,h,w) in enumerate(((5.8,7.4,5.8),(19.2,14.2,5.5),(41,17.5,5))):
        for i,x in enumerate(np.linspace(-36,40,8)):
            p(x,.42,w+1,1,y-.45,h+.9,'78372b')
            p(x,.97,w,.28,y,h,'3b4043' if i%2 else '473e3e')
            p(x,1.15,.26,.16,y,h,'744939')
            for q in (.48,.82):p(x,1.18,w,.19,y+q*h,.26,'724738')
            p(x,1,w+1.5,2.15,y-.63,.36,'874638')
            if j==2:
                p(x-4.5,1.03,2.45,2.52,38.4,21.4,'ad513c')
    for bottom,top in ((13.9,18.5),(34.1,37),(59.3,64.8)):
        f.bond(-48,48,bottom,top,.07,[169,77,59])
    for y,d in ((37,4.2),(59.65,5.6)):
        p(0,d/2,100,d+.3,y,1.29,'e4ceba')
        p(0,d,100,.46,y+.54,.93,'923e32')
    for x in (-43,-21,1,23,45):
        p(x,1.34,.44,.56,3,33.8,'713b31')
        for y in (8,15,28,35):p(x,1.46,.68,.69,y,.35,'a36b53')
    p(0,1.31,91,.49,15,.44,'633c32')
    p(-29,2,24,.61,9,7.9,'36804b')
    f.lettering(-29,14.1,2.39,16.9,1.34,'THAPATHALI CAMPUS')
    f.lettering(-29,11.49,2.39,22,1.13,'DEPARTMENT OF APPLIED SCIENCES','ffeb99')
    p(-28,2.65,18,.57,53,5.4,'20704b')
    f.lettering(-28,55.7,3,16,1.38,'APPLIED SCIENCES')
    # Tower to the left, with ribbed water tanks. Height and depth are estimates.
    b(-55,24,20,32,1,67,'a84c39')
    b(-55,24,22,34,68,1.35,'d3bdaa')
    b(-55,24,22.3,34.2,68.9,.8,'894133')
    f.bond(-64.9,-45.1,3,67.8,.09,[166,77,56])
    for y in (6,27,47):p(-58,.42,3.4,.55,y,11.3,'392f31')
    p(-55,1.09,17.6,.57,53,7.2,'236d49')
    f.lettering(-55,57.64,1.45,15.3,1.4,'RESEARCH BLOCK')
    f.lettering(-55,55.13,1.45,8.36,1.22,'BLOCK H')
    for x in (-55,-9,34):
        p(x,1.4,.41,.58,23.1,11.5,'513d36')
        p(x,2.1,3.12,1.54,33.8,2.4,'373635')
        p(x,2.93,2.45,.21,34.18,1.61,'fff3d5')
    for x in (-60,-50):
        u,v=local(site,x,26)
        disk(u,v,4.5,69.68,8.7,'333940',16,1)
        for y in (70.35,72.44,74.53,76.62,78.12):disk(u,v,4.69,y,.38,'4b5158',16,1)
        disk(u,v,4.55,78.46,1.04,'363c44',16,1,.52)
        disk(u,v,1.97,79.5,.55,'21292c',12,1)
    for x in (-64.4,-45.7):p(x,.62,.51,.52,2,69.8,'c99c83')
