"""Painted street face of the boundary wall.

Left of the gate: craftsman, "History of Thapathali Campus" puzzle timeline, two hands.
Right of the gate: skyline, then people at work joined by one drawn line.
Order, wording, dates and main colours follow the real wall. The figures are simplified redrawings, not copies,
and live in mural_people.py and mural_lines.py. Positions, sizes and spacing are estimates, squeezed to fit the
model's shorter wall. Posters, faded slogans and passers-by are left out.
"""
import numpy as np
import mapbox_earcut
from campus.core.primitives import box, color, group, push, surface
from campus.core.lettering import text_mesh
from campus.art import mural_lines
from campus.art import mural_people as people
from campus.grounds import roads

LEFT=((410,860),(633,852.5))        # as seen from the street, left to right
RIGHT=((791,852.5),(1083,893))
FACE=1.95                           # just outside the wall's green posts
DARKP,LIGHTP,MAROON='56616a','a3adb8','4f2433'
INK,SHADE='22282d','aeb4be'
TIMELINE=[  # year, tag above or below, tag tone, tag lines, then the plain pieces up to the next year
 ('1963','down','D',('Technical','Training','Institute'),'L'),('1965','up','D',('Vocational','Training','for MAE'),'L'),
 ('1967','up','D',('Inagurated','as','TTI'),'DL'),('1973','down','D',('Renamed as','Thapathali','Campus'),'LD'),
 ('1977','up','L',('Constituent','Campus of IOE'),'DLD'),('1987','down','L',('Diploma','in','MAE'),'DL'),
 ('1997','down','D',('Diploma','in','Architecture'),'D'),('1998','up','L',('Diploma in','Civil','Engineering'),'D'),
 ('2002','up','D',('Diploma in','Electronics &','Computer'),'L'),('2006','down','D',('BE','Industrial','Engineering'),'L'),
 ('2009','down','D',('BE','Civil','Engineering'),'D'),('2010','up','L',('BE Elec.','& Com.','Engineering'),'D'),
 ('2011','up','L',('BE','Mechanical','Engineering'),'L'),('2014','down','L',('BArch & MSc','Earthquake','Engineering'),'L'),
 ('2015','down','D',('BE','Automobile','Engineering'),'L'),('2016','up','L',('MSc Mech','Design &','Manufacturing'),'D'),
 ('2018','up','L',('BE','Computer','Engineering'),'D'),('2020','down','L',('MSc Info. &','Intel. System','Engineering'),'D')]


class Wall:
    """Flat painter's-order drawing. u runs along the wall from the left, y is height."""
    def __init__(self,ends):
        a,b=np.array(ends,float);self.a=a;self.length=np.linalg.norm(b-a);self.d=(b-a)/self.length
        self.n=np.array([-self.d[1],self.d[0]]);self.at(0,0)

    def at(self,u,y=0,s=1,flip=1):
        self.u,self.y,self.s,self.flip=u,y,s,flip;self.tint=None;self.out=FACE;self.step=.006;self.over=None;return self

    def put(self,xy,tri,tint):
        xy=np.asarray(xy,float)*[self.s*self.flip,self.s]+[self.u,self.y];tri=np.asarray(tri).reshape(-1,3)
        e,f=xy[tri[:,1]]-xy[tri[:,0]],xy[tri[:,2]]-xy[tri[:,0]];cr=e[:,0]*f[:,1]-e[:,1]*f[:,0]
        tri=tri[abs(cr)>1e-9];cr=cr[abs(cr)>1e-9];tri=np.where((cr<0)[:,None],tri[:,::-1],tri)
        if not len(tri) or self.tint and np.ptp(xy,axis=0).min()<.35:return   # shadows skip fine lines
        if self.over is not None:   # sit just in front of whatever this shape overlaps
            lo,hi=xy.min(0),xy.max(0);n=1+max((k for a,b,k in self.over if (a<hi).all() and (lo<b).all()),default=0)
            self.over.append((lo,hi,n));self.out=FACE+.006+.004*n
        else:self.out+=self.step
        p=self.a+self.d*xy[:,:1]+self.n*self.out
        push(np.column_stack([p[:,0],xy[:,1],p[:,1]]),tri,self.tint or tint,1)

    def poly(self,tint,*pts):
        p=np.array(pts,float);self.put(p,mapbox_earcut.triangulate_float64(p,np.array([len(p)],np.uint32)),tint)

    def rect(self,tint,l,b,r,t):self.poly(tint,(l,b),(r,b),(r,t),(l,t))

    def oval(self,tint,x,y,rx,ry=None,n=14,turn=0):
        t=np.arange(n)*2*np.pi/n;ry=ry or rx;c,s=np.cos(turn),np.sin(turn);px,py=rx*np.cos(t),ry*np.sin(t)
        self.poly(tint,*np.column_stack([x+px*c-py*s,y+px*s+py*c]))

    def line(self,tint,w,*pts):
        p=np.array(pts,float);v=[];f=[]
        for a,b in zip(p,p[1:]):
            d=b-a;L=np.linalg.norm(d)
            if L<1e-6:continue
            d=d/L*w/2;m=np.array([-d[1],d[0]]);k=len(v);v+=[a-d*.6+m,a-d*.6-m,b+d*.6-m,b+d*.6+m];f+=[(k,k+1,k+2),(k,k+2,k+3)]
        self.put(v,f,tint)

    def text(self,s,x,y,w,h,tint):
        xy,tri=text_mesh(s,x,y,w,h,'sans');self.put(xy,tri,tint)

    def shadowed(self,draw,dx=.8,dy=-.15):
        """Painted drop shadow first, as on the real wall, then the figure."""
        u,y=self.u,self.y;self.u,self.y,self.tint=u+dx,y+dy,SHADE;self.step=0;self.out=FACE+.003;draw();self.u,self.y,self.tint=u,y,None;self.over=[];draw()


