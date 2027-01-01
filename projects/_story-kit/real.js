// The real look of the world. The people stay flat 2D drawings; everything around them should look like a photo.
// 1 natural colours (real things are darker and less strong than paint in a cartoon)   2 smooth hills and rocks
// 3 thousands of real leaves on every tree, bush and pot plant                         4 grass, small stones and dry leaves on all open ground
// It works on the names of the materials in the map, so a new place or part gets the same look by itself.
import * as THREE from "three";
import { V, U, rng } from "./engine.js";
const { sin, cos, PI, max, min, floor, sqrt, abs } = Math;

// ---------- 1 natural colours ----------
const FIX = { grass: "#56663a", grass_hi: "#66743f", grass_deep: "#3f5230", lawn: "#55703a", hill: "#4d6041", hill_far: "#62746c", bank: "#75664b", dirt: "#93704c", dirt_red: "#a06b4a", dirt_red1: "#9a6646", dirt_red2: "#9a6646", p_leaf: "#94825c", p_leaf2: "#7f6c49", yard: "#98845f", grass_gold: "#857a44", p_mud: "#7d6144", soil: "#3d2c20", terrace_a: "#7c9040", terrace_b: "#a8934a",
  rock: "#7b746a", rock_dark: "#69635b", rock_hi: "#867f74", rock_moss: "#6d6c55", leaf_moss: "#56633a", stone: "#8f887c", concrete: "#9b958b", asphalt: "#595650", kerb: "#9a958c", brick: "#8c4a34", clay: "#9a4f30", gold: "#d8a03c", r_gold: "#c9973c", naga_gold: "#c8943a", naga_deep: "#8f5d1e", chrome: "#c9cdd2", metal: "#84898f", window: "#2a343c", glass: "#8fa9b3", glass_dark: "#1f2a32",
  straw: "#b39a5c", rice: "#7d9440", rice_ripe: "#b8a04c", bamboo: "#a8955a", trunk_bark: "#6b5847", trunk_dark: "#4a3c31", trunk: "#6e5a48", trunk_coco: "#8b7f6c", palm_dry: "#8f7648", log: "#6b4b36", ivory: "#ddd0b4", white: "#dcd8cd", yellow_wall: "#d3ac5c" };
export const PLAIN_GROUND = /^(grass|grass_gold|dirt|dirt_red\d?|yard|bank)$/;      // their painted picture is not used: the noise in engine.js makes the earth
const hsl = {};
export function real(name, color) {
  if (FIX[name]) return FIX[name]; const c = new THREE.Color(color); c.getHSL(hsl, THREE.SRGBColorSpace); let { h, s, l } = hsl; const set = (a, b, q) => "#" + c.setHSL(a, b, q, THREE.SRGBColorSpace).getHexString();
  if (/^(lantern|neon|lamp|flame|fire|screen|lit_|code|night|beast|fur|hide|feather|skin)/.test(name)) return set(h, s * .86, l * .95);
  if (/^leaf_(t|m|pine)/.test(name)) return set(h + (.240 - h) * .72, s * .80, min(.40, l * .88));
  if (/^(leaf|stem|green)/.test(name)) return set(h + (.250 - h) * .6, s * .74, l * .76);
  if (/^petal|tint_pink|pink/.test(name)) return set(h, s * .84, l * .90);
  if (/^(wood|r_wood|h_wood|floor_wood|wall_wood|p_)/.test(name)) return set(h, s * .78, l * .84);
  return set(h, s * .70, l * .86);      // walls, roofs, cloth, painted things
}

