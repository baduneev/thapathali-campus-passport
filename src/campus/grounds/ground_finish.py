"""Approximate drainage, dry leaves and verge growth along the paths."""
import numpy as np
from campus.core import primitives as P
from campus.grounds import roads as R

def draw():
    rng = np.random.default_rng(729)
    P.group("Gutters and seasonal ground cover")
    loop = R.smooth(R.AVENUE)
    for start, end, width in [((1183,478),(1012,792),1.7), ((1022,243),(1186,331),1.1), ((842,480),(935,287),1.3)]:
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
