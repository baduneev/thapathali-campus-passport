// Checks walking, walls, steps and doors without a browser.   node tests/walker.test.js
const assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const {makeWalker} = require('../src/walk/core.js');
const world = JSON.parse(fs.readFileSync(path.join(__dirname, '../build/walk/world.json'), 'utf8'));
const walker = makeWalker(world);

for (const p of world.places) assert(walker.clear(p.at) > 0, p.name + ' starts inside something');

// Use the driving aisle to reach the steps, Makerspace and the D Block side.
{
  const lot = world.places.find(p => p.name === 'Car parking');
  const library = world.places.find(p => p.name === 'Library');
  assert(Math.hypot(library.at[0]-535,library.at[1]-449)<2 && Math.sin(library.look)<-.99);
  for (const route of [
    [[542,449],[504,448]],
    [[542,385],[539,372]],
    [[542,379],[596,371],[610,355]],
    [[586,493],[586,390]]
  ]) {
    let p = lot.at;
    for (const [x,z] of route) {
      const [a,b] = p, n = Math.ceil(Math.hypot(x-a,z-b));
      for (let i=0;i<n;i++) p = walker.move(p,(x-a)/n,(z-b)/n);
      assert(Math.hypot(p[0]-x,p[1]-z)<.01,'Car park route blocked toward '+[x,z]);
    }
  }
  for (const p of [[516,413],[566,398],[611,427]]) assert(walker.clear(p)<0,'Vehicle missing '+p);
  console.log('PASS car park access to Library, Makerspace, lab and rear of D Block');
}

// Start at the map destination, walk between both rows and return to the lane.
{
  const parking = world.places.find(p => p.name === 'Bike parking');
  const route = [[441,827], [651,828], [651,799], [633,799], [441,794]];
  let position = parking.at;
  for (const [x,z] of route) {
    const [a,b] = position;
    const n = Math.ceil(Math.hypot(x-a,z-b));
    for (let i=0;i<n;i++) position = walker.move(position,(x-a)/n,(z-b)/n);
    assert(Math.hypot(position[0]-x,position[1]-z)<.01,'Blocked parking route toward '+[x,z]);
  }
  for (const p of [[567,813],[440,839],[541,838],[505,836],[614,821.5],[630.5,782]]) assert(walker.clear(p)<0);
  let up = [424,764];
  for (let i=0;i<85;i++) up = walker.move(up,0,1);
  assert(up[1] > 848 && walker.floor(up) > 6, 'ramp cannot be climbed');
  for (let i=0;i<30;i++) up = walker.move(up,0,1);
  assert(up[1] < 858, 'the green gate at the ramp is not closed');
  console.log('PASS bike parking aisle, entry, B Block lane, ramp and solid bikes');
}

// The workshop lawn is a step below the road. The emblem platform stays level with the road.
{
  const a = 26.3*Math.PI/180, c = Math.cos(a), s = Math.sin(a);
  const front = (u,d) => [967+c*u-s*(177.5+d),539+s*u+c*(177.5+d)];
  const road = walker.floor(front(0,56));
  for (const u of [-90,-30,0,40,80,100,120]) assert(road - walker.floor(front(u,25)) > 1.5, 'lawn is not below the road at '+u);
  for (const d of [15,25,36]) assert(Math.abs(road - walker.floor(front(-58,d))) < .6, 'platform is not level with the road at '+d);
  for (const u of [-58,-7,29]) for (const [d0,d1] of [[50,26],[26,50]]) {
    const p = front(u,d0), q = front(u,d1), r = walker.move(p,q[0]-p[0],q[1]-p[1]);
    assert(Math.hypot(r[0]-q[0],r[1]-q[1]) < .01, 'cannot step between road and lawn at '+u);
  }
}
console.log('PASS workshop lawn is below the road and the emblem platform is level with it');

