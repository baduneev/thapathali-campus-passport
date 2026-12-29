"""Plan-space modeling primitives. Internal units are approximate board pixels, never metres."""
from campus.paths import MODEL
import numpy as np
import json, math
from math import sin,cos,pi,radians
from functools import lru_cache
from hashlib import sha256
V=[];T=[];C=[];kind=[];count=0
marks=[];groups=[];book=[];object_name=''
def group(name):
    global object_name
    object_name=name

@lru_cache(None)
def color(s):
    return np.array(list(bytes.fromhex(s)),dtype='uint8')
def push(points,faces,tint,category):
    global count
    a=np.asarray(points,dtype='f')
    tr=np.asarray(faces,dtype='i')
    rgb=np.broadcast_to(color(tint) if isinstance(tint,str) else tint,a.shape).astype('uint8')
    V.append(a);C.append(rgb);kind.append(np.full(len(a),category,'uint8'))
    T.append(tr+count)
    if not groups or groups[-1][0]!=object_name: groups.append([object_name,count,0,0])
    groups[-1][2]+=len(a);groups[-1][3]+=len(tr)
    count+=len(a)
smooth=[]
def curved(points,faces,tint,surface=-1):
    """Push a rounded shape. The realistic look shades it smoothly and uses the given surface code."""
    smooth.append([count,len(points),surface])
    push(points,faces,tint,3)
def core(x,z,r,y,h):
    """An obstacle for the walk that draws nothing. The visible plant is drawn separately."""
def label(s,x,z,h):
    marks.append((s,[x,h,z]))
cube=np.array([[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1],[-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1]],dtype='f')*.5
quads=[[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]
def tris(faces):
    return [[f[0],a,b] for f in faces for a,b in zip(f[1:-1],f[2:])]
ct=tris(quads)
def axis(deg):
    a=radians(deg)
    return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def box(x,z,w,d,y,h,col,deg=0,k=3):
    points=(cube*[w,h,d])@axis(deg)+[x,y+h*.5,z]
    push(points,ct,col,k)
def quad(pts,col,k=1):
    push(pts,[[0,1,2],[0,2,3]],col,k)
def disk(x,z,r,y,h,col,n=12,k=3,top=1):
    a=np.arange(n)*2*pi/n
    pts=np.column_stack([np.cos(a)*r,np.zeros(n),np.sin(a)*r])
    pts=np.vstack([pts,pts*[top,1,top]+[0,h,0]])+[x,y,z]
    qs=[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)]
    push(pts,tris(qs+[list(range(n)),list(range(2*n-1,n-1,-1))]),col,k)
def line(path,w,y,col,h=.22,k=3,rounding=False):
    for (x,z),(u,v) in zip(path,path[1:]):
        length=math.hypot(u-x,v-z)
        box((x+u)/2,(z+v)/2,length+.08,w,y,h,col,math.degrees(math.atan2(v-z,u-x)),k)
    if rounding:
        for x,z in path[1:-1]:disk(x,z,w/2,y+.025,h,col,18,k)
