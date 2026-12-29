"""Approximate exterior details, in each building's own coordinates.

Two campus diagrams number the buildings differently. Keys here follow the 2D plan on the college website.
"""
import numpy as np
from campus.core import nature
from campus.core.primitives import push, local, disk, box, group, label, core
from campus.core.lettering import text_mesh
from campus.buildings import canteen
from campus.buildings import photo_fronts
from campus.buildings import map_fronts
from campus.buildings import makerspace
from campus.buildings import garage
from campus.buildings import robotics
from campus.grounds import campus_walk

WHITE='fff9e9'
WINE='8e3933'
GLASS='354953'
MINT='89b98f'
BRICK='b0563f'
PAINT={6:'f3e6c0',1:'f1dead',2:'f0e4bf',3:'fff2cf',5:'f4e6bf',7:'8ea0b0','7a':'ead08c',8:'b5332f',
       9:'f3e9d2','9a':'f3e6c8',11:'fff7e6','11a':'f3e2a4','11b':'f3e2a4','11c':'f3e2a4','11d':'f3e2a4','11e':'f7efd9',
       12:'f3ecdc',13:BRICK,'13a':BRICK,14:'b25b43',15:'d4b488','15a':'f3e6c0',16:'a75241'}

def walls(site,key,b,levels,doors,bays):
    if key==5:return photo_fronts.c_block(site,b)
    if key=='15a':return makerspace.front(site,b)
    if key==6:return garage.shell(site,b)
    if key==9:return robotics.center(site,b)
    if key=='9a':return robotics.annex(site,b)
    if key==15:makerspace.lab_end(site,b)
    if key==7:return canteen.hall(site,b,doors,bays)
    if key=='7a':return photo_fronts.canteen_annex(site,b)
    if key==12:return photo_fronts.d_block(site,b,doors,bays)
    if key==2:return campus_walk.architecture(site,b,bays)
    if key==8:return campus_walk.drawing_block(site,b)
    if key==11:return map_fronts.civil(site,b,bays)
    if key=='11e':return map_fronts.tower(site,b)
    if key==13:return map_fronts.e_block(site,b,doors,bays)
    if key=='13a':return map_fronts.e_wing(site,b,bays)
    if key=='11a':return map_fronts.yellow_wing(site,b,levels,{'-z':4,'+z':4,'+x':2})
    if key=='11b':return map_fronts.yellow_wing(site,b,levels,{'+z':3,'-x':4,'-z':3})
    if key=='11d':
        map_fronts.yellow_wing(site,b,levels,{'+z':3,'+x':2,'-x':2},True)
        return map_fronts.lean_roof(site,8)
    if key=='11c':map_fronts.corner_block(site,b)
    X,Z,W,D,angle,H=site
    level=(H-4)/levels
    even=(W-6)/bays
    B=key in ('11a','11b','11c','11d')
    pier=WINE if key in (1,2,8,12,14,16) else 'e5d4b2' if key==7 else WHITE
    # Signs are geometry. No source photograph, person or thumbnail enters the model.
    def sign(x,y,z,w,h,words,board='097452',ink='fff6cf'):
        s=1 if z>0 else -1
        b(x,z,w,.44,y,h,board)
        b(x,z+s*.25,w,.12,y,.15,'e6c678')
        letters,tri=text_mesh(words,0,0,w*.84,min(h*.52,w*1.3/len(words)),'sans')
        vx=[]
        for dx,dy in letters:
            u,v=local(site,x+dx*s,z+s*.34)
            vx.append((u,y+h*.5+dy,v))
        push(vx,tri,ink,1)
    def face(side,x,out,w,depth,base,height,tint):
        b(x,side*(D/2+out),w,depth,base,height,tint)
    def hedge(x,z,r):
        u,v=local(site,x,z)
        disk(u,v,r*1.1,.96,1.5,'48785d',10,3)
        disk(u,v,r*.86,2.46,.22,'725f47',10,3)
        core(u,v,.5,2.68,2.4);core(u,v,r*.76,4.2,r*.72);core(u,v,r*.93,4.2+r*.72,r*.78)
        nature.tube([(u,2.68,v),(u,5.2,v)],[.45,.35],'634528',nature.BARK)
        nature.blob([u,4.1+r*.76,v],[r*.98,r*.8,r*.98],'5d7f3f',nature.LEAVES,nature.seeded(u,v),5,10,.06)      # clipped round
    def pane(s,x,y,w,h,n,frame,grille=False):
        face(s,x,.32,w+.94,.84,y-.48,h+.99,frame)
        face(s,x,.74,w,.24,y,h,GLASS)
        # A transom, narrow vertical sash bars and a cooler strip of reflected sky.
        face(s,x,.89,w,.11,y+h*.76,h*.24,'587482')
        face(s,x,1.02,w+.25,.21,y+h*.74,.32,frame)
        for t in range(1,n):
            face(s,x+w*(t/n-.5),1.02,.31,.22,y,h,frame)
        if grille:
            for t in (.24,.5):face(s,x,1.09,w,.19,y+h*t,.19,'263538')
        face(s,x,.8,w+1.1,1.85,y-.62,.47,frame)
        for e in (-1,1):face(s,x+e*(w/2+.2),1.1,.5,.7,y-.2,h+.4,frame)
        face(s,x,1.1,w+.9,.7,y+h-.05,.5,frame)
    if key==14:
        from campus.buildings import library_back
        from campus.buildings import library_research as fronts_6a
        library_back.back_wall(site,b);library_back.roof(site,b)
        fronts_6a.library(site,b)
    if key==16:
        from campus.buildings import library_research as fronts_6a
        fronts_6a.research(site,b)
    for s in (-1,1):
        if key==14 or (key==16 and s==1):continue
        if key==3 and s==1:campus_walk.auditorium_side(site,b);continue
        span=even
        # The plinth band stops at each doorway.
        edge=-W/2-.4
        cuts=[(-W/2+3+even*(i+.5),even*.355) for t,i in doors if t==s]
        if key=='11c' and s==-1:cuts+=[(x,w/2) for x,w,_ in map_fronts.TOILETS]
        if key==15 and s==1:cuts+=[(makerspace.LAB_DOOR[1],makerspace.LAB_DOOR[2]/2)]
        for x,half in sorted(cuts):
            stop=x-half
            face(s,(edge+stop)/2,.31,stop-edge,1,2.93,2.2,MINT if key in (12,14,8) else 'ac9075')
            edge=x+half
        face(s,(edge+W/2+.4)/2,.31,W/2+.4-edge,1,2.93,2.2,MINT if key in (12,14,8) else 'ac9075')
        if key==12:
            for y in (H-3.4,H-2.22):face(s,0,.56,W+1,.68,y,.53,WINE)
        if key==1:
            face(s,0,1,W+4,3,H-5.8,6.8,'a24a38')
            face(s,0,2.1,W+4,1.4,H-6.5,.85,'69352e')
            for x in np.arange(-W/2+5,W/2-1,6.5):face(s,x,2.6,.67,.48,H-3.95,3.7,'692e2d')
        for j in range(levels):
            y=4+level*j
            if key==5:
                face(s,0,3.1,W+3,6.6,y+level-1.54,1.6,WHITE)
                if j:
                    for t in (1.6,3,4.6):face(s,0,5.8,W,.45,y+t,.36,'793937')
            if key==16:
                face(s,0,.55,W+.65,1.5,y+level-1,1,'743b31')
            for i in range(bays):
                if j==0 and (s,i) in doors or key==15 and s==1 and i>6:continue  # makerspace draws the visible end
                x=-W/2+3+span*(i+.5)
                if key==1 and s==1 and 0<i<6:
                    campus_walk.workshop_bay(site,b,i,x,span);continue
                if key=='11c' and s==-1:
                    if i==5:face(s,x,.65,span-2,1,y+level-6,2.7,'445b5b')  # map_fronts draws the rest
                    continue
                if key==1 and s==-1 and i==1:
                    # Cream panel right of the shutter
                    pane(s,x,22.4,span*.8,3.8,6,'692e2c')
                    sign(x+2,17.6,-(D/2+.7),7,2.7,'A-BLOCK','e6eaee','7391c0')
                    face(s,x+1,.7,9,.6,6.4,7,'5b1a2b')
                    face(s,x+1,1.02,8.4,.12,6.7,6.4,'a3103a')
                    continue
                if (key in (14,5,7,1,8) and i==bays//2 and not j and
                    (s==1 or key==7)):
                    w=span*.66;h=min(17,level*.77)
                    face(s,x,.56,w+1.6,1.4,3,h+1,'733d2e')
                    face(s,x,1.3,w,.27,3,h,'293f41')
                    for dx in (-.48,0,.48):face(s,x+dx*w,1.52,.35,.25,3,h,'bb9f7d')
                    face(s,x,1.6,w,.33,3+h*.79,.42,'cfb99c')
                    face(s,x,1.65,w+3,3.6,3+h+.8,.85,WHITE)
                    # No Canteen sign has been recorded. The Library sign is drawn below.
                    if key not in (7,14):
                        label={5:'ADMINISTRATION',1:'A BLOCK',8:'F BLOCK'}[key]
                        sign(x,3+h+1.7,s*(D/2+2.62),min(span*1.1,25),3.54,label)
                    continue
                if key==16:
                    for dx in (-.245,.245):
                        pane(s,x+dx*span,y+level*.18,span*.228,level*.66,2,'6d382f')
                    face(s,x,.77,span*.86,2.12,y+level*.85,.75,'b68971')
                elif key==5:
                    pane(s,x,y+level*.23,span*.59,level*.44,3,'674037')
                    face(s,x-span*.46,.68,span*.18,.72,y+level*.29,level*.38,'813931')
                else:
                    ww=span*(.92 if B or key==3 else .82)
                    frame='692e2c' if key in (1,2,7,15) else '6a6256' if key==3 else WHITE
                    pane(s,x,y+level*(.18 if key!=12 else .16),ww,level*(.60 if key in (1,12,14) else .57),
                         5 if B or key==1 else 4,frame,key in (1,8,12,14))
                    if (B and j<levels-1) or key in (2,7,8,14,15):
                        face(s,x,1.63,span-.6,3.38,y+level*.81,.74,WINE if key!=8 else 'ead2ae')
        for i in range(bays+1):
            x=-W/2+3+i*span
            if key==5:
                face(s,x,5.8,.81,.81,3,H-3,'683f32')
            elif (not B or i in (0,bays) and (key,s,i)!=('11c',-1,0)) and not (key==15 and s==1 and i>6):
                face(s,x,.74,2.75 if key==1 else 1.21,2.35 if key==1 else 1.65,3,H-3,pier)
        if key==1:
            for i in (2,6,10,13):
                face(s,-W/2+3+i*span,1.76,3.75,2.1,2.8,H-4.9,'b84d39')
        if key==12:
            for i in (0,2,5,8):
                face(s,-W/2+3+(i+.5)*span,.55,6,1,H-5.8,2.1,'3e4749')
        if key==5 and s==1:
            for xx in (-48,-27,27,48):hedge(xx,D/2+8.8,4.28)
        if key==1 and s==-1:
            # Roller shutter, half raised, in the third bay from the gate end.
            x=-W/2+3+span*2.5;w=span*.71
            face(s,x,-.6,w,.5,16.6,5.4,'e9ebe8')
            for t in range(1,6):face(s,x,-.32,w,.1,16.6+t*.9,.13,'b9bfbd')
            face(s,x,.5,w+1.4,2.4,21.6,2.2,'d5d8d4')
            face(s,x,0,w+.4,1.1,23.6,3.6,WINE)
        if key==3 and s==-1:
            # Door bay, window grilles and clipped bushes
            x=-W/2+3+span*1.5
            sign(x,16.9,-(D/2+2.6),span*.98,1.7,'THAPATHALI CAMPUS','0f9a4c','ffffff')
            sign(x,14.9,-(D/2+2.6),span*.98,2.1,'AUDITORIUM HALL','0f9a4c','ffe94a')
            for t in (-1,1):
                b(x+t*span*.33,-(D/2-2.1),.3,4.2,3,9.6,'2b3233')
                b(x+t*span*.32,-(D/2-2.1),.12,3.2,5,6.6,'5d7480')
            for i in (0,2,3,4):
                u=-W/2+3+span*(i+.5)
                for t in range(9):face(s,u+(t/8-.5)*span*.92,2,.13,.13,5.6,8.6,'5f4238')
                for t in range(6):face(s,u,2.05,span*.92,.13,5.6+t*1.7,.13,'5f4238')
            campus_walk.auditorium_fins(site,b)
    for e in (-1,1):
        for j in range(levels):
            if key==3 and e==1:continue
            y=4+j*level
            count=max(2,int(D/18)); step=(D-6)/count
            for i in range(count):
                z=(i-(count-1)/2)*step
                width=step*(.52 if key==16 else .82)
                bottom=y+level*.22
                b(e*(W/2+.32),z,.84,width+.8,bottom-.4,level*.55+.81,pier)
                b(e*(W/2+.79),z,.22,width,bottom,level*.55,'3d5660')
                for k in (-.25,0,.25):
                    b(e*(W/2+.97),z+width*k,.23,.35,bottom,level*.55,pier)
                b(e*(W/2+.92),z,.4,width,bottom+level*.42,.31,pier)
            if key!=1 and (B or key==12):
                b(e*(W/2+.79),0,2.3,D+2,y+level-3.25,.9,WINE)
        if key==1:
            b(e*(W/2+1),0,3,D+4,H-5.8,6.8,'a24a38')
            b(e*(W/2+2.1),0,1.4,D+4,H-6.5,.85,'69352e')
            for z in np.arange(-D/2+5,D/2-1,6.5):b(e*(W/2+2.6),z,.48,.67,H-3.95,3.7,'f0dfbd')
        if key==12:
            for z in (-35,0,35):
                b(e*(W/2+.5),z,1.31,9,H+3,4,'424b50')
                for q in (-2,0,2):b(e*(W/2+1.2),z+q,.32,.31,H+3,4,WHITE)
    if key==5:
        for x in np.arange(-W/2+4,W/2,13.5):b(x,0,1.7,D+2,H+2,1.4,'e6d6bc')

