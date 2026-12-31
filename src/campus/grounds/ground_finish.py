"""Approximate drainage, dry leaves and verge growth along the paths."""
import numpy as np
from campus.core import primitives as P
from campus.grounds import roads as R, verge as V

DRAINS = [((1183,478),(1012,792),1.7), ((1022,243),(1186,331),1.1), ((842,480),(935,287),1.3)]      # start, end, width

def draw():
    rng = np.random.default_rng(729)
    P.group("Gutters and seasonal ground cover")
    loop = R.smooth(R.AVENUE)
    for start, end, width in DRAINS:
        q = R.between(loop,start,end)
        # Short steel covers interrupt the open drain, leaving most of it exposed.
        for i in range(6,len(q)-3,23):
            a,b = q[i], q[i+1]
            for j in range(9):
                t = j / 9
                R.strip(np.array([a+(b-a)*t,a+(b-a)*(t+.051)]),-16.7-width,-16.7,.54,"73776c",.09)
        for x,z in R.shift(q,-15.35)[::2]:
            for _ in range(rng.integers(2,7)):
                a = rng.uniform(0,6.28)
                u = np.array([np.cos(a),0,np.sin(a)])*rng.uniform(.18,.45)
                v = np.array([-u[2],.035,u[0]])*.44
                o = np.array([x+rng.normal(),.58,z+rng.normal()])
                P.quad([o-u,o+v,o+u,o-v],rng.choice(["836337","a68b53","665637","86773d"]),3)
    q = R.between(loop,(810,545),(921,316))
    for x,z in R.shift(q,23.1):
        for _ in range(7):
            a = np.array([x+rng.normal(0,.55),.55,z+rng.normal(0,.55)])
            P.push([a,a+[.16,0,.09],a+[rng.uniform(-.32,.32),rng.uniform(.36,1.35),.25]],[[0,1,2]],rng.choice(["818642","ac9a60","727842"]),3)
    drains(loop)


def tuft(rng, x, z, y, over, tall, tints):
    """A few bent blades from one root. over points across the drain, so some hang above the water."""
    pts, faces = [], []
    for _ in range(rng.integers(5, 10)):
        a, h = rng.uniform(0, 6.28), tall*rng.uniform(.5,1.1)
        side = np.array([np.cos(a),0,np.sin(a)])*rng.uniform(.035,.075)
        lean = np.array([-side[2],0,side[0]])*rng.uniform(1,5) + np.array([over[0],0,over[1]])*rng.uniform(-.1,.6)*tall
        root = np.array([x+rng.normal(0,.22),y,z+rng.normal(0,.22)])
        k, mid = len(pts), root+lean*.4+[0,h*.65,0]
        pts += [root-side,root+side,mid+side*.8,mid-side*.8,root+lean+[0,h*.9,0]]
        faces += [[k,k+1,k+2],[k,k+2,k+3],[k+3,k+2,k+4]]
    P.curved(pts,faces,str(rng.choice(tints)),0)


def drains(loop):
    """Growth on the drain edges and leaves floating on the water. Both are a guess, not recorded."""
    rng = np.random.default_rng(1204)
    q,_ = V.road()
    u = V.along(q)
    pu,_,pw,_,_ = V.PLATFORM
    open_ = lambda i: abs(u[i]-pu) > pw/2+1.5
    across = np.gradient(q,axis=0); across = np.column_stack([-across[:,1],across[:,0]])/np.linalg.norm(across,axis=1)[:,None]
    greens = ["7a9446","88a04c","959f55","68853e","aea566"]
    for i in range(1,len(q)-1):
        if not open_(i):
            continue
        for _ in range(rng.integers(1,6)):          # grass edge of the lawn
            x,z = q[i]+across[i]*(V.BANK+rng.uniform(.05,.5))
            tuft(rng,x,z,V.LAWN-.05,-across[i],rng.uniform(.6,1.5),greens)
        if rng.random() < .16:                      # weeds in the foot of the kerb wall
            x,z = q[i]+across[i]*(V.KERB+.12)
            tuft(rng,x,z,V.DRAIN+rng.uniform(.1,.9),across[i],rng.uniform(.5,1),greens)
    lanes = [(q[[i for i in range(1,len(q)-1) if open_(i)]],V.KERB+.3,V.BANK-.3,V.DRAIN,1.1)]
    for start, end, width in DRAINS:
        lanes.append((R.between(loop,start,end),-16.6-width,-16.9,.53,.6))
    for line,near,far,y,rate in lanes:
        l,r = R.shift(line,near),R.shift(line,far)
        for i in range(len(line)):
            for _ in range(rng.poisson(rate)):
                t = rng.beta(.5,.5)                 # still water leaves them along the edges
                x,z = l[i]*(1-t)+r[i]*t
                a = rng.uniform(0,6.28)
                along = np.array([np.cos(a),0,np.sin(a)])*rng.uniform(.14,.3)
                side = np.array([-along[2],0,along[0]])*rng.uniform(.32,.5)
                o = np.array([x,y+.035,z])
                P.push([o-along,o-along*.2+side,o+along,o-along*.2-side],[[0,2,1],[0,3,2]],str(rng.choice(["836337","a68b53","665637","86773d","6d7a35"])),3)