def timeline(w,u,y=4.7,p=2.92,h=2.7):
    tone={'D':DARKP,'L':LIGHTP};pieces=[('D',None)]
    for r in TIMELINE:pieces+=[('M',r)]+[(c,None) for c in r[4]]
    for i,(c,r) in enumerate(pieces):
        if r:continue
        x=u+i*p;w.out=FACE;w.rect(tone[c],x-.02,y,x+p+.02,y+h)
        w.out=FACE+.012
        if i and i<len(pieces)-1 and pieces[i+1][1] is None:w.oval(tone[c],x+p+.25,y+h/2,.42)
        if i%3==0:w.oval(tone[c],x+p/2,y+h+.32,.4);w.rect(tone[c],x+p/2-.2,y+h-.1,x+p/2+.2,y+h+.2)
        elif i%3==1:w.oval('f0e8d8',x+p/2,y+.3,.4)
    w.oval(DARKP,u-.3,y+h/2,.45);w.oval(DARKP,u+len(pieces)*p+.3,y+h/2,.45)
    for i,(c,r) in enumerate(pieces):
        if not r:continue
        year,side,t,words,_=r;x=u+i*p;m=x+p/2;w.out=FACE+.036;s=1 if side=='up' else -1;edge=y+h if s>0 else y;far=edge+s*3.15
        w.rect(MAROON,x,y,x+p,y+h);w.oval(MAROON,x-.3,y+h/2,.45);w.oval(MAROON,x+p+.3,y+h/2,.45)
        l,r2=x-.12,x+p+.12;w.rect(tone[t],l,min(edge,far),r2,max(edge,far))
        w.oval(tone[t],m,far+s*.28,.4);w.oval(tone[t],m,edge-s*.3,.42)
        w.oval(tone[t],l-.25 if i%2 else r2+.25,edge+s*1.7,.38)
        w.text(year,m,y+h/2-s*.28,2.05,.85,'f2eee9')
        ink='f0f1f1' if t=='D' else INK;step=.86;n=len(words);mid=edge+s*1.62
        for j,word in enumerate(words):w.text(word,m,mid+((n-1)/2-j)*step,min(2.85,.27*len(word)),.52,ink)
    return u+len(pieces)*p