// The seats face the garden. Walk past all four tree rings from either end.
{
  const a = 26.3*Math.PI/180, c = Math.cos(a), s = Math.sin(a);
  const front = (u,d) => [967+c*u-s*(177.5+d),539+s*u+c*(177.5+d)];
  for (const dir of [1,-1]) {
    const start = dir > 0 ? -58 : 104;
    let p = front(start,29);
    for (let i=1; i<=162; i++) {
      p = walker.move(p,dir*c,dir*s);
      const [x,z] = front(start+i*dir,29);
      assert(Math.hypot(p[0]-x,p[1]-z)<.01,'Workshop verge obstructed');
    }
  }
  for (const u of [-25,11,47,87]) assert(walker.clear(front(u,17.8))<0);
  for (const [u,d,edge=5] of [[-7,8],[29,8],[62,8],[72.8,18.5,8.5]]) {
    assert(walker.clear(front(u,d))<0,'Bench must be solid');
    let p = front(u,29);
    for (let depth=28; depth>=d+edge; depth--) {
      p = walker.move(p,s,-c);
      const [x,z] = front(u,depth);
      assert(Math.hypot(p[0]-x,p[1]-z)<.01,'Bench approach obstructed');
    }
  }
  console.log('PASS workshop verge in both directions, four tree rings and bench approaches');
}

// Both garden approaches and the full curved path must stay clear of planting.
{
  const routes = [
    // The curved path from the straight one to the emblem opening, then the straight path from the steps to the terrace.
    t => [0,1].map(k => (1-t)**3*[891.5,812][k]+3*t*(1-t)**2*[845,802.5][k]+3*t*t*(1-t)*[794.4,778.7][k]+t**3*[806.5,751.24][k]),
    t => [904.5-18*t,794.32+41*t],
    t => [735+160*t,806+32*t],
    t => [749+53*t,790-24*t],
  ];
  for (const route of routes) for (const dir of [1,-1]) {
    const at = i => route(dir > 0 ? i/240 : 1-i/240);
    let p = at(0);
    for (let i=1; i<=240; i++) {
      const [a,b] = at(i-1), [x,z] = at(i);
      p = walker.move(p,x-a,z-b);
      assert(Math.hypot(p[0]-x,p[1]-z)<.01, 'Garden path obstructed at '+[x,z]);
    }
  }
  assert(walker.clear([819,809]) < 0, 'Garden planter needs a solid edge');
  // The lawn stands above the road behind its green wall, and every opening has a step.
  const road = walker.floor([720,742]);
  assert(walker.floor([780,770]) - road > 1.8 && walker.floor([850,830]) > walker.floor([780,770]), 'Garden is not raised');
  // Benches along the terrace are solid, and the gaps between them are open.
  const rim = x => 795+(x-735)*.2;
  for (const x of [769,819,866]) assert(walker.clear([x,rim(x)-2.95]) < 0, 'Bench must be solid at '+x);
  for (const x of [793,842,890,902]) for (const dir of [1,-1]) {
    let p = [x,rim(x)-9*dir];
    for (let i=0;i<72;i++) p = walker.move(p,0,.25*dir);
    assert(Math.abs(p[1]-(rim(x)+9*dir)) < .1, 'Gap between benches blocked at '+x);
  }
  // The straight path is level with the terrace and stands a little above the grass beside it.
  assert(walker.floor([897,811]) === walker.floor([890,840]) && walker.floor([897,811]) > walker.floor([915,812]), 'Straight garden path is not level with the terrace');
  // Steps climb from the road to the lawn with no gap between them and the garden edge.
  for (const [q, out, run] of [[[806.5,751.24],[.4024,-.9155],5],[[904.5,794.32],[.4024,-.9155],5],[[735,804],[-1,0],3.6],[[951,855],[1,0],3.6]]) {
    let last = walker.floor([q[0]-out[0]*.3,q[1]-out[1]*.3]);
    for (let d = .1; d < run - .1; d += .1) {
      const h = walker.floor([q[0]+out[0]*d,q[1]+out[1]*d]);
      assert(h > road + .5 && h <= last, `Garden step gap at ${q}, ${d.toFixed(1)}`); last = h;
    }
  }
  { let p = [752,735]; for (let i=0;i<160;i++) p = walker.move(p,.2,.2); assert(walker.floor(p) < 2, 'Garden wall can be walked through'); }
  console.log('PASS gate garden terrace, stepping stones and curved path in both directions');
}