// ---------- 2 smooth hills and rocks ----------
// The map keeps them in flat pieces. Corners at the same point get one shared direction, but a sharp edge stays sharp.
export function smooth(g, limit = .35) {
  const p = g.attributes.position, n = g.attributes.normal, at = new Map(), A = V(), B = V(), out = new Float32Array(n.count * 3), key = i => Math.round(p.getX(i) * 50) + "," + Math.round(p.getY(i) * 50) + "," + Math.round(p.getZ(i) * 50);
  for (let i = 0; i < p.count; i++) { const k = key(i); (at.get(k) || at.set(k, []).get(k)).push(i); }
  for (const l of at.values()) for (const i of l) { A.fromBufferAttribute(n, i); const s = V(); for (const j of l) { B.fromBufferAttribute(n, j); if (A.dot(B) > limit) s.add(B); } s.normalize().toArray(out, i * 3); }
  g.setAttribute("normal", new THREE.BufferAttribute(out, 3)); return g;
}

// ---------- 3 leaves ----------
export function leafSize(thing, mat) {      // how big one bunch of leaves is, in metres. 0 = this thing keeps its own shape
  if (!/^leaf(_(t\d|m\d|b|a|pine\d?|dark|light))?$/.test(mat) || /banana|palm|lotus|tulip|bamboo|fern|tuft|flowers\d?_|food|naga|picture|trailsign|umbrella|middle_house/.test(thing)) return 0;
  if (/far_trees/.test(thing)) return .95;
  if (/pine/.test(thing)) return .52;
  if (/tree|mango/.test(thing)) return /^leaf_[tm]/.test(mat) ? .50 : 0;
  if (/bush/.test(thing)) return .26;
  if (/hedge|topiary|pot|planter|hangplant|balcony|flower_(arch|wall|tunnel)|fenceflower|rail_flowers|heart_flowers|swing_ring|rooms_for_rent/.test(thing)) return .13;
  return 0;
}
const EYE = { value: V() };
let twigs; function twigMap() {      // one bunch: a thin twig with leaves, each leaf with its own light, drawn once
  if (twigs) return twigs; const one = (needle) => { const S = 512, c = document.createElement("canvas"); c.width = c.height = S; const g = c.getContext("2d"), R = rng(needle ? 41 : 17); g.translate(S / 2, S / 2); g.lineCap = "round";
    const leaf = (x, y, a, l, w, v) => { g.save(); g.translate(x, y); g.rotate(a); const q = g.createLinearGradient(0, -w, 0, w), C = k => `rgb(${[1.02, 1, .86].map(m => floor(min(255, v * k * m))).join()})`; q.addColorStop(0, C(1.10)); q.addColorStop(.49, C(.98)); q.addColorStop(.51, C(.80)); q.addColorStop(1, C(.90)); g.fillStyle = q; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(l * .25, -w * 1.25, l * .7, -w * .9, l, 0); g.bezierCurveTo(l * .7, w * .9, l * .25, w * 1.25, 0, 0); g.fill(); g.strokeStyle = C(1.22); g.lineWidth = 1.6; g.beginPath(); g.moveTo(0, 0); g.lineTo(l * .92, 0); g.stroke(); g.restore(); };
    for (let b = 0; b < (needle ? 9 : 7); b++) { const a = b / (needle ? 9 : 7) * 6.283 + R(-.3, .3), L = R(125, 205), bend = R(-.5, .5); g.strokeStyle = "rgb(96,80,58)"; g.lineWidth = 3.2; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(cos(a) * L * .5, sin(a) * L * .5, cos(a + bend * .5) * L, sin(a + bend * .5) * L); g.stroke();
      for (let i = needle ? 2 : 1; i < (needle ? 26 : 7); i++) { const u = i / (needle ? 26 : 7), e = a + bend * .5 * u, x = cos(e) * L * u, y = sin(e) * L * u, s = i % 2 ? 1 : -1, v = R(150, 250); needle ? leaf(x, y, e + s * R(.5, .8), R(34, 52), 3.2, v) : leaf(x, y, e + s * R(.55, 1.15), R(50, 82), R(12, 19), v); } if (!needle) leaf(cos(a + bend * .5) * L * .94, sin(a + bend * .5) * L * .94, a + bend, R(48, 62), 15, R(190, 255)); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
  return (twigs = { leaf: one(false), needle: one(true) });
}
const CARD = `attribute vec4 aP,aN;attribute vec3 aC;attribute float aS;varying vec3 vCol;varying vec2 vU;uniform float T;uniform float hid[32];uniform vec3 eye;
void card(out vec3 P,out vec3 N){vec3 n=normalize(aN.xyz),u=normalize(cross(abs(n.y)>.9?vec3(1.,0.,0.):vec3(0.,1.,0.),n)),v=cross(n,u);float a=aS*6.2832,c=cos(a),s=sin(a);vec3 U_=u*c+v*s,W=v*c-u*s;float tl=(fract(aS*7.13)-.5)*1.5;W=normalize(W+n*tl);vec2 q=position.xy*(1.+min(2.2,max(0.,distance(aP.xyz,eye)/mix(15.,27.,step(.3,aP.w))-1.)*.62));
 float w=sin(T*1.25+aP.x*.6+aP.z*.4)*.5+sin(T*2.7+aS*40.)*.22;P=aP.xyz+(U_*q.x+W*q.y)*aP.w-n*dot(q,q)*aP.w*.45+vec3(.030,.010,.022)*w*min(aP.w*3.,1.);N=normalize(n+.35*(U_*q.x+W*q.y));
 vCol=aC;vU=uv;}`, HIDE = "for(int i=0;i<32;i++)if(abs(floor(aN.w+.05)-hid[i])<.5)gl_Position=vec4(2.,2.,2.,1.);";
function leafMaterial(map) {
  const m = new THREE.MeshStandardMaterial({ map, side: 2, roughness: .58, alphaTest: .42, alphaToCoverage: true });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, { T: U.T, hid: U.hid, eye: EYE, sunV: U.sunV, sunC: U.sunC });
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + CARD).replace("#include <beginnormal_vertex>", "vec3 cP,cN;card(cP,cN);vec3 objectNormal=cN;").replace("#include <begin_vertex>", "vec3 transformed=cP;").replace("#include <project_vertex>", "#include <project_vertex>\n" + HIDE);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vCol;uniform vec3 sunV,sunC;").replace("#include <color_fragment>", "diffuseColor.rgb*=vCol;")
      .replace("#include <normal_fragment_begin>", "vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;float faceDirection=1.;").replace("#include <opaque_fragment>", "{float b=pow(clamp(dot(normalize(vViewPosition),-sunV),0.,1.),3.);outgoingLight+=diffuseColor.rgb*vec3(1.05,1.10,.45)*sunC*(b*1.1+.16*clamp(.5-.5*dot(normal,sunV),0.,1.));}\n#include <opaque_fragment>"); };
  m.customProgramCacheKey = () => "kit-leaf1"; return m;
}
function leafShadow(map) { const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map, alphaTest: .45, side: 2 }); m.onBeforeCompile = s => { Object.assign(s.uniforms, { T: U.T, hid: U.hid, eye: EYE }); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + CARD).replace("#include <begin_vertex>", "vec3 cP,cN;card(cP,cN);vec3 transformed=cP;"); }; m.customProgramCacheKey = () => "kit-leafsh1"; return m; }
const quad = new THREE.PlaneGeometry(1, 1, 2, 2), mats = {}; const leafMat = k => mats[k] ||= [leafMaterial(twigMap()[k]), leafShadow(twigMap()[k])];
// puts leaves where the map has a crown (the crown itself is not drawn). list: [geometry, colour, size]. The leaves are in mixed order,
// so drawing only the first ones still looks even
function leaves(list, needle, light) {
  const D = [], R = rng(77), a = V(), b = V(), c = V(), e = V(), f = V(), n = V(), q = V(), w = V(), m_ = V(), col = new THREE.Color(), h = {}, mid = new Map();
  for (const [g] of list) { const p = g.attributes.position, pid = g.attributes.pid; for (let i = 0; i < p.count; i++) { const k = pid ? floor(pid.getX(i) + .001) : 0; let o = mid.get(k); if (!o) mid.set(k, o = [0, 0, 0, 0]); o[0] += p.getX(i); o[1] += p.getY(i); o[2] += p.getZ(i); o[3]++; } }
  for (const [g, color, size] of list) { const p = g.attributes.position, pid = g.attributes.pid, ix = g.index, T = (ix ? ix.count : p.count) / 3, dens = (size > .9 ? .8 : needle ? 4.2 : size > .3 ? 2.7 : size > .2 ? 2.4 : 2.6) / (size * size) * (light ? .5 : 1), round = size > .2; let rest = 0; col.set(color).getHSL(h);
    for (let t = 0; t < T; t++) { const i0 = ix ? ix.getX(t * 3) : t * 3, i1 = ix ? ix.getX(t * 3 + 1) : t * 3 + 1, i2 = ix ? ix.getX(t * 3 + 2) : t * 3 + 2; a.fromBufferAttribute(p, i0); b.fromBufferAttribute(p, i1); c.fromBufferAttribute(p, i2); e.subVectors(b, a); f.subVectors(c, a); n.crossVectors(e, f); const A = n.length() / 2; if (A < 1e-7) continue; n.normalize(); rest += A * dens; const id = pid ? pid.getX(i0) : 0, o = mid.get(floor(id + .001)); m_.set(o[0], o[1], o[2]).divideScalar(o[3]);
      while (rest > R()) { rest -= 1; let u = R(), v = R(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const s = size * R(.72, 1.35); q.copy(a).addScaledVector(e, u).addScaledVector(f, v); w.copy(round ? q : n); if (round) { w.sub(m_); w.y *= 1.3; w.normalize(); if (n.dot(w) < 0) n.negate(); w.lerp(n, .35).normalize(); }
        const deep = round && R() < .36 ? R(.15, .55) : 0; if (deep) q.lerp(m_, deep); else q.addScaledVector(w, R(-.1, .4) * size); col.setHSL(h.h + R(-.022, .018), h.s * R(.8, 1.1), h.l * R(.78, 1.32) * (deep ? .55 : 1)); D.push(q.x, q.y, q.z, s, w.x + R(-.5, .5), w.y + R(-.35, .6), w.z + R(-.5, .5), id, col.r, col.g, col.b, R()); } } }
  const N = D.length / 12; if (!N) return null; const order = new Uint32Array(N).map((_, i) => i); for (let i = N - 1; i > 0; i--) { const j = floor(R() * (i + 1)), x = order[i]; order[i] = order[j]; order[j] = x; }
  const g = new THREE.InstancedBufferGeometry(), put = (k, s, o) => { const d = new Float32Array(N * s); for (let i = 0; i < N; i++) for (let j = 0; j < s; j++) d[i * s + j] = D[order[i] * 12 + o + j]; g.setAttribute(k, new THREE.InstancedBufferAttribute(d, s)); }; g.index = quad.index; for (const k of ["position", "normal", "uv"]) g.setAttribute(k, quad.attributes[k]); put("aP", 4, 0); put("aN", 4, 4); put("aC", 3, 8); put("aS", 1, 11); g.instanceCount = N;
  const box = new THREE.Box3(); for (let i = 0; i < N; i++) box.expandByPoint(a.set(D[i * 12], D[i * 12 + 1], D[i * 12 + 2])); g.boundingBox = box.expandByScalar(.8); g.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); const [m, d] = leafMat(needle ? "needle" : "leaf"), o = new THREE.Mesh(g, m); o.customDepthMaterial = d; o.castShadow = o.receiveShadow = true; o.layers.set(1); o.userData.leaves = N; o.raycast = () => {}; return o;
}
export function makeLeaves(world, chunks, light) {
  const cells = [], by = new Map(); for (const q of chunks) { const k = q.cell + /pine/.test(q.name) + (q.size > .3); (by.get(k) || by.set(k, []).get(k)).push(q); }
  let total = 0; for (const l of by.values()) { const big = max(...l.map(q => q.size)), m = leaves(l.map(q => [q.geo, q.color, q.size]), /pine/.test(l[0].name), light); if (!m) continue; world.scene.add(m); const s = m.geometry.boundingSphere; cells.push({ m, n: m.userData.leaves, c: s.center, r: s.radius, big }); total += m.userData.leaves; }
  world.before.push(cam => { EYE.value.copy(cam.position); for (const q of cells) { const d = max(0, q.c.distanceTo(cam.position) - q.r * .8), full = (light ? 14 : 26) * (q.big > .3 ? 1 : .55), f = q.big > .9 ? 1 : d < full ? 1 : max(.10, (full / d) ** 1.15); q.m.visible = d < (q.big > .3 ? 230 : 55); q.m.geometry.instanceCount = floor(q.n * f); } });
  return total;
}
export function partLeaves(list) { const m = leaves(list, false, false); return m; }      // for one part in "props"