def skyline(w):
    w.poly('aebfd3',(0,10.6),(15.4,7.6),(3.2,1.2),(0,1.2));rng=np.random.default_rng(95)
    for tone,low,amp in (('8797a8',3.2,4.2),('5d6b79',2,3.6),('39434d',1,2.6)):
        x=-2.4 if tone=='39434d' else 0
        while x<9.8:
            q=rng.uniform(.5,1);top=.9+low+rng.uniform(0,amp)
            w.rect(tone,x,.9+max(0,x-3.2)*.5,x+q,max(top,1.1+max(0,x-3.2)*.55))
            if rng.random()<.3:w.line(tone,.1,(x+q/2,top),(x+q/2,top+.9))
            x+=q


def city_map(w):
    rng=np.random.default_rng(193);c=rng.uniform((-9.2,.8),(9.2,10.4),(34,2));from scipy.spatial import Voronoi;v=Voronoi(c)
    for tint,x,y,a,b in (('b9d8c8',-6.6,3.4,1.3,1),('b9d8c8',6.6,7,2.1,1),('b9d8c8',-5.4,8.6,1.1,.7),('b9d8c8',7.4,2.4,1,.7)):w.oval(tint,x,y,a,b,9)
    w.step=0;w.out+=.006
    for i,j in v.ridge_vertices:
        if min(i,j)<0:continue
        p=v.vertices[[i,j]]
        if (abs(p[:,0])<9.6).all() and (p[:,1]>.7).all() and (p[:,1]<10.7).all():w.line('cfc0cf',.2,*p)


def face(ends):
    """Cream painted face, green band and rough coping on the street side, hiding the garden-side posts."""
    a,b=np.array(ends,float);d=b-a;L=np.linalg.norm(d);n=np.array([-d[1],d[0]])/L;deg=float(np.degrees(np.arctan2(d[1],d[0])))
    m=(a+b)/2
    box(*(m+n*1.4),L,1.06,0,11.2,'f0e8d8',deg,1);box(*(m+n*1.5),L,1.3,11.2,1.5,'2f7d58',deg,1);box(*(m+n*1.3),L,1.9,12.7,.75,'b8b4a8',deg,1)
    box(*(m+n*1.5),L,1.1,0,.75,'b5b0a4',deg,1)


def footpath(poly,ends):
    surface(poly,.55,'b7a48f',3,2.9);a,b=np.array(ends,float);d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]]);L=np.linalg.norm(b-a)
    for o in np.arange(3.6,15.6,1.5):roads.strip(np.array([a+n*o,b+n*o]),-.04,.04,.58,'9c8a77')
    roads.strip(np.array([a+n*8,b+n*8]),-.7,.7,.565,'c9b069')
    for k,s in enumerate(np.arange(1,L,2.6)):
        p=a+d*s;q=[p+n*(2.1 if k%2 else 3.6),p+n*15.6];roads.strip(np.array(q),-.035,.035,.575,'a59380')


def draw():
    group('Street footpath beside the painted wall · approximate')
    footpath([(410,860),(625,852.8),(625,868.9),(410.6,876.2)],((410,860),(625,852.8)))
    footpath([(791,852.5),(1083,893),(1080.9,907.9),(791,867.7)],RIGHT)
    group('Wall paintings left of the gate')
    face(LEFT);w=Wall(LEFT)
    w.at(63,.6,.93);w.shadowed(lambda:people.craftsman(w),1,-.1)
    w.at(0).text('HISTORY OF THAPATHALI CAMPUS',76.3,10.3,11.4,.72,'8d99a6')
    end=timeline(w.at(0),74,y=4.3);w.at(end+11,.2,.95);w.over=[];people.hands(w)
    group('Wall paintings right of the gate')
    face(RIGHT);w=Wall(RIGHT);w.a=w.a+w.d*6   # the rest of the long wall stays plain
    mural_lines.draw(w)
    w.at(3);skyline(w)
    for at,fig,s in ((19,people.surveyor,1),(30,people.draughtswoman,.98),(43,people.pair,.98),(57,people.engineer,.98),(73.5,people.measurer,1),(99.7,people.electrician,.95),(115.5,people.welder,1),(139,people.teacher,.98)):
        w.at(at,.3,s);w.shadowed(lambda:fig(w))
    w.at(87);city_map(w);w.over=[(np.full(2,-1e3),np.full(2,1e3),6)];people.children(w)
    w.at(155,.3,.98);w.shadowed(lambda:people.mechanic(w),1,-.3)