// Walk the slabs between D and E Block, and both links from the road to the F Block path.
for (const [a, b] of [[[826,404.6],[676,331]], [[1119.8,640.3],[1140.2,650.4]], [[1086.0,708.3],[1106.4,718.5]], [[1151.3,628.0],[1105.5,720.3]]]) {
  for (const [s, e] of [[a,b],[b,a]]) {
    const n = Math.ceil(Math.hypot(e[0]-s[0],e[1]-s[1])); let p = s;
    for (let i = 0; i < n; i++) p = walker.move(p,(e[0]-s[0])/n,(e[1]-s[1])/n);
    assert(Math.hypot(p[0]-e[0],p[1]-e[1]) < .5, `Path blocked near ${p}`);
  }
}
console.log('PASS D to E passage, F Block path and both road links');

// The passage beside Architecture leads to the workshop grille, which stays closed.
{
  const a = [1067.1, 276.6], b = [1050.2, 308.4], c = [1024.5, 360.4], d = [1010.3, 389.1];
  let p = [...a];
  assert(walker.clear(p) > 0, 'Lane start');
  const go = q => { for (let i = 0; i < 400; i++) {
    const r = Math.hypot(q[0]-p[0],q[1]-p[1]); if (r < .3) break;
    p = walker.move(p,(q[0]-p[0])/r*.25,(q[1]-p[1])/r*.25); } return Math.hypot(q[0]-p[0],q[1]-p[1]); };
  for (const q of [b,c]) assert(go(q) < .5, `Workshop passage blocked near ${p}`);
  assert(go(d) > 20, 'Workshop grille is open');
  for (const q of [b,a]) assert(go(q) < .5, 'Cannot walk back out of the workshop passage');
}
console.log('PASS passage beside Architecture reaches the closed workshop grille');

// The yard behind E Block is reached from the car park side, and its bench is solid.
{
  let p = [660,300];
  assert(walker.clear(p) > 0);
  for (const q of [[697,266.7],[722,264],[754.9,285.5],[776,284],[754.9,285.5],[722,264],[697,266.7],[660,300]]) {
    const n = Math.ceil(Math.hypot(q[0]-p[0],q[1]-p[1])), s = p;
    for (let i = 0; i < n; i++) p = walker.move(p,(q[0]-s[0])/n,(q[1]-s[1])/n);
    assert(Math.hypot(p[0]-q[0],p[1]-q[1]) < .5, `Back yard blocked near ${p}`);
  }
  assert(walker.clear([751.5,292.2]) < 0);
  console.log('PASS paved yard behind E Block, and its bench is solid');
}

// The brick pavilion can be walked up to from the road and past at both ends, and its plinth is solid.
{
  let p = world.places.find(p => p.name === 'Brick pavilion').at;
  for (const q of [[916,232],[889,238],[916,232],[934,223],[927,247]]) {
    const n = Math.ceil(Math.hypot(q[0]-p[0],q[1]-p[1])), s = p;
    for (let i = 0; i < n; i++) p = walker.move(p,(q[0]-s[0])/n,(q[1]-s[1])/n);
    assert(Math.hypot(p[0]-q[0],p[1]-q[1]) < .5, `Pavilion approach blocked near ${p}`);
  }
  assert(walker.clear([912,214]) < 0);
  console.log('PASS brick pavilion can be approached, and is solid');
}