// ---------- 4 grass, small stones and dry leaves on open ground ----------
// A camera high above looks straight down and writes where the ground is, how high, and if it is grass or earth. The plants read that picture,
// so they never grow through a road, a floor, a table or a wall. They stand at fixed points of the world; only those near the camera are drawn.
export function makeTurf(world, fixed, light) {
  const SIZE = 44, px = light ? 768 : 1280, rt = new THREE.WebGLRenderTarget(px, px, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), cam = new THREE.OrthographicCamera(-SIZE / 2, SIZE / 2, SIZE / 2, -SIZE / 2, 0, 12), C = { value: new THREE.Vector2() }, G = { value: rt.texture }, near = { value: V() }, foot = { value: V(9e4, 0, 0) };
  cam.up.set(0, 0, -1); const write = k => new THREE.ShaderMaterial({ side: 2, blending: THREE.NoBlending, vertexShader: "varying float y;void main(){vec4 w=modelMatrix*vec4(position,1.);y=w.y;gl_Position=projectionMatrix*viewMatrix*w;}", fragmentShader: `varying float y;void main(){gl_FragColor=vec4(y,${k},0.,1.);}` }), W = [[0, write("0.")], [6, write("1.")], [7, write("2.")]];
  fixed.traverse(o => { const n = o.material?.name || ""; if (/^(grass|grass_gold|grass_hi|grass_deep|lawn|bank)$/.test(n)) o.layers.enable(6); else if (/^(dirt|dirt_red\d?|yard|p_mud|h_gravel)$/.test(n)) o.layers.enable(7); });
  const head = `attribute vec4 s;uniform vec2 C;uniform vec3 near,foot;uniform sampler2D G;uniform float T;varying vec3 vC;varying float vT;
float h2(vec2 p){p=fract(p*vec2(.1031,.1030)+.07);p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*17.17);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float E_;
vec4 place(float B,vec2 ahead){vec2 o=near.xz+ahead,p=mod(s.xy*B-o+B*.5,B)+o-B*.5;vec2 u=vec2(p.x-C.x,C.y-p.y)/${SIZE.toFixed(1)}+.5;vec4 g=texture2D(G,u);E_=smoothstep(B*.5,B*.5-2.,length(p-o))*step(abs(u.x-.5),.497)*step(abs(u.y-.5),.497);return vec4(p.x,g.r,p.y,g.g+.01);}`;
  const R = rng(91), seeds = n => new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: n * 4 }, () => R())), 4), meshes = [], add = (geo, n, B, ahead, mat, body, key) => { const g = new THREE.InstancedBufferGeometry(); if (geo.index) g.index = geo.index; for (const k of Object.keys(geo.attributes)) g.setAttribute(k, geo.attributes[k]); g.setAttribute("s", seeds(n)); g.instanceCount = n;
    mat.onBeforeCompile = s => { Object.assign(s.uniforms, { C, G, near, foot, T: U.T, sunV: U.sunV, sunC: U.sunC, ah: ahead }); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform vec2 ah;attribute float tall;\n" + head).replace("#include <beginnormal_vertex>", `vec4 g_=place(${B.toFixed(1)},ah);vec3 objectNormal=normal,P_=position;{${body}}`).replace("#include <begin_vertex>", "vec3 transformed=P_;");
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vC;varying float vT;uniform vec3 sunV,sunC;").replace("#include <color_fragment>", "diffuseColor.rgb*=vC;" ).replace("#include <opaque_fragment>", key === "blade" ? "{float b=pow(clamp(dot(normalize(vViewPosition),-sunV),0.,1.),3.);outgoingLight+=diffuseColor.rgb*vec3(1.05,1.1,.5)*sunC*(b*1.3+.06)*vT;}\n#include <opaque_fragment>" : "#include <opaque_fragment>");
      if (key === "blade") s.fragmentShader = s.fragmentShader.replace("#include <normal_fragment_begin>", "vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;float faceDirection=1.;"); }; mat.customProgramCacheKey = () => "kit-turf2" + key + B;
    const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.receiveShadow = true; m.layers.set(1); m.raycast = () => {}; world.scene.add(m); meshes.push(m); return m; };
  // one tuft
  const p = [], nn = [], tl = []; { const Q = rng(12); for (let i = 0; i < 7; i++) { const a = i * 2.4 + Q(0, .6), r = Q(.0, .05), x = cos(a) * r, z = sin(a) * r, out = Q(.25, .9), H = Q(.55, 1), w = Q(.0032, .0052), cx = cos(a), cz = sin(a), pt = (u, e) => { const o = out * u * u * .09, k = w * (1 - .75 * u) * e; p.push(x + cx * o - cz * k, H * (u - .22 * u * u * out), z + cz * o + cx * k); nn.push(cx * .35, 1, cz * .35); tl.push(u); }; for (const [u, v] of [[0, .5], [.5, 1]]) { pt(u, -1); pt(u, 1); pt(v, 1); if (v < 1) { pt(u, -1); pt(v, 1); pt(v, -1); } } } }
  const tuft = new THREE.BufferGeometry(); tuft.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); tuft.setAttribute("normal", new THREE.Float32BufferAttribute(nn, 3)); tuft.setAttribute("tall", new THREE.Float32BufferAttribute(tl, 1));
  const ah = [1, 2, 3, 4].map(() => ({ value: new THREE.Vector2() })), blade = `float ok=step(.9,g_.w)*step(g_.w,1.5)*E_,pa=vn(g_.xz*.9),pb=vn(g_.xz*.23+5.),far=distance(g_.xyz,cameraPosition),H=(.045+.075*s.z*s.z+.085*smoothstep(.55,.85,pa)*s.w)*mix(.45,1.,smoothstep(.35,1.1,distance(g_.xz,foot.xz)));
 float a=s.w*6.2832,c=cos(a),n=sin(a),wide=1.+far*.11;vec3 q=position;q.xz*=wide;q.xz=mat2(c,-n,n,c)*q.xz;float gust=sin(T*1.5+g_.x*.5+g_.z*.3)+.5*sin(T*3.3+g_.x*1.3);q.y*=H*1.25;q.xz+=tall*tall*H*.16*vec2(gust,sin(T*1.9+g_.z*.8));P_=ok<.05?vec3(0.,-99.,0.):g_.xyz+q*vec3(1.,ok,1.);objectNormal=normalize(vec3(normal.x*c,1.,normal.z*c));vT=tall;
 vec3 k=mix(vec3(.085,.135,.030),vec3(.165,.185,.055),pb*.8+.3*s.z);k=mix(k,vec3(.33,.27,.12),step(.90,s.z)*.8+.25*smoothstep(.55,.9,pb));vC=k*mix(.38,1.25,tall)*(.8+.4*s.w);`, bm = () => new THREE.MeshStandardMaterial({ side: 2, roughness: .72 });
  add(tuft, light ? 9000 : 34000, 13, ah[0], bm(), blade, "blade"); add(tuft, light ? 7000 : 30000, 34, ah[1], bm(), blade, "blade");
  const rock = new THREE.IcosahedronGeometry(1, 1), q = rock.attributes.position; { const H = new Map(), Q = rng(4); for (let i = 0; i < q.count; i++) { const k = [q.getX(i), q.getY(i), q.getZ(i)].map(x => x.toFixed(2)).join(); if (!H.has(k)) H.set(k, Q(.72, 1.1)); const s = H.get(k); q.setXYZ(i, q.getX(i) * s, q.getY(i) * s * .62, q.getZ(i) * s); } rock.computeVertexNormals(); rock.setAttribute("tall", new THREE.BufferAttribute(new Float32Array(q.count), 1)); smooth(rock, .2); }
  add(rock, light ? 1500 : 5200, 15, ah[2], new THREE.MeshStandardMaterial({ roughness: .92 }), `float ok=step(1.5,g_.w)*step(.3,E_),a=s.w*6.2832,c=cos(a),n=sin(a),z=(.0035+.030*pow(s.z,9.)+.006*s.w)*(.5+vn(g_.xz*.8));mat2 m=mat2(c,-n,n,c);vec3 q=position*z*vec3(1.,1.,.7+.5*s.w);q.xz=m*q.xz;P_=ok<.5?vec3(0.,-99.,0.):g_.xyz+q;objectNormal=vec3(m*normal.xz,normal.y).xzy;vT=0.;vC=mix(vec3(.17,.12,.08),vec3(.36,.31,.25),fract(s.w*7.7));`, "stone");
  const dry = new THREE.BufferGeometry().setFromPoints([[-1, 0, 0], [-.2, .12, .42], [-.2, .12, -.42], [.5, .1, .30], [.5, .1, -.30], [1, .3, 0]].map(q => V(...q))); dry.setIndex([0, 1, 2, 2, 1, 3, 2, 3, 4, 4, 3, 5]); dry.computeVertexNormals(); dry.setAttribute("tall", new THREE.BufferAttribute(new Float32Array(6), 1));
  add(dry, light ? 300 : 900, 17, ah[3], new THREE.MeshStandardMaterial({ side: 2, roughness: .8 }), `float ok=step(.9,g_.w)*step(.3,E_)*step(.42,vn(g_.xz*.35+3.)),a=s.z*6.2832,c=cos(a),n=sin(a),z=.018+.030*s.w;mat2 m=mat2(c,-n,n,c);vec3 q=position*z;q.y+=.006+(g_.w<1.5?.03:0.);q.xz=m*q.xz;P_=ok<.5?vec3(0.,-99.,0.):g_.xyz+q;objectNormal=normalize(vec3(0.,1.,0.)+.3*normal);vT=0.;vC=mix(vec3(.30,.15,.055),vec3(.42,.31,.10),fract(s.w*9.3));`, "dry");
  const F = V(), old = new THREE.Color();
  world.before.push((c, t, at) => {
    const on = at && at.y < 300 && c.position.y - at.y < 9; for (const m of meshes) m.visible = on; if (!on) return; c.getWorldDirection(F).setY(0).normalize(); near.value.copy(c.position); foot.value.copy(at); ah.forEach((a, i) => a.value.set(F.x, F.z).multiplyScalar([5.6, 15.5, 6.5, 7.5][i]));
    const cx = Math.round((c.position.x + F.x * 15) / 2) * 2, cz = Math.round((c.position.z + F.z * 15) / 2) * 2; C.value.set(cx, cz); cam.position.set(cx, at.y + .62, cz); cam.lookAt(cx, at.y - 9, cz); cam.updateMatrixWorld();
    const r = world.renderer, auto = r.autoClear, al = r.getClearAlpha(), tone = r.toneMapping, need = r.shadowMap.needsUpdate, rtOld = r.getRenderTarget(); r.getClearColor(old); r.shadowMap.needsUpdate = false; r.autoClear = false; r.toneMapping = THREE.NoToneMapping; r.setClearColor(0, 0); r.setRenderTarget(rt); r.clear(); const fog = world.scene.fog; for (const [l, m] of W) { cam.layers.set(l); world.scene.overrideMaterial = m; r.render(world.scene, cam); } world.scene.overrideMaterial = null; r.setRenderTarget(rtOld); r.setClearColor(old, al); r.autoClear = auto; r.toneMapping = tone; r.shadowMap.needsUpdate = need;
  });
}