def monument(site):
    """Campus emblem, podium and map board on the workshop end facing the gate.

    Drawn from a front-on photo at 17.1 photo pixels per plan unit, checked against four others. Heights are estimates, not measurements.
    """
    X,Z,W,D,angle,H=site
    C=-58     # position along the wall
    F=5.5     # slab front, measured out from the wall
    px=lambda pts:[((x-208)/17.1,(605-y)/17.1+1) for x,y in pts]
    def pt(u,y,out):
        x,z=local(site,-W/2-out,C+u)
        return x,y,z
    def slab(u,out,w,d,y,h,tint,k=1):
        x,_,z=pt(u,0,out);box(x,z,d,w,y,h,tint,angle,k)
    def both(faces):return [f for q in faces for f in (q,q[::-1])]
    def fill(pts,out,tint,centre):
        n=len(pts)
        push([pt(*centre,out)]+[pt(u,y,out) for u,y in pts],both([[0,i+1,(i+1)%n+1] for i in range(n)]),tint,1)
    def band(a,c,out,tint,depth=0):
        """Strip between two matching outlines, with solid edges when it has depth."""
        n=len(a)
        rows=[[pt(u,y,out) for u,y in r] for r in (a,c)]+([[pt(u,y,out-depth) for u,y in r] for r in (a,c)] if depth else [])
        pairs=[(0,1)]+([(0,2),(1,3)] if depth else [])
        push([q for r in rows for q in r],both([f for p,q in pairs for i in range(n-1)
             for f in ([p*n+i,p*n+i+1,q*n+i],[p*n+i+1,q*n+i+1,q*n+i])]),tint,1)
    # Dark stone slab with a pale cap, laid in staggered tiles.
    slab(0,F-2,17.1,4,1,30,'3d464b')
    slab(0,F-2,19,5.2,31,.8,'2c3134');slab(0,F-2,18.6,4.9,31.8,.25,'8f9492')
    rng=np.random.default_rng(58)
    for r in range(12):
        for j in range(-1,6):
            l,m=max(-8.5,-8.55+3.42*(j+.5*(r%2))),min(8.5,-8.55+3.42*(j+1+.5*(r%2)))
            if m-l<.2:continue
            tone=np.array([82,93,99])+rng.integers(-9,10)
            y=7+r*2
            push([pt(l+.05,y+.05,F+.04),pt(m-.05,y+.05,F+.04),pt(m-.05,y+1.95,F+.04),pt(l+.05,y+1.95,F+.04)],
                 both([[0,1,2],[0,2,3]]),tone,1)
    # Six-point star. Its lower right arm runs past the slab as a bar carrying the lettering.
    u0,y0=px([(262,190)])[0]
    mix=lambda p,q,t:[(u+(m-u)*t,y+(n-y)*t) for (u,y),(m,n) in zip(p,q)]
    def star(r,arm):
        q=[(u0+(r if i%2==0 else r*.577)*np.cos(np.pi/2-i*np.pi/6),y0+(r if i%2==0 else r*.577)*np.sin(np.pi/2-i*np.pi/6)) for i in range(12)]
        q[4:5]=[(u0+r*.6,y0-r/2+arm),(11.1,y0-r/2+arm),(11.1,y0-r/2)] if arm else mix([q[4]],[q[3]],.03)+[q[4]]+mix([q[4]],[q[5]],.03)
        return q+q[:1]
    outer,inner=star(6.45,1),star(4.45,0)
    # The photos show the red and cream workshop wall through the star, painted here.
    fill(inner[:-1],F+.1,'9b3035',(u0,y0))
    fill([(u0,y0),(u0,y0-2.2),(u0-1.28,y0-2.2),(u0-3.8,y0-2.2),(u0-2.5,y0)],F+.16,'ead9ae',(u0-1.4,y0-1.2))
    band(outer,inner,F+1.1,'f5f4ee',1.1)
    # Curved band sweeping from the star into the lower gear ring.
    a=px([(220,153),(190,163),(160,184),(133,212),(112,245),(97,283),(88,322),(86,355),(90,395),(102,432),(122,464),(150,488)])
    c=px([(228,178),(205,200),(185,228),(170,258),(159,290),(152,322),(149,355),(149,385),(140,405),(134,430),(136,456),(150,478)])
    band(a,c,F+1.5,'f5f4ee',1.5)
    e,f=mix(a,c,.15),mix(a,c,.85)
    for s in (e,f):s[0]=tuple(np.add(s[0],s[1])/2 if s is f else np.multiply(s[0],.6)+np.multiply(s[1],.4))
    band(e,f,F+1.56,'b5651d')
    def ring(x,y,r,n=33):
        q=px([(x,y)])[0]
        return [(q[0]+r*np.cos(t),q[1]+r*np.sin(t)) for t in np.linspace(0,2*np.pi,n)]
    fill(ring(190,437,3.2)[:-1],F+1.6,'8d4420',px([(190,437)])[0])
    band(ring(190,437,3.55),ring(190,437,3.05),F+1.9,'f5f4ee',1.9)
    def gear(x,y,r,teeth,hole,out):
        q=px([(x,y)])[0]
        rim=[(q[0]+r*k*np.cos((i+d)*2*np.pi/teeth),q[1]+r*k*np.sin((i+d)*2*np.pi/teeth))
             for i in range(teeth) for d,k in ((-.28,.74),(-.13,1),(.13,1),(.28,.74))]
        rim+=rim[:1]
        hub=[(q[0]+hole*np.cos(t),q[1]+hole*np.sin(t)) for t in np.linspace(-.28*2*np.pi/teeth,2*np.pi*(1-.28/teeth),len(rim))]
        band(rim,hub,out,'b4babb',.7)
        fill(hub[:-1],out-.3,'59625f',q)
        band([(q[0]+(u-q[0])*2.1,q[1]+(v-q[1])*2.1) for u,v in hub],[(q[0]+(u-q[0])*1.7,q[1]+(v-q[1])*1.7) for u,v in hub],out+.04,'8b9394')
    gear(186,438,2.55,12,.5,F+2.5)
    gear(245,393,1.85,12,.35,F+1.5)
    for words,x,y,w,h in [('TRIBHUVAN UNIVERSITY',307,171,6.7,.85),('INSTITUTE OF ENGINEERING',311,194,9.3,.95),
                          ('THAPATHALI CAMPUS',310,219,10.3,1.3)]:
        u,v=px([(x,y)])[0]
        xy,tri=text_mesh(words,u,v,w,h,'sans')
        for off,out,tint in ((.09,1.5,'2f3230'),(0,1.62,'8f8b6c')):
            push([pt(m+off,n-off,F+out) for m,n in xy],both([list(f) for f in tri]),tint,1)
        slab(u,F+1.4,w,.2,v-h*.5-.32,.16,'c3c8c5')
    # Paved platform, then two bench-height steps in small dark tile.
    # The platform itself is in verge.py, since it bridges the roadside drain.
    from campus.grounds.verge import LAWN
    slab(0,F+3,20.5,6,1,1.2,'4a5054')
    for y,h,w,d in ((2.1,2.5,20.5,6),(4.6,2.4,19.4,3)):
        slab(0,F+d/2,w,d,y,h,'4a5054')
        slab(0,F+d/2,w+.5,d+.4,y+h-.3,.32,'737b7e')
        for j in range(1,4):slab(0,F+d+.03,w,.06,y+j*h/4-.12,.09,'343a3d')
    # Round dark-tiled planter with marigolds, coloured bins and a green bench
    x,_,z=pt(-15,0,6.4)
    disk(x,z,5.6,LAWN-.1,6.4-LAWN,'4a5054',22,1);disk(x,z,5.8,6.3,.35,'7b8285',22,1);disk(x,z,5,6.65,.1,'5b4a35',18,1)
    for y in (-.2,.9,2,3.1,4.2,5.2):disk(x,z,5.64,y,.08,'343a3d',22,1)
    for i in range(16):
        a=i*2.4;q=1.1*np.sqrt(i+.4);u,v=x+q*np.cos(a),z+q*np.sin(a)
        core(u,v,.95,6.7,1.1);core(u,v,.62,7.8,.55)
        if i%2==0:nature.marigolds(u,v,6.6,nature.seeded(u,v))
    for u,tint in ((-24.5,'b3262c'),(-28,'1f8a4c')):
        slab(u,2.6,2.8,2.4,2.4+LAWN,4.8,tint);slab(u,2.6,3,2.6,7.2+LAWN,.9,tint);slab(u,2.6,.4,.4,LAWN,2.4,'3b4042')
    # The bench stands on the lawn just past the platform
    slab(24.5,4,11,3,3.4+LAWN,.35,'1b5a40')
    for y in (4.5,5.6,6.7):slab(24.5,2.6,11,.3,y+LAWN,.7,'2a7050')
    for u in (19.5,29.5):slab(u,4,.4,3,.9+LAWN,2.5,'1b4739')
    # Master plan board in front of the first window. The drawing itself is not reproduced.
    for u in (-36,-24):slab(u,7,.6,.6,LAWN,10-LAWN,'2a7050')
    slab(-30,7.3,16,.7,8,9.5,'d9dcd6')
    slab(-30,7.75,14.5,.2,8.7,8.1,'b9c4bd')
    for u,y,w,h in ((-31,11,7,3.4),(-35,13.2,2.5,2),(-26.5,10.2,2.6,2)):slab(u,7.95,w,.12,y,h,'c98a80')


