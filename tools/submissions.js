// Counts how much the game asks the graphics chip to draw from many places.   node tools/submissions.js
const fs=require('node:fs'), zlib=require('node:zlib'),path=require('node:path'),assert=require('node:assert/strict');
const dir='dist/campus-passport', data=dir+'/data';
const source=fs.readFileSync(path.join(data,fs.readdirSync(data).find(f=>/^app\..*js$/.test(f))),'utf8');
const packed=JSON.parse(source.match(/const packed = (\{.*\});/)[1]);
const world=JSON.parse(fs.readFileSync('build/walk/world.json'));
const seenFrom=zlib.gunzipSync(fs.readFileSync(path.join(dir,packed.files.seen[0])));
assert.equal(seenFrom.byteLength,packed.squares.length*Math.ceil(packed.pieces.length/8));
const body='const flight=false,overview=false;'+fs.readFileSync('src/game/view.js','utf8').split('  const depthOnly')[0];
const shot={};let draws=0,indices=0;
const gl={getExtension:()=>null,drawElements:(_,n)=>{draws++;indices+=n}};
const render=new Function('gl','packed','shot','seenFrom',body+
 'return (axes,focal)=>{const [solid,leaves]=inView(...axes,focal); drawRuns(solid);drawRuns(solid);drawRuns(leaves);return known}')(gl,packed,shot,seenFrom);
let frames=0,withSurvey=0,oldDraws=0,oldIndices=0;
for(const place of world.places){
 if(place.name.includes('toilet'))continue;
 for(let i=0;i<8;i++){
  const [x,z]=place.at;
  shot.eye=[x,world.eye+.7,z];shot.yaw=place.look+i*Math.PI/4;shot.pitch=0;
  const s=Math.sin(shot.yaw),c=Math.cos(shot.yaw),axes=[[c,0,s],[0,1,0],[s,0,-c]],focal=[1.35*9/16,1.35];
  const [right,up,ahead]=axes;
  const planes=[ahead,...[[right,focal[0]],[up,focal[1]]].flatMap(([axis,f])=>[1,-1].map(k=>ahead.map((v,i)=>v+k*f*axis[i])))];
  for(const p of packed.pieces){
   const d=shot.eye.map((v,i)=>p[i+2]-v);
   if(planes.some(n=>n.reduce((sum,v,i)=>sum+v*d[i]+Math.abs(v)*p[i+5],0)<0))continue;
   if(p[8]===2&&Math.hypot(...d.map((v,i)=>Math.max(0,Math.abs(v)-p[i+5])))>520)continue;
   const passes=p[8]===0?2:1;oldDraws+=passes;oldIndices+=passes*p[1];
  }
  if(render(axes,focal)!==null)withSurvey++;frames++;
 }
}
const stats={frames,withSurvey,previousCalls:oldDraws/frames,batchedRuns:draws/frames,previousTriangles:oldIndices/frames/3,currentTriangles:indices/frames/3};
console.log(stats);