for(const [start,end,slope] of [[422,607,-.034],[810,1066,.139]]) {
  for(let i=0;i<3;i++){
    const x=start+(i+.5)*(end-start)/3;
    const z=x<625?874+(x-410)*slope:866.5+(x-791)*slope;
    assert(walker.clear([x,z+2.25])<0,'Tree cage collision');
  }
}
// The street footpath runs past both painted walls, and the walls stay shut.
for (const [route, wall] of [[[[712,902],[640,880],[634,862],[600,863],[420,869]],[-.03,-1]], [[[712,902],[775,880],[786,863],[800,863],[1070,900.3]],[.137,-.99]]]) {
  let p = route[0];
  for (const q of [...route.slice(1), ...route.slice(0,-1).reverse()]) {
    const n = Math.ceil(Math.hypot(q[0]-p[0],q[1]-p[1])), s = p;
    for (let i = 0; i < n; i++) p = walker.move(p,(q[0]-s[0])/n,(q[1]-s[1])/n);
    assert(Math.hypot(p[0]-q[0],p[1]-q[1]) < .5, `Painted wall footpath blocked near ${p}`);
  }
  for (let t = .05; t < 1; t += .05) {
    const [a,b] = route.slice(-2), at = [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t]; let q = at;
    for (let i = 0; i < 60; i++) q = walker.move(q, wall[0]*.5, wall[1]*.5);
    assert(Math.hypot(q[0]-at[0],q[1]-at[1]) < 9, `Painted wall is open near ${at}`);
  }
}
console.log('PASS footpath along both painted walls, and the walls are closed');

// Walk the open aisle along the mural, then check both rows of furniture.
{
  const [x,,z] = world.places.find(p => p.name === 'Study shelter').anchor;
  const scale = Math.hypot(264,576), c = -264/scale, s = 576/scale;
  const point = (u,v) => [x+c*u-s*(v-19),z+s*u+c*(v-19)];
  for (const dir of [1,-1]) {
    const start = dir === 1 ? -48 : 30;
    let p = point(start,20);
    for (let i=1; i<=78; i++) {
      p = walker.move(p,c*dir,s*dir);
      const q = point(start+i*dir,20);
      assert(Math.hypot(p[0]-q[0],p[1]-q[1]) < .01,'Study aisle blocked');
    }
  }
  for (const u of [-19,0,19]) for (const v of [9,29])
    for (const offset of [-4.7,0,4.7]) assert(walker.clear(point(u+offset,v)) < 0);
  console.log('PASS study aisle in both directions, six tables and twelve benches');
}

// From the street, the signed vehicle leaves stay shut. The smaller opening
// to the right must be walkable in both directions, even on a slow frame.
for (const stride of [0.8, 24]) {
  const travel = (p, distance, axis) => {
    const n = Math.ceil(Math.abs(distance) / stride);
    for (let i = 0; i < n; i++) p = walker.move(p, axis ? 0 : distance/n, axis ? distance/n : 0);
    return p;
  };
  for (const x of [702, 719]) {
    const blocked = travel([x, world.spawn[1]], -80, 1);
    assert(blocked[1] > 858 && blocked[1] < 860, 'vehicle gate must block entry');
  }
  const approach = travel([...world.spawn], 734.5-world.spawn[0], 0);
  const inside = travel(approach, -70, 1);
  assert(Math.abs(inside[1] - (world.spawn[1]-70)) < .01, 'pedestrian gate obstructed');
  assert(Math.abs(travel(inside, 70, 1)[1]-world.spawn[1]) < .01, 'pedestrian exit obstructed');
}
console.log('PASS pedestrian entrance and exit, closed vehicle gates');

