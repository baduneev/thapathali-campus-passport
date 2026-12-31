// One height map at startup. Reuse the sun depth map until the lighting changes.
// photos: [{units, mean, image}] in the order plaster, brick, tarmac, concrete, grass, slate, stone.
// An eighth entry is one sheet of statue pictures, with where each lies in the plan.
function realisticLook(gl, build, mesh, count, NEAR, FAR, photos = []) {
  const N = 512, SUN = [-.56, .72, .41], len = Math.hypot(...SUN), sun = SUN.map(v => v / len);
  // Repeatable value noise with a period, so every texture tiles.
  const table = new Float32Array(65536); let seed = 41;
  for (let i = 0; i < table.length; i++) { seed = (seed * 1664525 + 1013904223) >>> 0; table[i] = seed / 4294967296; }
  const at = (x, y, k) => table[(x * 197 + y * 7919 + k * 3571) & 65535];
  function grid(px, py, k) {     // one noise layer, px by py cells
    const out = new Float32Array(N * N), fx = [], ix = [], jx = [];
    for (let x = 0; x < N; x++) { const u = x * px / N, i = Math.floor(u), f = u - i; ix[x] = i; jx[x] = (i + 1) % px; fx[x] = f * f * (3 - 2 * f); }
    for (let y = 0; y < N; y++) {
      const v = y * py / N, j = Math.floor(v), t = v - j, g = t * t * (3 - 2 * t), j1 = (j + 1) % py;
      for (let x = 0; x < N; x++) {
        const f = fx[x], a = at(ix[x], j, k), b = at(jx[x], j, k), c = at(ix[x], j1, k), d = at(jx[x], j1, k);
        out[y * N + x] = (a + (b - a) * f) * (1 - g) + (c + (d - c) * f) * g;
      }
    }
    return out;
  }
  function cloud(px, octaves, k, py = px) {
    const out = new Float32Array(N * N); let amp = .5, sum = 0;
    for (let o = 0; o < octaves; o++, amp /= 2) { const g = grid(px << o, py << o, k + o); for (let i = 0; i < out.length; i++) out[i] += g[i] * amp; sum += amp; }
    for (let i = 0; i < out.length; i++) out[i] /= sum;
    return out;
  }
  const layers = [];
  // height makes the relief, tone multiplies the surface colour, extra is used per material.
  function layer(relief, fn) {
    const h = new Float32Array(N * N), data = new Uint8Array(N * N * 4);
    for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++, i++) {
      const [a, tone, extra] = fn(x, y, i); h[i] = a;
      data[i * 4 + 2] = Math.max(0, Math.min(255, tone * 127.5)); data[i * 4 + 3] = Math.max(0, Math.min(255, extra * 255));
    }
    for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++, i++) {
      const dx = (h[y * N + (x + N - 1) % N] - h[y * N + (x + 1) % N]) * relief, dy = (h[((y + N - 1) % N) * N + x] - h[((y + 1) % N) * N + x]) * relief;
      const l = 127 / Math.hypot(dx, dy, 1);
      data[i * 4] = 128 + dx * l; data[i * 4 + 1] = 128 + dy * l;
    }
    layers.push(data);
  }
  const fine = grid(256, 256, 1), mid = cloud(24, 4, 5), wide = cloud(4, 6, 11), other = cloud(7, 5, 23), grit = grid(170, 170, 31);
  const long = cloud(64, 2, 40, 4), blade = grid(200, 46, 44), cross = grid(46, 200, 47);
  layer(1.6, (x, y, i) => [mid[i] * .7 + fine[i] * .3, 1 + (wide[i] - .5) * .3 + (fine[i] - .5) * .08, other[i]]);                 // 0 plaster
  layer(2.6, (x, y, i) => {                                                                                                          // 1 brick, 8 by 16
    const row = y >> 5, sx = (x + (row & 1) * 32) % N, col = sx >> 6, u = sx & 63, v = y & 31;
    const edge = Math.min(u, 63 - u, v, 31 - v) + (mid[i] - .5) * 2.4, joint = Math.max(0, Math.min(1, 2.6 - edge));
    return [(1 - joint) * .8 + grit[i] * .22, .74 + at(col, row, 71) * .5 + (grit[i] - .5) * .24 + (wide[i] - .5) * .2, joint];
  });
  layer(2.2, (x, y, i) => [grit[i] * .6 + fine[i] * .4, .95 + (grit[i] - .5) * .42 + (fine[i] - .5) * .3 + (wide[i] - .5) * .34, other[i]]);   // 2 asphalt
  layer(1.3, (x, y, i) => {                                                                                                          // 3 concrete
    const crack = Math.max(0, 1 - Math.abs(other[i] - .5) * 130) * Math.max(0, Math.min(1, (wide[i] - .56) * 9)) * .6;
    return [mid[i] * .6 + fine[i] * .25 - crack * .6, 1 + (wide[i] - .5) * .55 + (mid[i] - .5) * .22 + (fine[i] - .5) * .14 - crack * .35, other[i]];
  });
  layer(3, (x, y, i) => { const b = Math.max(blade[i], cross[i]); return [b, .42 + b * .82 + (mid[i] - .5) * .4, wide[i]]; });         // 4 grass
  {                                                                                                                                  // 5 leaves
    const tone = new Float32Array(N * N).fill(.34), mask = new Float32Array(N * N), high = new Float32Array(N * N);
    for (let k = 0; k < 1250; k++) {
      const cx = at(k, 3, 90) * N, cy = at(k, 7, 91) * N, a = at(k, 11, 92) * 6.283, L = 13 + at(k, 13, 93) * 11, W = L * .4, t = .5 + (k / 1250) * .45 + at(k, 17, 94) * .4;
      const c = Math.cos(a), s = Math.sin(a);
      for (let y = -L | 0; y <= L; y++) for (let x = -L | 0; x <= L; x++) {
        const u = (x * c + y * s) / L, v = (-x * s + y * c) / W, d = u * u + Math.abs(v) * (1 + u * u);
        if (d < 1) { const i = ((cy + y + N | 0) % N) * N + (cx + x + N | 0) % N; tone[i] = t * (Math.abs(v) < .12 ? 1.18 : 1 - .18 * d); mask[i] = 1; high[i] = k / 1250 + .25 * (1 - d); }
      }
    }
    layer(2, (x, y, i) => [high[i], tone[i], mask[i]]);
  }
  layer(0, (x, y, i) => [0, wide[i] * 2, other[i]]);                                                                                  // 6 soft variation
  layer(9, (x, y, i) => [Math.sin(x / N * Math.PI * 32) * .5, 1 + (long[i] - .5) * .5 + (mid[i] - .5) * .16 + Math.sin(x / N * Math.PI * 32) * .05, wide[i]]);  // 7 sheet metal

  const strand = cloud(20, 3, 61, 3), knot = cloud(6, 4, 67);
  layer(5, (x, y, i) => { const r = 1 - Math.abs(strand[i] * 2 - 1) * 2.2, h = Math.max(0, r) * .8 + mid[i] * .3; return [h, .62 + h * .55 + (knot[i] - .5) * .5, knot[i]]; });   // 8 bark

  const tiles = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, tiles);
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 10, gl.RGBA8, N, N, layers.length);
  layers.forEach((data, i) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, N, N, 1, gl.RGBA, gl.UNSIGNED_BYTE, data));
  gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  const sharp = gl.getExtension('EXT_texture_filter_anisotropic');
  if (sharp) gl.texParameterf(gl.TEXTURE_2D_ARRAY, sharp.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(sharp.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));

  const real = photos.length >= 7, spots = photos[7]?.spots || [], pictures = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, pictures);
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY, real ? 11 : 1, gl.SRGB8_ALPHA8, real ? 1024 : 1, real ? 1024 : 1, 8);
  if (real) {
    photos.forEach((p, i) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, 1024, 1024, 1, gl.RGBA, gl.UNSIGNED_BYTE, p.image));
    gl.generateMipmap(gl.TEXTURE_2D_ARRAY); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    if (sharp) gl.texParameterf(gl.TEXTURE_2D_ARRAY, sharp.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(sharp.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  }
  const list = (type, items) => `${type}[7](${items.map(v => `${type}(${v.map(a => a.toFixed(4)).join(',')})`).join(',')})`;
  const facts = `const bool REAL=${real}; const vec2 UNITS[7]=${list('vec2', real ? photos.slice(0, 7).map(p => p.units) : Array(7).fill([1, 1]))};
    const vec3 MEAN[7]=${list('vec3', real ? photos.slice(0, 7).map(p => p.mean) : Array(7).fill([1, 1, 1]))};
    const int SPOTS=${spots.length}; const vec3 LAID[18]=vec3[18](${Array.from({length: 6}, (_, i) => spots[i] || {o: [0, 0, 0], u: [0, 0, 0], v: [0, 0, 0]}).flatMap(s => [s.o, s.u, s.v]).map(v => `vec3(${v.map(a => a.toFixed(7)).join(',')})`).join(',')});`;

  // Sun view of the whole campus. Corners of its bounding block give the frame.
  const norm = v => { const l = Math.hypot(...v); return v.map(a => a / l); };
  function shadowFrame(sun) {
  const side = norm([sun[2], 0, -sun[0]]), over = [sun[1] * side[2] - sun[2] * side[1], sun[2] * side[0] - sun[0] * side[2], sun[0] * side[1] - sun[1] * side[0]];
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const x of [165, 1435]) for (const y of [-6, 105]) for (const z of [140, 935]) [side, over, sun].forEach((d, i) => {
    const v = d[0] * x + d[1] * y + d[2] * z; lo[i] = Math.min(lo[i], v); hi[i] = Math.max(hi[i], v);
  });
  return [side, over, sun].map((d, i) => { const k = 2 / (hi[i] - lo[i]) * (i === 2 ? -1 : 1); return [...d.map(v => v * k), -(hi[i] + lo[i]) / 2 * k]; });
  }
  let frame = shadowFrame(sun);
  const SIZE = Math.min(4096, gl.getParameter(gl.MAX_TEXTURE_SIZE));
  const place = `layout(location=0) in vec3 position; uniform vec4 fx,fy,fz; out float up;
    void main(){vec4 p=vec4(position*665.+vec3(759.,0.,512.),1.);up=p.y;gl_Position=vec4(dot(p,fx),dot(p,fy),dot(p,fz),1.);}`;
  const cast = build(place, 'precision mediump float; void main(){}');
  const tall = build(place, 'precision highp float; in float up; out vec4 o; void main(){o=vec4(vec3(clamp(up/110.,0.,1.)),1.);}');
  function render(p, rows, size) {
    gl.viewport(0, 0, size, size); gl.useProgram(p.program);
    ['fx', 'fy', 'fz'].forEach((k, i) => gl.uniform4fv(p.at(k), rows[i]));
    gl.bindVertexArray(mesh); gl.drawElements(gl.TRIANGLES, count, gl.UNSIGNED_INT, 0);
  }
  const texture = (size, format, levels) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, levels, format, size, size);
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t; };
  const target = gl.createFramebuffer(), depth = texture(SIZE, gl.DEPTH_COMPONENT16, 1);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
  for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.LINEAR);
  gl.enable(gl.DEPTH_TEST); gl.depthMask(true);
  gl.bindFramebuffer(gl.FRAMEBUFFER, target); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, depth, 0);
  gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.clear(gl.DEPTH_BUFFER_BIT);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw Error('Shadow map unavailable');
  gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); render(cast, frame, SIZE); gl.disable(gl.POLYGON_OFFSET_FILL);
  // Heights seen from above, blurred by mipmaps, tell how much sky a point can see.
  const HS = 1024, heights = texture(HS, gl.RGBA8, 11), rb = gl.createRenderbuffer(), box = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, box); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, heights, 0);
  gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, HS, HS);
  gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb);
  gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  render(tall, [[2 / 1300, 0, 0, -800 * 2 / 1300], [0, 0, 2 / 1300, -540 * 2 / 1300], [0, -.008, 0, .3]], HS);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(box); gl.deleteRenderbuffer(rb);
  gl.bindTexture(gl.TEXTURE_2D, heights); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);

  const shared = `precision highp float; precision highp sampler2DArray; precision highp sampler2DShadow;
    uniform sampler2DArray tiles; uniform vec3 SUN,beam,fill,rim,dome;
    uniform float night,hazeRange,clockS,cloudiness;
    vec3 sky(vec3 d){
      float y=max(d.y,0.); vec3 c=mix(rim,dome,pow(min(1.,y*1.25),.62));
      c+=beam*(.07*pow(max(dot(d,SUN),0.),6.)+.42*pow(max(dot(d,SUN),0.),145.));
      return c;
    }
    vec3 finish(vec3 c){c*=.92;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(1./2.2));}`;
  const back = build(`uniform vec3 rightAxis,upAxis,ahead; uniform vec2 focal; out vec3 ray;
    void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);ray=ahead+rightAxis*p.x/focal.x+upAxis*p.y/focal.y;gl_Position=vec4(p,1.,1.);}`,
  shared + `in vec3 ray; out vec4 pixel;
    void main(){
      vec3 d=normalize(ray),c=sky(d);
      if(d.y>0.){
        vec2 q=d.xz/(d.y+.16)+clockS*vec2(.008,.002);
        float a=textureLod(tiles,vec3(q*.11,6.),0.).b*.65+textureLod(tiles,vec3(q*.31+.3,6.),0.).a*.35;
        float k=smoothstep(.47,.68,a+.14*cloudiness)*smoothstep(.0,.16,d.y);
        c=mix(c,mix(rim*.86,rim*1.1+beam*.18,smoothstep(.5,.75,a)),k*.8);
        c+=beam*3.*smoothstep(.99955,.9998,dot(d,SUN));
      }else c=mix(c,rim*.42,min(1.,-d.y*4.));
      if(d.y<.28){
        // Two continuous ridges in direction space, with stronger haze at the far crest.
        vec2 u=normalize(d.xz);
        vec2 hills=textureLod(tiles,vec3(u*.83,6.),1.).ba;
        float edge=.042+.19*hills.x+.028*textureLod(tiles,vec3(u*5.,6.),1.).a;
        c=mix(c,rim*vec3(.57,.67,.79),1.-smoothstep(edge,edge+.002,d.y));
        edge=.026+.135*hills.y+.016*textureLod(tiles,vec3(u*8.,6.),1.).b;
        c=mix(c,rim*vec3(.31,.36,.43),1.-smoothstep(edge,edge+.002,d.y));
        c=mix(c,rim*.71,.46*(1.-smoothstep(.0,.085,d.y)));
      }
      // A small flock crosses the sky intermittently. No motion in reduced mode.
      if(clockS>0. && night<.5 && d.y>.18){
        float phase=mod(clockS,53.);
        if(phase<19.) for(int i=0;i<3;i++){
          float j=float(i),a=phase*.12+j*.048-1.15;
          vec2 v=vec2(dot(d.xz,vec2(cos(a),sin(a))),d.y-.31-.045*sin(phase*.2)-.018*j);
          float wing=abs(v.x);
          if(wing<.011 && d.z<0.) c*=.32+.68*smoothstep(.0006,.0024,abs(v.y-wing*(.24+.53*sin(clockS*9.+j))));
        }
      }
      pixel=vec4(finish(c),1.);
    }`);
  const scene = build(`layout(location=0) in vec3 position; layout(location=1) in vec3 rgb; layout(location=3) in vec4 surface;
    uniform vec3 eye,rightAxis,upAxis,ahead; uniform vec2 focal;
    uniform float clockS;
    out vec3 color,rel,spot,soft; out vec2 leaf; flat out vec2 info;
    void main(){
      vec3 p=position*665.+vec3(759.,0.,512.);
      if(surface.x==10. && clockS>0.) p.xz+=vec2(.31,.14)*sin(clockS*1.85+p.z*.16+p.x*.08)*smoothstep(3.,21.,p.y);
      rel=p-eye; spot=p;
      float d=dot(rel,ahead);
      gl_Position=vec4(focal*vec2(dot(rel,rightAxis),dot(rel,upAxis)),(d*${(FAR + NEAR).toFixed(1)}-${(2 * FAR * NEAR).toFixed(1)})/${(FAR - NEAR).toFixed(1)},d);
      soft=vec3(0.);
      if(surface.x!=7.&&surface.x!=10.&&surface.z+surface.w>0.){       // unpack the shared normal of a rounded shape
        vec2 q=(surface.zw-1.)/127.-1.; soft=vec3(q.x,1.-abs(q.x)-abs(q.y),q.y);
        if(soft.y<0.) soft.xz=(1.-abs(soft.zx))*vec2(soft.x<0.?-1.:1.,soft.z<0.?-1.:1.);
        soft=normalize(soft);
      }
      color=rgb; info=surface.xy; leaf=surface.x>15.5?vec2(surface.y/255.,0.):surface.zw/127.5-1.;
    }`, shared + facts + `uniform sampler2DArray pictures; in vec3 color,rel,spot,soft; in vec2 leaf; flat in vec2 info; out vec4 pixel;
    uniform highp sampler2DShadow shade; uniform sampler2D heights,pools; uniform vec4 fx,fy,fz;
    float lit(vec3 p){
      vec4 q=vec4(p,1.); vec3 s=vec3(dot(q,fx),dot(q,fy),dot(q,fz))*.5+.5;
      if(any(lessThan(s,vec3(0.)))||any(greaterThan(s,vec3(1.)))) return 1.;
      float e=.75/${SIZE}.;
      return .25*(texture(shade,s+vec3(e,.4*e,0.))+texture(shade,s+vec3(-.4*e,e,0.))+texture(shade,s+vec3(-e,-.4*e,0.))+texture(shade,s+vec3(.4*e,-e,0.)));
    }
    void main(){
      float dist=length(rel); vec3 view=rel/dist, n=normalize(cross(dFdx(rel),dFdy(rel))), base=pow(color,vec3(2.2)); base=mix(vec3(dot(base,vec3(.3,.55,.15))),base,color.g>.5&&color.b<.45?1.12:.86)*.7;
      int m=int(info.x+.5); bool water=m==255; int laid=water?-1:m-16; if(water||laid>=0)m=0; bool vehicleGlass=m==15; if(vehicleGlass)m=7; float a=info.y*${(Math.PI / 512).toFixed(8)};
      vec3 A=vec3(cos(a),0.,sin(a)),B=vec3(-A.z,0.,A.x),t=abs(dot(n,A))<abs(dot(n,B))?A:B,b=vec3(0.,1.,0.);
      bool level=n.y>.72; vec2 uv=vec2(dot(spot,t),spot.y);
      if(m==8){b=abs(t.x-A.x)<.001?B:A;uv=vec2(dot(spot,t),dot(spot,b));}
      if(m==8&&abs(n.y)<.35){m=1;b=vec3(0.,1.,0.);uv=vec2(dot(spot,t),spot.y);}
      else if(m!=8&&(level||n.y<-.72)){t=vec3(1.,0.,0.);b=vec3(0.,0.,1.);uv=spot.xz;if(m==2)m=4;if(m==1)m=0;}
      if(dot(soft,soft)>.2){vec3 s=normalize(soft);n=dot(s,n)<0.?-s:s;}
      // plain, plaster, brick, asphalt, concrete, grass, leaves, glass, roof
      if(m==5||m==6||m==10) base=mix(base,dot(base,vec3(.3,.6,.1))*vec3(.82,1.,.42),.55);     // dusty olive greens
      int k=!REAL?-1:m==1?0:m==2?1:m==3?2:m==4?3:m==5?4:m==12?5:m==11?6:-1;
      if(!REAL&&(m==11||m==12)) m=4;
      float size=m==1?26.:m==3?11.:m==4?34.:m==5?9.:m==6?9.5:m==10?4.:m==8?7.6:m==0?18.:m==13?5.:m==14?1.5:1.;
      vec2 st=m==2?uv/vec2(11.6,7.6):uv/size;
      float id=m==1||m==0?0.:m==2?1.:m==3?2.:m==4?3.:m==5?4.:m==6||m==10||m==14?5.:m==8?7.:m==13?8.:6.;
      if(m==13) st=vec2(uv.x/4.2,uv.y/9.);
      if(m==10) st=leaf*.24+a*vec2(1.7,3.1);
      vec4 x=texture(tiles,vec3(st,id)); vec4 far=texture(tiles,vec3(level?spot.xz/190.:vec2(uv.x/90.,uv.y/140.),6.));
      float tone=x.b*2.,bump=1.,ground=(1.-smoothstep(0.,7.,spot.y))*(1.-smoothstep(.3,.7,n.y));
      if(m==7||m==9) tone=1.;
      if(m==14){tone=mix(.72,1.2,x.b)*mix(.8,1.12,n.y*.5+.5);bump=.5;}
      if(m==10){
        // Leaf clusters fade into the crown with distance.
        if(x.a<.5||dot(leaf,leaf)>.55+.45*x.b||dist>520.) discard;
        base*=vec3(.62,.66,.5)*(.8+.4*fract(a*7.)); bump=.4;
      }
      vec3 photo=vec3(1.),slope=vec3(0.); float metal=0.;
      if(laid>=0&&laid<SPOTS){
        vec3 o=LAID[laid*3],U=LAID[laid*3+1],V=LAID[laid*3+2]; vec2 q=vec2(dot(spot-o,U),dot(spot-o,V));
        vec3 seen=texture(pictures,vec3(q,7.)).rgb; float show=smoothstep(.1,.8,leaf.x);
        if(laid<2&&dist<60.){
          vec3 w=vec3(.3,.6,.1); float e=.0011,here=dot(seen,w);
          slope=(normalize(U)*(here-dot(texture(pictures,vec3(q+vec2(e,0.),7.)).rgb,w))+normalize(V)*(here-dot(texture(pictures,vec3(q+vec2(0.,e),7.)).rgb,w)))*.7*show*(1.-smoothstep(25.,60.,dist));
        }
        base=mix(base,seen*(laid==1?.62:.86),show);
        if(laid<2) metal=smoothstep(.45,.72,1.-base.b/max(base.r,.01))*smoothstep(.42,.58,base.g/max(base.r,.01));
      }
      if(k>=0){
        // The photo repeats, so a turned second copy takes over in patches. Brick, slate and stone keep their courses.
        bool loose=k!=1&&k<5; vec2 q=uv/UNITS[k]; if(!level) q.y=-q.y;
        vec2 q2=loose?vec2(uv.y,-uv.x)/UNITS[k]*.83+.37:q+vec2(.5,0.);
        float swap=smoothstep(.42,.58,texture(tiles,vec3(uv/61.,6.)).a);
        vec4 p=texture(pictures,vec3(q,k)); if(loose) p=mix(p,texture(pictures,vec3(q2,k)),swap);
        photo=p.rgb/MEAN[k];
        if(dist<150.&&(k==1||k>4)){
          vec3 w=vec3(.3,.6,.1); float e=.0022,here=dot(p.rgb,w);
          slope=(t*(here-dot(texture(pictures,vec3(q+vec2(e,0.),k)).rgb,w))+b*(level?1.:-1.)*(here-dot(texture(pictures,vec3(q+vec2(0.,e),k)).rgb,w)))/dot(MEAN[k],w)*(1.-smoothstep(70.,150.,dist));
        }
        photo=mix(photo,vec3(1.),smoothstep(250.,900.,dist)*.4);
      }
      if(laid>=0){tone=1.;bump=0.;}
      else if(m==0){tone=mix(1.,tone,.5);bump=.3;}
      if(m==1){
        float runs=texture(tiles,vec3(uv.x/16.,uv.y/260.,6.)).a;
        base*=mix(vec3(1.),vec3(.7,.66,.58),smoothstep(.5,.78,runs)*.45);
        base*=mix(vec3(1.),vec3(.58,.54,.46),ground*smoothstep(.25,.75,x.a+.35*ground)*.8); bump=.28;
        if(k>=0){base*=mix(vec3(1.),photo,.9);tone=mix(1.,tone,.5);}
      }
      if(m==2&&k>=0){base=mix(base,MEAN[1]*1.5,.4)*photo*mix(.85,1.12,far.b);tone=1.;bump=0.;}
      else if(m==2){base=mix(base*tone*1.05,vec3(.36,.32,.27),x.a*.75);tone=1.;}
      if(m==3){base=mix(base,vec3(dot(base,vec3(.33))),.5)*mix(.62,1.05,far.b);if(k>=0){base*=photo;tone=1.;}}
      if(m==4) base*=mix(vec3(.58,.57,.55),vec3(.9,.88,.84),far.b);
      if(m==4&&k>=0){base*=mix(vec3(1.),photo,.9);tone=mix(1.,tone,.5);}
      if(m==11||m==12){base=MEAN[k]*photo*(m==12?.62:.8)*mix(.8,1.1,far.b);tone=1.;bump=0.;}
      if(m==5&&k>=0){base=mix(MEAN[4]*.75,base*.8,.5);base=mix(vec3(dot(base,vec3(.3,.6,.1))),base,.8)*photo*mix(vec3(.72,.86,.7),vec3(1.04,1.,.92),smoothstep(.38,.66,far.b*.6+far.a*.4));tone=1.;bump=.35;}
      else if(m==5){base=mix(base*vec3(.46,.54,.36),base*vec3(.86,.74,.52),smoothstep(.35,.7,far.b*.6+x.a*.4));bump=1.;}
      if(m==6){
        float near=1.-smoothstep(120.,420.,dist);
        if(x.a<.5*near) discard;
        base*=vec3(.58,.62,.46)*mix(.8,1.25,far.a);
      }
      if(m==8) base*=mix(vec3(1.06),vec3(.66,.58,.52),smoothstep(.5,.72,far.a*.6+x.a*.4));
      if((m==3||m==4)&&spot.y<1.8) base*=mix(.68,1.06,smoothstep(.22,.64,far.a*.55+x.a*.45));
      if(m==5) base*=mix(vec3(1.),vec3(1.39,1.02,.69),smoothstep(.47,.74,far.a));
      base*=tone;
      vec3 N=normalize(n+bump*((x.r*2.-1.)*t+(x.g*2.-1.)*b)*(m==7?0.:1.)+slope*.5);
      float film=0.;
      if(water){
        // Standing water, seen through to its bed. Weed and silt shift with the view, so they lie below the surface. All of it is a guess.
        float deep=spot.y<0.?1.5:.3; vec2 down=view.xz/max(.35,-view.y)*deep;
        vec4 murk=texture(tiles,vec3(spot.xz/23.,6.)),bed=texture(tiles,vec3((spot.xz+down)/9.,6.)),weed=texture(tiles,vec3((spot.xz+down*.55)/5.,5.)),patches=texture(tiles,vec3((spot.xz+down*.55)/31.+.4,6.));
        base=mix(vec3(.035,.032,.017),vec3(.095,.08,.045),bed.b);
        base=mix(base,mix(vec3(.018,.04,.01),vec3(.07,.125,.028),weed.b),smoothstep(.44,.56,patches.b)*mix(.55,.95,smoothstep(.2,.7,weed.a)));
        base*=mix(.7,1.,murk.b);
        if(deep>1.&&dist<34.){
          // Mosquito larvae, about twice life size. Each hangs still, then wriggles to a new spot.
          vec2 cell=floor(spot.xz/.42); vec3 h=fract(sin(vec3(dot(cell,vec2(12.99,78.23)),dot(cell,vec2(39.35,11.14)),dot(cell,vec2(73.16,52.24))))*4375.85);
          float turn=clockS/(5.+9.*h.x)+h.y*7.,go=fract(turn)*(5.+9.*h.x),dash=smoothstep(0.,.7,go),busy=clockS>0.?smoothstep(0.,.1,go)*(1.-smoothstep(.55,.8,go)):0.;
          vec2 last=fract(h.xy*17.+floor(turn)*vec2(.618,.414)),next=fract(h.xy*17.+(floor(turn)+1.)*vec2(.618,.414));
          vec2 q=mod(spot.xz,.42)-.21-(mix(last,next,dash)-.5)*.2; float way=6.283*(h.z+.3*mix(last.x,next.x,dash));
          q=mat2(cos(way),-sin(way),sin(way),cos(way))*q; q.y+=.028*busy*sin(q.x*48.-clockS*24.)+.006*sin(q.x*30.+h.x*6.);
          float thick=mix(.006,.012,smoothstep(-.05,.05,q.x))+.007*smoothstep(.02,.0,abs(q.x-.045)),gap=length(vec2(max(abs(q.x)-.055,0.),q.y))-thick,edge=dist*.0008;
          float here=step(.66,h.z*.45+murk.b*.75)*(1.-smoothstep(24.,34.,dist));
          base=mix(base,vec3(.2,.165,.1),here*.85*(1.-smoothstep(-edge,edge,gap)));
        }
        // Algae lies on top and dulls the reflection.
        film=smoothstep(.55,.66,murk.a*.6+texture(tiles,vec3(spot.xz/4.,6.)).b*.4);
        base=mix(base,mix(vec3(.075,.11,.022),vec3(.14,.17,.045),weed.b),film*.85);
        N=normalize(vec3((murk.r-.5)*.12,1.,(murk.g-.5)*.12));
      }
      else if(m!=0&&spot.y<-.45&&spot.y>-3.3&&abs(n.y)<.5&&spot.x>781.&&spot.x<1004.&&spot.z>655.&&spot.z<778.){
        // Walls of the open drain: wet above the water, with moss in patches.
        float up=spot.y+3.2,damp=1.-smoothstep(.35,1.1,up+(x.a-.5)*.7),grime=texture(tiles,vec3(uv/vec2(13.,6.),6.)).b,moss=smoothstep(.4,.6,grime*.7+x.a*.3+.2-up*.13);
        base=mix(base,mix(vec3(.03,.055,.014),vec3(.09,.125,.035),x.b),moss*.85)*mix(1.,.36,damp);
      }
      float direct=lit(m==10?spot+SUN*2.6:spot+n*.55),sunny=max(dot(N,SUN),0.)*step(0.,dot(n,SUN));
      if(m==6||m==5) sunny=mix(sunny,.55,.45);
      if(m==10){sunny=.62;N=normalize(vec3(0.,1.,0.)+n*.5);}
      vec2 h=(spot.xz-vec2(800.,540.))/1300.+.5;
      float shut=.42*clamp((textureLod(heights,h,2.6).r*110.-spot.y-1.)/13.,0.,1.)+.3*clamp((textureLod(heights,h,4.6).r*110.-spot.y-2.)/38.,0.,1.);
      vec3 open=mix(vec3(.3,.27,.22),vec3(.5,.62,.82),N.y*.5+.5)*(1.-shut);
      float contact=clamp((textureLod(heights,h,1.).r*110.-spot.y-.45)*.22,0.,1.);
      open*=fill*(1.-.23*contact);
      // Pale tiles and three open sides pass light around the temple room, which the height map cannot know.
      if(abs(spot.x-1003.)<7.6&&spot.z>190.8&&spot.z<204.3&&spot.y>3.&&spot.y<16.5) open=max(open,fill*vec3(.62,.6,.56)*mix(.8,1.,N.y*.5+.5));
      vec3 c=base*(beam*sunny*direct+open);
      if(night>0.){
        vec3 pool=texture(pools,spot.xz/1536.).rgb;
        c+=base*pool*night*(1.-smoothstep(6.,31.,spot.y));
        if(spot.z>851. && spot.z<861. && spot.x>677. && spot.x<747.){
          float signLight=exp(-.086*pow(abs(spot.y-32.5),2.));
          float crest=1.-smoothstep(2.,12.,distance(spot.xy,vec2(686.5,21.)));
          c+=night*(.29*signLight+crest)*base*vec3(1.95,1.07,.42);
          if(spot.y>30. && spot.y<35. && abs(spot.z-859.73)<.025 && color.b<.55) c+=night*vec3(1.7,.74,.09);
        }
        if(color.g>.97 && color.b>.93 && spot.y>16.5 && spot.y<17. && spot.x>1245. && spot.z>420. && spot.z<490.) c+=vec3(1.4,1.55,1.4)*night;
      }
      if(metal>0.){
        vec3 r=reflect(view,N); float f=.35+.5*pow(1.-max(dot(-view,N),0.),3.);
        c+=metal*base*(sky(vec3(r.x,abs(r.y),r.z))*f*(1.-.6*shut)+beam*.9*pow(max(dot(r,SUN),0.),34.)*direct);
      }
      if(water){
        vec3 r=reflect(view,N); float f=.08+.8*pow(1.-max(dot(-view,N),0.),3.);
        c+=sky(vec3(r.x,abs(r.y),r.z))*f*(1.-.7*shut)*(1.-.85*film)+beam*1.4*(1.-film)*pow(max(dot(r,SUN),0.),60.)*direct;
      }
      if(m==9){
        vec3 r=reflect(view,n); float f=.05+.6*pow(1.-max(dot(-view,n),0.),4.);
        c+=sky(vec3(r.x,abs(r.y),r.z))*f*(1.-shut)+beam*2.*pow(max(dot(r,SUN),0.),90.)*direct;
      }
      if(m==7){
        vec3 r=reflect(view,n); float wave=texture(tiles,vec3(vec2(atan(r.x,r.z)*1.6,r.y*.9),6.)).a;
        vec3 seen=mix(vec3(.07,.1,.06)*fill,sky(vec3(r.x,abs(r.y),r.z)),smoothstep(-.02,.06,r.y-.16*wave-.02));
        float f=.1+.9*pow(1.-max(dot(-view,n),0.),4.);
        c=base*open*.6+seen*f*(.55+.45*direct);
        if(!vehicleGlass && abs(n.y)<.22 && spot.y>4.){
          vec2 room=uv/vec2(17.,18.);
          float roll=leaf.x*.5+.5;
          vec2 inner=fract(room+vec2(dot(view,t),view.y)*.17/max(.35,-dot(view,n)));
          float curtain=smoothstep(.11,.14,inner.x)*(.68+.32*smoothstep(.15,.2,inner.y));
          vec3 warm=mix(vec3(1.,.52,.21),vec3(.75,.83,.85),step(.87,roll));
          c+=curtain*(1.-f)*(vec3(.023,.021,.016)*fill+night*warm*step(.62,roll)*(.35+.45*inner.y));
          c+=beam*pow(max(dot(r,SUN),0.),120.)*.65*direct;
        }
      }
      float haze=1.-exp(-pow(dist/hazeRange,1.7));
      pixel=vec4(finish(mix(c,sky(vec3(view.x,.03,view.z)),haze)),1.);
    }`);
  gl.useProgram(scene.program);
  ['fx', 'fy', 'fz'].forEach((k, i) => gl.uniform4fv(scene.at(k), frame[i].map((v, j) => v)));
  gl.uniform1i(scene.at('tiles'), 0); gl.uniform1i(scene.at('shade'), 1); gl.uniform1i(scene.at('heights'), 2); gl.uniform1i(scene.at('pictures'), 3);
  gl.useProgram(back.program); gl.uniform1i(back.at('tiles'), 0);
  // Visual studies, not surveyed solar angles. All colours are linear.
  const presets = {
    morning:[[.93,.48,.31],[2.8,2.03,1.35],[.89,1,1.16],[.97,.78,.61],[.15,.38,.79],1550,0,0],
    midday:[sun,[2.5,2.18,1.72],[.95,.95,.95],[.62,.74,.86],[.13,.3,.62],2300,0,0],
    overcast:[[.2,.95,.35],[.19,.2,.21],[1.36,1.39,1.36],[.75,.81,.86],[.31,.38,.45],1190,0,1],
    golden:[[-.96,.26,-.28],[4.3,1.57,.44],[.81,.65,.72],[1.45,.58,.24],[.16,.21,.48],1460,.13,0],
    night:[[.45,.68,-.5],[.045,.074,.15],[.085,.13,.22],[.066,.079,.144],[.004,.009,.032],1000,1,0]
  };
  const lamps=[[686.5,25.43,860.43],[490.71,41.3,508.2],[810.70,12.9,423.01],
    [878.52,27.07,342.39],[883.88,27.07,331.65],[876.73,46.32,341.50],[882.09,46.32,330.76],
    [1123.87,16.81,713.56],[1251.67,16.47,482.16],
    [1260.55,16.47,463.13],[1269.42,16.47,444.09],[1276.61,16.47,428.69]];
  // Bake overlapping spill once, keeping the fragment cost independent of lamp count.
  const pad=document.createElement('canvas'); pad.width=pad.height=1024;
  const ctx=pad.getContext('2d'); ctx.scale(2/3,2/3); ctx.globalCompositeOperation='lighter';
  function pool(x,z,r,cool=false){
    const g=ctx.createRadialGradient(x,z,0,x,z,r);
    g.addColorStop(0,cool?'#99cadc':'#ffc27b');g.addColorStop(.43,cool?'#405665':'#855125');g.addColorStop(1,'#000000');
    ctx.fillStyle=g;ctx.fillRect(x-r,z-r,r*2,r*2);
  }
  for(const [x,,z] of lamps) pool(x,z,30,x>1200);
  for(const [x,z] of [[712,857],[734,855],[749,837],[497,448],[805,430],[859,381],[1004,202],[1210,537],[912,217],[631,599],[1174,370],[1282,356]]) pool(x,z,39);
  const spill=texture(1024,gl.RGBA8,1);
  gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,pad);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.useProgram(scene.program); gl.uniform1i(scene.at('pools'),4);
  // Depth-tested light halos and a thin stream of water, in campus space.
  const sprite=build(`uniform vec3 eye,rightAxis,upAxis,ahead,source; uniform vec2 focal;
    uniform float height,span,time; uniform bool water;
    void main(){
      vec3 v=source-eye;
      if(water){float t=fract(float(gl_VertexID)/48.+time*1.45); v.y-=span*t*t; v.x+=.016*sin(t*14.+time*22.);}
      float d=dot(v,ahead);
      gl_Position=vec4(focal*vec2(dot(v,rightAxis),dot(v,upAxis)),(d*${(FAR+NEAR).toFixed(1)}-${(2*FAR*NEAR).toFixed(1)})/${(FAR-NEAR).toFixed(1)},d);
      gl_PointSize=clamp((water?.13:9.)*height*focal.y/max(d,1.),1.,186.);
    }`,`precision highp float; uniform bool water; uniform vec3 tint; out vec4 pixel;
    void main(){float r=length(gl_PointCoord-.5)*2.;pixel=vec4(tint,water?.59*(1.-smoothstep(.45,1.,r)):exp(-r*r*5.)*.29+exp(-r*r*230.));}`);
  let current=null;
  function select(key){
    if(current===key)return;
    const [dir,beam,fill,rim,dome,hazeRange,night,cloudiness]=presets[key],SUN=norm(dir);
    if(current || key!=='midday'){
      frame=shadowFrame(SUN);
      gl.bindFramebuffer(gl.FRAMEBUFFER,target);gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.POLYGON_OFFSET_FILL);render(cast,frame,SIZE);gl.disable(gl.POLYGON_OFFSET_FILL);
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    }
    for(const p of [back,scene]){
      gl.useProgram(p.program);
      for(const [k,v] of Object.entries({SUN,beam,fill,rim,dome}))gl.uniform3fv(p.at(k),v);
      for(const [k,v] of Object.entries({hazeRange,night,cloudiness}))gl.uniform1f(p.at(k),v);
    }
    ['fx','fy','fz'].forEach((k,i)=>gl.uniform4fv(scene.at(k),frame[i]));
    current=key;
  }
  function accents(eye,rightAxis,upAxis,ahead,focal,height,time,tap){
    if(current!=='night'&&!tap)return;
    gl.useProgram(sprite.program);gl.bindVertexArray(null);
    for(const [k,v] of Object.entries({eye,rightAxis,upAxis,ahead}))gl.uniform3fv(sprite.at(k),v);
    gl.uniform2fv(sprite.at('focal'),focal);gl.uniform1f(sprite.at('height'),height);gl.uniform1f(sprite.at('time'),time);
    gl.enable(gl.BLEND);gl.depthMask(false);
    if(current==='night'){
      gl.blendFunc(gl.SRC_ALPHA,gl.ONE);gl.uniform1i(sprite.at('water'),0);
      for(const pos of lamps){
        gl.uniform3fv(sprite.at('source'),pos);gl.uniform3fv(sprite.at('tint'),pos[0]>1200?[.7,.93,1]:[1,.65,.24]);
        gl.drawArrays(gl.POINTS,0,1);
      }
      gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
    }
    if(tap){
      gl.uniform1i(sprite.at('water'),1);gl.uniform3fv(sprite.at('source'),tap);
      gl.uniform1f(sprite.at('span'),tap[1]>7?1.45:.9);
      gl.uniform3fv(sprite.at('tint'),[.63,.86,.99]);gl.drawArrays(gl.POINTS,0,48);
    }
    gl.depthMask(true);gl.disable(gl.BLEND);
  }
  [[gl.TEXTURE_2D_ARRAY, tiles], [gl.TEXTURE_2D, depth], [gl.TEXTURE_2D, heights], [gl.TEXTURE_2D_ARRAY, pictures],[gl.TEXTURE_2D,spill]].forEach(([kind, t], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(kind, t); });
  return {back, scene, real,select,accents};
}