def boundary(outline,sites):
    """Boundary wall on the estimated outline, joined to the gate's short return walls.

    Cream panels, green posts and a concrete cap.
    A building standing on the line replaces the wall there. Sizes and spacing are estimates.
    """
    i=outline.index((410,860))
    path=[(633,852.5)]+outline[i:]+outline[:i]   # the last corner is the gate's right return
    def built(x,z):
        for X,Z,W,D,a,H in sites.values():
            c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
            if abs((x-X)*c+(z-Z)*s)<W/2 and abs((z-Z)*c-(x-X)*s)<D/2:return True
        return False
    behind=lambda x,z:x<633 and z>852       # plain cream piers behind the bike parking
    group('Boundary wall · estimated')
    rng=np.random.default_rng(1096)
    for a,b in zip(path,path[1:]):
        a,b=np.array(a,float),np.array(b,float)
        deg=float(np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0])))
        n=max(1,round(np.linalg.norm(b-a)/24));w=float(np.linalg.norm(b-a)/n)
        for k in range(n):
            x,z=a+(b-a)*(k+.5)/n
            river=campus_walk.river_style(x) if z<330 and x<1240 else 'plain'
            if x<440 and z<356:river='stone'          # behind the courts
            if river!='plain':
                if not built(x,z):campus_walk.stone_panel(x,z,w,deg,river,rng)
                continue
            if not built(x,z):
                box(x,z,w+.3,2.2,0,12.6,'f0e5ce',deg,1)
                box(x,z,w+.5,2.9,0,1.4,'b9b3a4',deg,1)
                box(x,z,w+.6,3.4,12.6,.7,'5d9276' if behind(x,z) else 'a9aaa3',deg,1)
            x,z=a+(b-a)*k/n
            if not built(x,z):
                box(x,z,2.6,3.2,0,12.6,'ece2cc' if behind(x,z) or z>770 and x<415 else '2f8a5f',deg,1)