// Every entrance admits a walker, then stops them at the back wall. None is a passage.
for (const e of world.doors) {
  let p = [e.x + e.nx * e.start, e.z + e.nz * e.start];
  for (let i = 0; i < 400; i++) p = walker.move(p, -e.nx, -e.nz);
  const depth = -((p[0] - e.x) * e.nx + (p[1] - e.z) * e.nz);
  assert(depth > 3 && depth < 8, `${e.name} stopped at depth ${depth}`);
  assert.equal(walker.door(p), e);
  assert(walker.floor(p) >= e.sill - .5, e.name + ' step');
  // The same push just beside the door must meet a solid wall.
  const by = e.half + 8;
  let q = [e.x + e.nx * e.start - e.nz * by, e.z + e.nz * e.start + e.nx * by];
  if (walker.clear(q) > 0) {
    for (let i = 0; i < 60; i++) q = walker.move(q, -e.nx * .2, -e.nz * .2);
    assert((q[0] - e.x) * e.nx + (q[1] - e.z) * e.nz > 2, e.name + ' neighbour wall is open');
  }
}

// The canteen sinks and the three drinking-water taps can each be walked up to.
for (const [name, from, front, fitting] of [
  ['canteen sinks', [1269, 376], [1283.6, 363.3], [1279.2, 360.8]],
  ['B Block wall taps', [645.0, 584.8], [633.7, 595.9], [631.4, 600.4]],
  ['D Block wall taps', [834.2, 439.4], [814.5, 429.6], [809.1, 426.9]],
  ['Architecture water point', [1194.9, 381.3], [1177.9, 372.9], [1173.4, 370.6]]]) {
  let p = [...from];
  assert(walker.clear(p) > 0, name + ' start');
  const toward = q => {
    for (let i = 0; i < 400; i++) {
      const d = Math.hypot(q[0] - p[0], q[1] - p[1]);
      if (d < .25) break;
      p = walker.move(p, (q[0] - p[0]) / d * .2, (q[1] - p[1]) / d * .2);
    }
    return Math.hypot(fitting[0] - p[0], fitting[1] - p[1]);
  };
  assert(toward(front) < 7, `${name}: stopped ${toward(front).toFixed(1)} away at ${p}`);
  assert(toward(fitting) > 1, name + ' is not solid');
}
console.log('PASS canteen sinks and water points can be reached, and are solid');

// Cross the entire Library sideline, including each former post, in both directions.
for (let z = 360; z <= 536; z++) {
  const p = walker.move([399,z], 24, 0);
  const back = walker.move(p, -24, 0);
  assert(Math.hypot(p[0]-423,p[1]-z)<.01 && Math.hypot(back[0]-399,back[1]-z)<.01,
    'Library sideline blocked at ' + z);
}
console.log('PASS open court edge facing Library');
// Both uprights and rear braces block movement, while the nets are overhead.
for (const s of [-1,1]) {
  const post=446+s*83;
  assert(walker.clear([361,post])<0 && walker.clear([361,post+s*4])<0);
  const pass=walker.move([351,post-s*12],20,0);
  assert(Math.abs(pass[0]-371)<.01, 'basket obstructs walking under the net');
}
console.log('PASS both basketball supports and net clearance');
// The badminton court is reached from the basketball court, its net is solid, and there is room to walk round it.
{
  const go = (p, x, z) => { for (let i=0;i<2000;i++) { const d=Math.hypot(x-p[0],z-p[1]); if (d<.2) break; p = walker.move(p,(x-p[0])/d*.2,(z-p[1])/d*.2); } return p; };
  const at = (p, x, z) => Math.hypot(p[0]-x,p[1]-z) < .3;
  let p = go([350,380],280,376);
  assert(at(p,280,376), 'Badminton court cannot be reached, stopped at '+p);
  assert(go(p,230,376)[0] > 253, 'Badminton net can be walked through');
  for (const [x,z] of [[265,397],[241,397],[230,376],[212,376]]) { p = go(p,x,z); assert(at(p,x,z), 'Badminton court side blocked at '+p); }
}
// The mesh fences are solid, and the only way between the courts is the open gap at the yard corner.
{
  const hit = (x, z, dx, dz) => { let p = [x, z]; for (let i=0;i<150;i++) p = walker.move(p, dx*.2, dz*.2); return p; };
  for (const z of [420,446,470,500,530]) assert(hit(316,z,-1,0)[0] > 306, 'H Block fence open at ' + z);
  for (const x of [335,350,375,390,405]) assert(hit(x,360,0,-1)[1] > 350, 'Boundary fence open at ' + x);
}
console.log('PASS badminton court, its net, the mesh fences and the way round');
// The Library's back stair climbs evenly from the court to both first-floor doors, and its railings hold.
{
  const go = (p, q, check) => {
    for (let i = 0; i < 900 && Math.hypot(q[0] - p[0], q[1] - p[1]) > .35; i++) {
      const d = Math.hypot(q[0] - p[0], q[1] - p[1]), y = walker.floor(p);
      p = walker.move(p, (q[0] - p[0]) / d * .3, (q[1] - p[1]) / d * .3);
      const step = walker.floor(p) - y;
      assert(step > -.01 && step < 2.6, `uneven Library stair at ${p}: ${step}`);
    }
    assert(Math.hypot(q[0] - p[0], q[1] - p[1]) < .4, `Library stair blocked at ${p}`);
    return p;
  };
  const {up, south} = world.climb;
  let p = up[0]; for (const q of up.slice(1)) p = go(p, q);
  assert.equal(walker.floor(p), 26);
  for (let a = 0; a < 6.3; a += .2) {
    let q = [...p];
    for (let i = 0; i < 200; i++) { q = walker.move(q, Math.cos(a) * .3, Math.sin(a) * .3); assert(walker.floor(q) > 2, 'fell off the Library walkway'); }
  }
  p = up[2]; for (const q of south.slice(1)) p = go(p, q);
  assert.equal(walker.floor(p), 26);
  console.log('PASS Library back stair climbs to both first-floor doors');
}