def surface(path,y,col,k=0,thick=0):
    # Ear clipping makes concave outlines reproducible without filling courtyards.
    p=np.array(path,float)
    def det(u,v):return u[...,0]*v[...,1]-u[...,1]*v[...,0]
    if det(p,np.roll(p,-1,axis=0)).sum()<0:p=p[::-1]
    idx=list(range(len(p))); faces=[]
    while len(idx)>2:
        for i,b in enumerate(idx):
            a,c=idx[i-1],idx[(i+1)%len(idx)]
            v,w=p[b]-p[a],p[c]-p[a]
            if det(v,w)<=1e-6:continue
            d=p[idx]-p[a]
            if np.any((det(v,d)>1e-6)&(det(d,w)>1e-6)&(det(w-v,d-v)>1e-6)):continue
            faces.append([a,c,b]);del idx[i];break
        else:raise ValueError('check plan boundary')
    pts=np.column_stack([p[:,0],np.full(len(p),y),p[:,1]])
    push(pts,faces,col,k)
    if thick:
        n=len(p); low=pts-[0,thick,0]
        push(low,np.array(faces)[:,::-1],'8c9980',k)
        push(np.vstack([pts,low]),tris([[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]),'b2b49d',k)
def local(site,x,z):
    X,Z,W,D,a,H=site
    v=np.array([x,0,z])@axis(a)
    return X+v[0],Z+v[2]

def block(id,title,site,style,floors=1,conf='provisional',show=True,gable_rise=0,doors=(),sill=3,narrow=()):
    """doors holds (wall side, bay) pairs for recessed ground-floor openings. All must share one side.
    sill is the height of the doorway floor. narrow holds (wall side, x, width, name) for doors off the bay rhythm."""
    X,Z,W,D,a,H=site
    book.append(dict(id=id,name=title,box=site,style=style,levels_proxy=floors,identity=conf,
                     outline='manual board estimate',height='display assumption',openings='illustrative rhythm'))
    group(str(id)+' '+title)
    if show:label(title,X,Z,H+gable_rise+9)
    def b(x,z,w,d,y,h,c,k=1):
        u,v=local(site,x,z)
        box(u,v,w,d,y,h,c,a,k)
    bricks=style in ['brick','red','lab']
    base={'brick':'b76449','red':'a64635','lab':'c05c45','ivory':'f7ebd1','cream':'edce98','muted':'dfd2b8','hall':'efddb1'}[style]
    from campus.buildings.facades import walls, PAINT
    base=PAINT.get(id,base)
    trim='7a392e' if bricks else 'a55541'
    # Muted ground-contact shadow and stepped plinth
    b(2.4,-1.9,W+8,D+8,.65,.18,'989a81',3)
    b(0,0,W+2,D+2,.94,2.1,'80715d')
    bays=max(2,round(W/(23 if style=='hall' else 17 if id==3 else 15 if id==7 else 24 if id==11 else 21)))
    span=(W-6)/bays
    skirt='547d65' if bricks else 'bfa982'
    assert len({d[0] for d in (*doors,*narrow)})<2 and all(0<=i<bays for _,i in doors)
    # Split the body around each door so the recess is real geometry, not a dark panel on a solid wall.
    start,recess,head=-W/2,8,17.4 if id==12 else sill+.74*(H-sill)/floors if sill>3 else 4+.76*(H-4)/floors
    def wall(x0,x1):
        if id in (6,7):return  # the garage and the canteen draw hollow halls
        b((x0+x1)/2,0,x1-x0,D,3,H-3,base)
        x0-=.35*(x0==-W/2);x1+=.35*(x1==W/2)
        b((x0+x1)/2,0,x1-x0,D+.7,3,1.9,skirt)
    cuts=[(-W/2+3+span*(i+.5),span*.71,s,head,None) for s,i in doors]+[(x,w,s,15.5,name) for s,x,w,name in narrow]
    for x,ww,side,head,name in sorted(cuts if id not in (6,7) else [],key=lambda c:c[0]):
        left,right=x-ww/2,x+ww/2
        wall(start,left)
        front=side*(D/2-recess/2)
        b(x,-side*recess/2,ww,D-recess,3,H-3,base)
        b(x,front,ww,recess,head,H-head,base)
        if sill>3:b(x,front,ww,recess,3,sill-3,'c2b59b')
        b(x,side*(D/2-recess+.3),ww,.6,sill,head-sill,'26383c')
        if name:b(x,side*(D/2+.35),ww+.9,1.2,head,.6,'5a4238')
        else:b(x,side*(D/2+.9),ww+2,2.9,head,.95,trim if not bricks else 'f4d8b7')
        for edge in (left,right):b(edge,side*(D/2+.35),.9,1.2,sill,head-sill,'5a4238' if name else 'e9d9b9')
        if sill==3:b(x,side*(D/2+2.6),ww+2,5,.95,1.2,'c2b59b',3)
        start=right
    if id==14:
        # Short visible reveal only. The Library interior is outside the walk.
        wall(-W/2,-19);wall(-1,W/2)
        b(-10,-2,18,D-4,3,H-3,base)
        b(-10,D/2-2,18,4,22.8,H-22.8,base)
    else:wall(start,W/2)
    if doors or narrow:
        book[-1]['entrances']=dict(
            bays=[dict(wall='+z' if s>0 else '-z',bay=i+1,of=bays) for s,i in sorted(doors)]
                +[dict(wall='+z' if s>0 else '-z',x=x,w=w,name=name) for s,x,w,name in narrow],
            form='recessed ground-floor doorway assumed, interior route unknown',sill=sill)
    if id in PAINT:
        walls(site,id,b,floors,doors,bays)
    for side in (() if id in PAINT else (1,-1)):
        for j in range(floors):
            level=(H-4)/floors
            y=4+j*level
            b(0,side*(D/2+.55),W+1,1.8,y+level-1.5,1.5,trim)
            if style=='muted':continue
            for i in range(bays):
                if j==0 and (side,i) in doors:continue
                x=-W/2+3+span*(i+.5)
                ww=span*.71
                low=y+level*.23
                b(x,side*(D/2+.35),ww+.95,1,low-.5,level*.59,'e9d9b9')
                b(x,side*(D/2+.75),ww,.94,low,level*.53,'34505a' if (i+j)%3 else '4a626a')
                b(x,side*(D/2+1.35),.65,.55,low,level*.53,'d4c8af')
                b(x,side*(D/2+1),ww+2,2.9,low+level*.53,.95,trim if not bricks else 'f4d8b7')
        for i in range(bays+1):
            b(-W/2+3+i*span,side*(D/2+.64),1.65,1.92,3,H-3,trim if bricks or style=='hall' else 'fff2d0')
    for end in (() if id in PAINT else (-1,1)):
        for j in range(floors):
            level=(H-4)/floors
            if style=='muted':continue
            for z in np.linspace(-D*.32,D*.32,max(2,int(D/19))):
                b(end*(W/2+.38),z,1,min(10,D*.25),4+(j+.26)*level,.48*level,'40565c')
                b(end*(W/2+.75),z,2.2,min(11,D*.25+1),4+(j+.74)*level,1,trim)
    top='c06347' if style in ['red','cream','lab'] else 'e6dbc1'
    if gable_rise:
        book[-1].update(roof='gable',rise_estimate=gable_rise,
                        ridge='parallel to long walls, assumed',pitch_estimate_deg=round(math.degrees(math.atan2(gable_rise,D/2)),2))
        def roofpoint(x,z,y):
            u,v=local(site,x,z)
            return [u,y,v]
        # Close both end walls up to the ridge. No floor or windows in the gable.
        for end in (-1,1):
            x=end*W/2
            push([roofpoint(x,-D/2,H),roofpoint(x,D/2,H),roofpoint(x,0,H+gable_rise)],
                 [[0,1,2] if end<0 else [0,2,1]],base,1)
        # Two solid sloping panels with a short overhang and capped ridge.
        for side in (-1,1):
            eave=side*(D/2+3)
            bottom=H-3*gable_rise/(D/2)
            corners=[roofpoint(x,z,y) for x,z,y in
                     [(-W/2-2,0,H+gable_rise),(-W/2-2,eave,bottom),
                      (W/2+2,eave,bottom),(W/2+2,0,H+gable_rise)]]
            lower=np.asarray(corners if side>0 else corners[::-1])
            panel=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
            roof='a84b3a' if id!=12 else 'bc5c48'
            push(np.vstack([lower,lower+[0,1.4,0]]),tris(panel),roof,1)
            b(0,eave,W+4,1.1,bottom-.4,1.7,'663d34')
            for x in np.arange(-W/2+4,W/2,8):
                quad([roofpoint(u,z,y+1.48) for u,z,y in [(x,0,H+gable_rise),(x+.38,0,H+gable_rise),
                      (x+.38,eave,bottom),(x,eave,bottom)]],'d47f62')
        b(0,0,W+5,2.8,H+gable_rise-.45,2.5,'d88061')
    elif style=='hall':
        b(0,0,W+2,D+3,H,1.5,'ad4932')
        for j in range(5):
            span=D/5
            zz=-D/2+(j+.5)*span
            for s in (-1,1):
                q=[]
                for t,z,y in [(-W/2,zz,H+6),(W/2,zz,H+6),(W/2,zz+s*span/2,H+1.6),(-W/2,zz+s*span/2,H+1.6)]:
                    u,v=local(site,t,z);q.append([u,y,v])
                quad(q,'c3c8bc' if s==1 else 'e4e3d5')
            b(0,zz,W+1,2,H+5,1.4,'899e9c')
            for t in np.linspace(-W*.46,W*.46,12):
                b(t,zz,7,6,H+5,2,'7d8585')
                b(t,zz,5.6,4.6,H+7,.35,'acb8b8')
            if j in (1,3):
                b(0,zz+12,W,6,H+2,3.3,'6e827e')
                b(0,zz+12,W+1,7,H+5.3,.72,'edf0dd')
    elif id not in (5,6,7,9,'9a',14,'7a','11d','11e','15a'):  # These draw their own roofs.
        b(0,0,W+3,D+3,H,2,top)
        b(0,0,W-2,D-2,H+2,.32,'b4513a' if top=='c06347' else 'd0cab7')
        for s in (-1,1):
            b(0,s*(D/2+.3),W+2,1.2,H+2,1.55,top)
            b(s*(W/2+.3),0,1.2,D+1,H+2,1.55,top)
    return site

def norm(pts):
    return ((np.array(pts)-[759,0,512])/665).astype('f')

def stamp(points):
    """Fingerprint of the shapes as drawn, before settle.py parts the tied surfaces."""
    return sha256(np.ascontiguousarray(points,'<f4').tobytes()).hexdigest()

def save():
    from campus.core import prints
    from campus.core.settle import separate
    MODEL.mkdir(parents=True,exist_ok=True)
    labels,xyz=zip(*marks)
    faces,colors,drawn=np.vstack(T),np.vstack(C),norm(np.vstack(V))
    owner=np.repeat(np.arange(len(T)),[len(t) for t in T])
    vertices=norm(separate(np.vstack(V),faces,colors,owner))
    assert np.abs(vertices-drawn).max()*665<.1,'settling moved a surface too far'
    print_at,print_weight=prints.save()
    np.savez(MODEL/'display.npz',vertices=vertices,colors=colors,faces=faces,kind=np.concatenate(kind),
             labels=labels,anchors=norm(xyz),smooth=np.array(smooth,'<i4').reshape(-1,3),drawn=stamp(drawn),
             print_at=print_at,print_weight=print_weight)
    (MODEL/'groups.json').write_text(json.dumps(groups,indent=2))
    (MODEL/'placement.json').write_text(json.dumps(dict(units='plan units, about 0.16 m each, unverified',
        plane='[x, z, width, depth, clockwise degrees, height]. XYZ = ([x, height, z] - [759,0,512])/665',sites=book),indent=2))
    print(f'{len(vertices):,} points, {len(faces):,} triangles, {len(labels)} labels')