// E Block's door is up a flight: both stairs climb evenly to it, and the railing keeps the lane out.
{
  const e = world.doors.find(d => d.sill > 3), along = [e.nz, -e.nx];
  const at = (u, out) => [e.x + along[0] * u + e.nx * out, e.z + along[1] * u + e.nz * out];
  for (const way of [-1, 1]) {
    let p = at(way * 48, 6), last = walker.floor(p);
    assert(last < 3.2, 'stair foot is raised');
    for (let i = 0; i < 160; i++) {
      p = walker.move(p, -way * along[0] * .3, -way * along[1] * .3);
      const y = walker.floor(p);
      assert(y >= last - .01 && y - last < 1.3, `uneven stair ${last} to ${y}`); last = y;
    }
    assert(Math.abs(last - e.sill) < .01, 'stair does not reach the landing');
    for (let i = 0; i < 60; i++) p = walker.move(p, e.nx * .3, e.nz * .3);
    assert(walker.floor(p) === e.sill, 'walked off the landing');
  }
  for (let u = -36; u <= 26; u += 4) {
    let p = at(u, 24);
    for (let i = 0; i < 100; i++) p = walker.move(p, -e.nx * .3, -e.nz * .3);
    assert((p[0] - e.x) * e.nx + (p[1] - e.z) * e.nz > 10, 'railing can be crossed at ' + u);
  }
  // Walking straight on from the listed starting point must end inside the doorway.
  const start = world.places.find(q => q.name === e.name); let p = start.at;
  for (let i = 0; i < 600; i++) p = walker.move(p, Math.sin(start.look) * .3, -Math.cos(start.look) * .3);
  assert.equal(walker.door(p), e, 'straight walk misses the door');
  console.log('PASS E Block stair climbs to the door from both ends only');
}

// Random walks with ordinary and very slow frames. Seeded so a failure repeats.
let seed = 7;
const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const inside = ([x, z]) => {
  let odd = false;
  world.outline.forEach(([a, b], i) => {
    const [c, d] = world.outline.at(i - 1);
    if ((b > z) !== (d > z) && x < (c - a) * (z - b) / (d - b) + a) odd = !odd;
  });
  return odd;
};
let steps = 0, worst = Infinity;
for (const place of world.places) for (let run = 0; run < 12; run++) {
  let p = place.at, a = rnd() * 7;
  for (let i = 0; i < 1500; i++) {
    if (rnd() < .03) a = rnd() * 7;
    const d = rnd() < .02 ? 24 : .8;
    p = walker.move(p, Math.sin(a) * d, Math.cos(a) * d);
    worst = Math.min(worst, walker.clear(p)); steps++;
    assert(inside(p), `left the campus at ${p}`);
  }
}
assert(worst > -.06, 'penetration ' + worst);

// The long planters stop a walker, a jump clears them from both sides, and their tops can be stood on.
{
  const APEX = 5;      // the height of a jump in walk.html
  assert.equal(world.low.length, 3, 'another solid became low enough to jump');
  for (const [i, top] of world.low) {
    const [x, z, w, d, c, s] = world.boxes[i], out = d + 5;
    for (const u of [-.8, -.4, 0, .4, .8]) for (const side of [1, -1]) {
      const at = v => [x + c * u * w - s * v * side, z + s * u * w + c * v * side], from = at(-out), to = at(out);
      if (walker.clear(from) < 0 || walker.clear(to) < 0) continue;
      const go = feet => { let p = from; for (let k = 0; k < 60; k++) p = walker.move(p, (to[0] - from[0]) / 60, (to[1] - from[1]) / 60, feet); return Math.hypot(p[0] - to[0], p[1] - to[1]); };
      assert(go(0) > d && go(top - .1) > d, `planter ${i} is open to walkers at ${u}`);
      assert(go(walker.floor(from) + APEX) < .01, `planter ${i} cannot be jumped at ${u}`);
      assert.equal(walker.floor(at(0), top), top); assert(walker.floor(at(0)) < top); assert(walker.floor(to, top) < top, 'standing on air');
    }
  }
  // Jumping at random never enters a wall or leaves the campus. Other solids ignore the height of the feet.
  let deepest = Infinity, jumps = 0;
  for (const place of world.places) for (let run = 0; run < 6; run++) {
    let p = place.at, a = rnd() * 7, feet = walker.floor(p);
    for (let i = 0; i < 1500; i++) {
      if (rnd() < .03) a = rnd() * 7;
      const reach = feet + (rnd() < .3 ? (jumps++, APEX * rnd()) : 0), d = rnd() < .02 ? 24 : .8;
      p = walker.move(p, Math.sin(a) * d, Math.cos(a) * d, reach); feet = walker.floor(p, reach);
      deepest = Math.min(deepest, walker.clear(p, feet)); assert(inside(p), `jumped out of the campus at ${p}`);
    }
  }
  assert(deepest > -.06, 'jump into a solid ' + deepest);
  console.log(`PASS three planters can be jumped, ${jumps.toLocaleString()} random jumps stay on campus`);
}

// The lane between B and D Block is open along its middle and close to D Block's wall, both ways.
for (const n of [233.5, 219.5]) for (const dir of [1,-1]) {
  const at = t => [.8949344*t-.4461978*n, .4461978*t+.8949344*n];
  let p = at(dir > 0 ? 762 : 935);
  for (let i=0;i<692;i++) p = walker.move(p,.8949344*.25*dir,.4461978*.25*dir);
  const q = at(dir > 0 ? 935 : 762);
  assert(Math.hypot(p[0]-q[0],p[1]-q[1]) < .1, 'Lane beside B Block obstructed at '+p);
}
console.log('PASS lane between B Block and D Block, middle and wall side, both directions');

// The benchmark route must be walkable without touching anything.
world.route.slice(1).forEach((b, i) => {
  const a = world.route[i], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]));
  for (let k = 0; k <= n; k++) assert(walker.clear([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]) > 0);
});
console.log(`PASS ${world.doors.length} entrances, ${steps.toLocaleString()} random steps, deepest overlap ${worst.toFixed(4)}`);
