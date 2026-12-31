// Upgraded 3D picture engine: PBR painted materials, crisp ink lines, SSAO, luminous bokeh DoF,
// wet-brick & rippling-canal planar reflections, volumetric spotlight shader, bloom, and filmic grading.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { Pass, FullScreenQuad } from "three/addons/postprocessing/Pass.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";

export const V = (x, y, z) => new THREE.Vector3(x, y, z), WATER = -1.1;
export const rng = (seed = 3) => (a = 0, b = 1) => {
  seed = (seed * 16807) % 2147483647;
  return a + (b - a) * seed / 2147483647;
};

const NOISE = `float h1(float n){return fract(sin(n*91.3458)*47453.5453);} float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);} float fb(vec2 p){return vn(p)*.55+vn(p*2.1+7.)*.3+vn(p*4.3+3.)*.15;}`;

// Procedural surface micro-patterns: c = color, L = local pos, H = half-size, W = world pos
const PATTERN = {
  plain: "",
  gloss: "",
  gold: "{ float g=fb(L.xy*9.+L.zz*7.); c*=.78+.48*g; c+=vec3(.14,.09,.02)*smoothstep(.62,.9,g); }",
  glow: "",
  wood: `{ vec3 a=abs(H); float al,ac; if(a.x>=a.y&&a.x>=a.z){al=L.x;ac=abs(N.y)>.5?L.z:L.y;}else if(a.y>=a.z){al=L.y;ac=abs(N.x)>.5?L.z:L.x;}else{al=L.z;ac=abs(N.y)>.5?L.x:L.y;} ac+=pid*7.; float g=fb(vec2(ac*34.,al*1.7+pid*31.)); float s=smoothstep(.62,.5,abs(fract(ac*13.+fb(vec2(al*1.4,ac*5.))*1.6)-.5)*2.); c*=.68+.48*g; c*=1.-.22*(1.-s); }`,
  plaster: `{ float s=fb(W.xz*1.1+W.yy*.9), d=fb(vec2((W.x+W.z)*3.,W.y*.35)); c*=.76+.34*s; c*=1.-.26*smoothstep(.52,.8,d); }`,
  brick: `{ vec2 q=abs(N.x)>.5?W.zy:W.xy; q*=vec2(3.6,8.); float r=floor(q.y); q.x+=.5*mod(r,2.); vec2 i=floor(q),f=fract(q); float e=min(min(f.x,1.-f.x)*.45,min(f.y,1.-f.y)); c*=.64+.58*h2(i+3.); c*=mix(.42,1.,smoothstep(.03,.10,e)); }`,
  tile: `{ vec2 q=vec2(abs(N.x)>abs(N.z)?W.z:W.x, length(vec2(L.y,abs(N.x)>abs(N.z)?L.x:L.z))); q*=vec2(5.2,6.5); float r=floor(q.y); q.x+=.5*mod(r,2.); vec2 i=floor(q),f=fract(q); float e=length(vec2((f.x-.5)*1.05,max(0.,.55-f.y))); c*=.68+.62*h2(i+9.); c*=mix(.42,1.,smoothstep(.56,.44,e)); c*=.84+.34*f.y; }`,
  tin: `{ float u=abs(H.x)>abs(H.z)?L.x:L.z; c*=.64+.48*abs(sin(u*21.)); c=mix(c,c*vec3(1.06,.64,.42),.70*smoothstep(.55,.78,fb(W.xz*1.6+4.))); }`,
  cloth: `{ c*=.82+.28*fb(vec2(L.x*7.+L.z*7.,L.y*1.6)+pid*9.); c*=.95+.1*sin(L.y*260.)*sin((L.x+L.z)*260.); }`,
  stripe: `{ float u=abs(H.x)>abs(H.z)?L.x:L.z; c=mix(c,vec3(.95,.89,.80),step(.5,fract(u*2.6))); c*=.86+.2*fb(W.xz*3.); }`,
  leaf: `{ c*=.58+.84*fb(W.xy*5.+W.zz*3.); }`,
  skinrough: `{ c*=.72+.48*fb(L.xy*16.+L.zz*12.); }`,
};

const common = { t: { value: 0 } };

export function paint(kind = "plain", opt = {}) {
  const m = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: kind === "gloss" ? .28 : kind === "gold" ? .26 : kind === "tile" ? .46 : .84,
    metalness: kind === "gold" ? .62 : kind === "gloss" ? .08 : 0,
    side: opt.two ? 2 : 0,
    envMapIntensity: kind === "gold" ? .95 : .60,
  });
  if (kind === "glow") { m.emissive.set("#fff"); m.emissiveIntensity = 1; }
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader
      .replace("#include <common>", "#include <common>\nattribute vec3 lp,hs;attribute float pid;varying vec3 vL,vH,vW,vNl;varying float vP;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvL=lp;vH=hs;vP=pid;vNl=normal;vec4 wq=vec4(position,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;vP=float(gl_InstanceID)*.317;\n#endif\nvW=(modelMatrix*wq).xyz;");
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vL,vH,vW,vNl;varying float vP;" + NOISE)
      .replace("#include <color_fragment>", `#include <color_fragment>
{ vec3 c=diffuseColor.rgb,L=vL,H=vH,W=vW,N=normalize(vNl); float pid=vP; ${kind === "glow" ? "" : "float hh=h1(pid+1.7); c*=.87+.26*hh; c*=mix(vec3(1.06,.98,.93),vec3(.95,1.,1.06),h1(pid*3.1+.4));"} ${PATTERN[kind]}
 ${kind === "glow" ? "" : `if(H.x+H.y+H.z>.02&&H.x>0.){ vec3 d=H-abs(L); float b=max(min(d.x,d.y),min(max(d.x,d.y),d.z)); float e=smoothstep(0.,min(.07,.35*max(H.x,max(H.y,H.z))),b); c*=mix(.72,1.,e); } c*=mix(.68,1.,smoothstep(-.02,.55,W.y+.25*step(W.y,-.05)*9.));`}
 diffuseColor.rgb=c; }`);
    if (kind === "glow") s.fragmentShader = s.fragmentShader.replace("#include <emissivemap_fragment>", "totalEmissiveRadiance*=diffuseColor.rgb;");
  };
  m.customProgramCacheKey = () => "paint-v2-" + kind;
  return m;
}

let PID = 1;
export class Kit {
  constructor() { this.parts = new Map(); }
  add(geo, color, pos = [0, 0, 0], rot = [0, 0, 0], k = 1, kind = "plain") {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(), n = g.attributes.position.count;
    if (!geo.boundingBox) geo.computeBoundingBox();
    const s = typeof k === "number" ? [k, k, k] : k, b = geo.boundingBox, mid = b.getCenter(V(0, 0, 0)), half = b.getSize(V(0, 0, 0)).multiplyScalar(.5), isBox = geo.type === "BoxGeometry";
    const lp = new Float32Array(n * 3), hs = new Float32Array(n * 3), id = new Float32Array(n), col = new Float32Array(n * 3), P = g.attributes.position, c = new THREE.Color(color), me = (PID = PID % 997 + 1);
    for (let i = 0; i < n; i++) {
      lp[i * 3] = (P.getX(i) - mid.x) * s[0]; lp[i * 3 + 1] = (P.getY(i) - mid.y) * s[1]; lp[i * 3 + 2] = (P.getZ(i) - mid.z) * s[2];
      hs[i * 3] = half.x * s[0] * (isBox ? 1 : -1); hs[i * 3 + 1] = half.y * s[1]; hs[i * 3 + 2] = half.z * s[2];
      id[i] = me; col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
    }
    g.applyMatrix4(new THREE.Matrix4().compose(V(...pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot, "YXZ")), V(...s)));
    for (const q of Object.keys(g.attributes)) if (!/^(position|normal)$/.test(q)) g.deleteAttribute(q);
    g.setAttribute("lp", new THREE.BufferAttribute(lp, 3)); g.setAttribute("hs", new THREE.BufferAttribute(hs, 3));
    g.setAttribute("pid", new THREE.BufferAttribute(id, 1)); g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    if (this.at) g.applyMatrix4(this.at);
    if (!this.parts.has(kind)) this.parts.set(kind, []);
    this.parts.get(kind).push(g);
    return this;
  }
  move(x, y, z, ry, f, k = 1) {
    const old = this.at, m = new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0)), V(k, k, k));
    this.at = old ? old.clone().multiply(m) : m; f(this); this.at = old; return this;
  }
  box(c, p, s, kind, rot) { return this.add(new THREE.BoxGeometry(...s), c, p, rot, 1, kind); }
  cyl(c, p, r1, r2, h, kind, rot, n = 14) { return this.add(new THREE.CylinderGeometry(r1, r2, h, n), c, p, rot, 1, kind); }
  ball(c, p, r, k = 1, kind, rot) { return this.add(new THREE.SphereGeometry(r, 14, 10), c, p, rot, k, kind); }
  tube(c, pts, r, kind, n = 24) { return this.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n, r, 6), c, [0, 0, 0], [0, 0, 0], 1, kind); }
  build(parent) {
    const out = new THREE.Group();
    for (const [key, list] of this.parts) {
      const [kind, o] = key.split(":"), m = paint(kind, { two: o === "two" });
      if (kind === "glow") m.emissiveIntensity = +(o || 1);
      const mesh = new THREE.Mesh(mergeGeometries(list), m);
      mesh.castShadow = kind !== "glow"; mesh.receiveShadow = true; out.add(mesh);
    }
    parent.add(out); return out;
  }
}

export function panel(w, h, draw, { px = 200, glow = .5, x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0, clear = false, layer = 0 } = {}) {
  const c = document.createElement("canvas"); c.width = Math.round(w * px); c.height = Math.round(h * px);
  const g = c.getContext("2d"); draw(g, c.width, c.height);
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 16;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map, emissive: "#fff", emissiveMap: map, emissiveIntensity: glow, roughness: .75, side: 2, transparent: clear, alphaTest: clear ? .4 : 0 }));
  m.position.set(x, y, z); m.rotation.set(rx, ry, rz, "YXZ"); m.receiveShadow = true; m.layers.set(layer);
  m.redraw = f => { g.clearRect(0, 0, c.width, c.height); f(g, c.width, c.height); map.needsUpdate = true; };
  return m;
}

export function words(g, text, x, y, size, max, fill, font = "KKoulen, Latin", stroke) {
  let s = size; g.textAlign = "center";
  do { g.font = `${s}px ${font}`; s -= 2; } while (g.measureText(text).width > max && s > 8);
  const q = g.measureText(text), yy = y + (q.actualBoundingBoxAscent - q.actualBoundingBoxDescent) / 2;
  if (stroke) { g.lineJoin = "round"; g.lineWidth = size * .16; g.strokeStyle = stroke; g.strokeText(text, x, yy); }
  g.fillStyle = fill; g.fillText(text, x, yy);
}

// Upgraded warm orange-terracotta festival bricks with wet specular reflection puddles + subtle animated glint
export function bricks() {
  const m = new THREE.MeshStandardMaterial({ color: "#fff", roughness: .56, envMapIntensity: .58 });
  m.userData.u = { mMap: { value: null }, mMat: { value: new THREE.Matrix4() }, mOn: { value: 0 }, T: common.t };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, m.userData.u);
    s.vertexShader = s.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vW;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;");
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", `#include <common>\nvarying vec3 vW;uniform sampler2D mMap;uniform mat4 mMat;uniform float mOn,T;float gE;${NOISE}
vec3 stone(vec2 p){ float road=smoothstep(-.02,.02,p.y-4.55); vec2 k=mix(vec2(2.85,5.2),vec2(1.55,2.5),road); vec2 q=p*k; float r=floor(q.y); q.x+=.5*mod(r,2.)+.10*h1(r); vec2 i=floor(q)+road*77.,f=fract(q); vec2 e2=min(f,1.-f)/k; float e=min(e2.x,e2.y),aw=length(fwidth(p)); gE=smoothstep(.004,.017+aw,e);
 float h=h2(i),h3=h2(i+31.);
 vec3 a=mix(vec3(.64,.26,.085),vec3(.92,.48,.16),h); a=mix(a,vec3(.48,.18,.10),step(.85,h3)); a=mix(a,vec3(.98,.58,.24),step(.92,h));
 vec3 b=mix(vec3(.38,.32,.43),vec3(.58,.49,.58),h); b=mix(b,vec3(.65,.52,.50),step(.85,h3));
 vec3 c=mix(a,b,road); c*=.82+.34*fb(p*7.+i*3.); c*=.88+.20*smoothstep(0.,.5,f.y); c*=mix(.32,1.,gE); c*=.82+.26*fb(p*.55); return c; }`)
      .replace("#include <color_fragment>", "#include <color_fragment>\ndiffuseColor.rgb=stone(vW.xz);")
      .replace("#include <opaque_fragment>", `{ float wet=smoothstep(.45,.66,fb(vW.xz*.38+11.)); vec2 n=(vec2(vn(vW.xz*8.+T*.12),vn(vW.zx*8.+5.-T*.09))-.5)*.009; vec4 uv=mMat*vec4(vW,1.); vec2 u=uv.xy/uv.w+n; vec3 r=vec3(0.); for(int i=0;i<5;i++) r+=textureLod(mMap,u+vec2(0.,(float(i)-2.)*.0065),mix(3.0,.75,wet)).rgb; r*=.2; vec3 E=normalize(cameraPosition-vW); float fr=.09+.68*pow(1.-max(0.,E.y),2.8); outgoingLight+=min(r,vec3(1.65))*fr*mix(.20,1.05,wet)*mOn*gE; }\n#include <opaque_fragment>`);
  };
  return m;
}

// Upgraded canal water: crisp multi-octave ripples, luminous reflection glints, shoreline shimmer
export function river() {
  const m = new THREE.MeshStandardMaterial({ color: "#0b1348", roughness: .24 });
  m.userData.u = { mMap: { value: null }, mMat: { value: new THREE.Matrix4() }, mOn: { value: 0 }, T: common.t };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, m.userData.u);
    s.vertexShader = s.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vW;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;");
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", `#include <common>\nvarying vec3 vW;uniform sampler2D mMap;uniform mat4 mMat;uniform float mOn,T;${NOISE}`)
      .replace("#include <opaque_fragment>", `{ vec2 q=vW.xz;
 vec2 w=vec2(vn(q*vec2(1.15,3.5)+vec2(T*.32,T*.48))-.5, vn(q*vec2(1.35,3.1)-vec2(T*.38,-T*.32)+9.)-.5)
       +.48*vec2(vn(q*5.2+T*.85)-.5, vn(q*5.6-T*.75+4.)-.5);
 float ds=length(cameraPosition-vW);
 vec4 uv=mMat*vec4(vW.x+w.x*.11,vW.y,vW.z+w.y*.15,1.);
 vec2 u=uv.xy/uv.w+w*vec2(.011,.048)*min(1.,9./ds);
 vec3 r=textureLod(mMap,u,.35).rgb*.64 + textureLod(mMap,u+vec2(0.,.013),1.8).rgb*.36;
 vec3 E=normalize(cameraPosition-vW);
 float f=.26+.74*pow(1.-max(0.,E.y+w.x*.1),2.35);
 float shore=smoothstep(10.8,8.7,vW.z);
 outgoingLight=mix(diffuseColor.rgb*.58,r,clamp(f,0.,.96)*mOn);
 float spark=smoothstep(.80,.96,vn(q*vec2(2.4,6.8)+T*.65));
 outgoingLight+=spark*.16*max(r,vec3(.35,.22,.55)) + shore*vec3(.18,.14,.28)*.25; }\n#include <opaque_fragment>`);
  };
  return m;
}

// Volumetric additive spotlight cone shader for hero moments on stage
export function spotlightCone(radius = 2.6, height = 5.4, color = "#ffd98a") {
  const geo = new THREE.CylinderGeometry(.24, radius, height, 36, 1, true);
  geo.translate(0, -height / 2, 0);
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { T: common.t, k: { value: 0 }, col: { value: new THREE.Color(color) } },
    vertexShader: `varying vec2 vUv; varying vec3 vN,vV; void main(){ vUv=uv; vec4 mv=modelViewMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `varying vec2 vUv; varying vec3 vN,vV; uniform float T,k; uniform vec3 col;
      void main(){ float rim=pow(abs(dot(normalize(vN),normalize(vV))),1.5);
      float vert=smoothstep(0.,.25,vUv.y)*smoothstep(1.,.65,vUv.y);
      float rays=.84+.16*sin(vUv.x*37.7+T*1.4)*sin(vUv.x*18.8-T*.9);
      float a=rim*vert*rays*k*.18; gl_FragColor=vec4(col*a,1.); }`,
  });
  const m = new THREE.Mesh(geo, mat); m.layers.set(1); m.renderOrder = 3; return m;
}

class Mirror {
  constructor(y, w, h, mat) {
    this.y = y;
    this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    this.cam = new THREE.PerspectiveCamera(); this.cam.layers.enable(1);
    this.u = mat.userData.u; this.u.mMap.value = this.rt.texture;
    this.skins = []; this.plane = new THREE.Plane(V(0, 1, 0), -y + .02);
  }
  draw(renderer, scene, camera) {
    const c = this.cam, up = V(0, 1, 0).applyQuaternion(camera.quaternion), p = camera.position, at = camera.getWorldDirection(V(0, 0, 0)).add(p);
    c.position.set(p.x, 2 * this.y - p.y, p.z); c.up.set(up.x, -up.y, up.z).negate();
    c.lookAt(at.x, 2 * this.y - at.y, at.z);
    c.projectionMatrix.copy(camera.projectionMatrix); c.projectionMatrixInverse.copy(camera.projectionMatrixInverse); c.updateMatrixWorld();
    this.u.mMat.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    this.skins.forEach(m => m.visible = false);
    renderer.clippingPlanes = [this.plane]; renderer.setRenderTarget(this.rt); renderer.clear(); renderer.render(scene, c);
    renderer.clippingPlanes = []; renderer.setRenderTarget(null);
    this.skins.forEach(m => m.visible = true);
  }
}

const VS = "varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}";

class InkPass extends Pass {
  constructor(scene, camera, w, h) {
    super(); this.scene = scene; this.camera = camera;
    this.main = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 });
    this.main.depthTexture = new THREE.DepthTexture(w, h, THREE.FloatType);
    this.S = 2;
    this.geo = new THREE.WebGLRenderTarget(w * this.S, h * this.S, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    this.geo.depthTexture = new THREE.DepthTexture(w * this.S, h * this.S, THREE.FloatType);
    this.ao = new THREE.WebGLRenderTarget(w >> 1, h >> 1);
    this.eye = camera.clone(); this.eye.layers.set(0);
    this.over = new THREE.ShaderMaterial({
      side: 2,
      vertexShader: "attribute float pid;varying vec3 n;varying float p;void main(){p=pid;\n#ifdef USE_INSTANCING\np=float(gl_InstanceID);\n#endif\n#include <beginnormal_vertex>\n#include <defaultnormal_vertex>\nn=transformedNormal;\n#include <begin_vertex>\n#include <project_vertex>\n}",
      fragmentShader: "varying vec3 n;varying float p;void main(){vec3 q=normalize(n);if(!gl_FrontFacing)q=-q;gl_FragColor=vec4(q*.5+.5,fract(p*.6180339));}",
      blending: THREE.NoBlending,
    });
    const PI = { value: camera.projectionMatrixInverse }, D = { value: this.main.depthTexture };
    const com = "varying vec2 vUv;uniform sampler2D D;uniform mat4 PI;float lz(sampler2D d,vec2 u){float z=textureLod(d,u,0.).r*2.-1.;vec4 p=PI*vec4(0.,0.,z,1.);return -p.z/p.w;}vec3 pos(vec2 u){vec4 p=PI*vec4(u*2.-1.,textureLod(D,u,0.).r*2.-1.,1.);return p.xyz/p.w;}";
    this.aoQ = new FullScreenQuad(new THREE.ShaderMaterial({
      uniforms: { D, PI, px: { value: new THREE.Vector2(1 / w, 1 / h) }, P: { value: camera.projectionMatrix } },
      vertexShader: VS,
      fragmentShader: com + `uniform vec2 px;uniform mat4 P;void main(){vec3 p=pos(vUv);if(-p.z>65.){gl_FragColor=vec4(1.);return;}vec3 l=pos(vUv-vec2(px.x,0.)),r=pos(vUv+vec2(px.x,0.)),b=pos(vUv-vec2(0.,px.y)),t=pos(vUv+vec2(0.,px.y));vec3 dx=abs(l.z-p.z)<abs(r.z-p.z)?p-l:r-p,dy=abs(b.z-p.z)<abs(t.z-p.z)?p-b:t-p;vec3 n=normalize(cross(dx,dy));float a0=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))*6.2832,o=0.;for(int i=0;i<16;i++){float k=(float(i)+.5)/16.,a=a0+float(i)*2.39996;vec2 u=vUv+vec2(cos(a),sin(a))*.55*k*vec2(P[0][0],P[1][1])*.5/-p.z;vec3 v=pos(u)-p;float d=length(v)+1e-4;o+=max(0.,dot(v/d,n)-.12)*smoothstep(1.,.15,d);}gl_FragColor=vec4(vec3(clamp(1.-o/16.*2.25,0.,1.)),1.);}`,
    }));
    this.u = { line: { value: 1 }, haze: { value: new THREE.Color("#29216c") }, blur: { value: 0 }, focus: { value: 8 } };
    this.mix = new FullScreenQuad(new THREE.ShaderMaterial({
      uniforms: { C: { value: this.main.texture }, A: { value: this.ao.texture }, G: { value: this.geo.texture }, GD: { value: this.geo.depthTexture }, D, PI, ...this.u, px: { value: new THREE.Vector2(1 / w, 1 / h) } },
      vertexShader: VS,
      fragmentShader: com + `uniform sampler2D C,A,G,GD;uniform vec2 px;uniform float line,blur,focus;uniform vec3 haze;
float ao(vec2 u){float s=0.;vec2 e=px*2.;for(int x=-2;x<2;x++)for(int y=-2;y<2;y++)s+=texture2D(A,u+(vec2(x,y)+.5)*e).r;return s/16.;}
float edge(vec2 u,float r){ float z=lz(GD,u); if(z>75.) z=75.; vec4 g=textureLod(G,u,0.); float o=0.; vec2 d[4]; d[0]=vec2(r,0.);d[1]=vec2(0.,r);d[2]=vec2(r,r)*.7;d[3]=vec2(-r,r)*.7;
 for(int i=0;i<4;i++){ vec2 q=d[i]*px; float a=min(75.,lz(GD,u+q)),b=min(75.,lz(GD,u-q)); vec4 ga=textureLod(G,u+q,0.),gb=textureLod(G,u-q,0.); float dd=abs(a+b-2.*z)/z; o=max(o,smoothstep(.012,.04,dd)); float nn=max(distance(ga.xyz,g.xyz),distance(gb.xyz,g.xyz)); o=max(o,.82*smoothstep(.22,.5,nn)); float id=step(.003,abs(ga.w-gb.w)); o=max(o,.62*id); } return o*smoothstep(62.,12.,z); }
void main(){ float zm=lz(D,vUv),zg=lz(GD,vUv); vec3 c=textureLod(C,vUv,0.).rgb;
 if(blur>0.){
   float coc=clamp((zm-focus)/max(3.5,focus*.85)-.18,0.,1.35)*blur*.0072;
   if(coc>.0004){
     vec3 s=c; float w=1.;
     for(int i=0;i<24;i++){
       float k=sqrt((float(i)+.5)/24.), a=float(i)*2.39996;
       vec2 u=vUv+vec2(cos(a),sin(a)*px.y/px.x)*k*coc;
       if(lz(D,u)>focus*.92){
         vec3 tc=min(textureLod(C,u,0.).rgb,vec3(4.5));
         float lum=max(tc.r,max(tc.g,tc.b));
         float bw=1.+smoothstep(1.05,2.6,lum)*2.2;
         s+=tc*bw; w+=bw;
       }
     }
     c=s/w;
   }
 }
 c*=mix(vec3(.26,.17,.38),vec3(1.),ao(vUv));
 if(zm>zg-.06-zg*.01){
   float r=mix(1.35,.68,smoothstep(6.,30.,zg));
   float e=.25*(edge(vUv+px*vec2(.25,.12),r)+edge(vUv+px*vec2(-.25,-.12),r)+edge(vUv+px*vec2(.12,-.25),r)+edge(vUv+px*vec2(-.12,.25),r));
   c=mix(c,c*vec3(.09,.055,.12)+vec3(.006,.003,.012),e*line*mix(1.,.35,clamp((zm-focus)/14.*blur,0.,1.)));
 }
 gl_FragColor=vec4(c,1.); }`,
    }));
  }
  render(r, write) {
    r.setRenderTarget(this.main); r.clear(); r.render(this.scene, this.camera);
    const e = this.eye, c = this.camera;
    e.position.copy(c.position); e.quaternion.copy(c.quaternion); e.projectionMatrix.copy(c.projectionMatrix); e.projectionMatrixInverse.copy(c.projectionMatrixInverse); e.updateMatrixWorld();
    this.scene.overrideMaterial = this.over; r.setRenderTarget(this.geo); r.setClearColor("#808080", 0); r.clear(); r.render(this.scene, e);
    this.scene.overrideMaterial = null; r.setClearColor("#000", 1);
    r.setRenderTarget(this.ao); this.aoQ.render(r);
    r.setRenderTarget(this.renderToScreen ? null : write); this.mix.render(r);
  }
}

function sky() {
  const R = rng(7), c = document.createElement("canvas"); c.width = 4096; c.height = 2048;
  const g = c.getContext("2d"), k = g.createLinearGradient(0, 0, 0, 1080);
  ["#06092e", "#11165e", "#272380", "#4f3796", "#864c92"].forEach((s, i) => k.addColorStop([0, .44, .72, .91, 1][i], s));
  g.fillStyle = k; g.fillRect(0, 0, 4096, 2048);
  for (let i = 0; i < 1400; i++) {
    const y = R(24, 960), r = R() ** 3 * 2.2 + .55;
    g.fillStyle = `rgba(${R() > .66 ? "255,228,186" : "216,228,255"},${R(.28, 1) * (1 - y / 1150)})`;
    g.beginPath(); g.arc(R(0, 4096), y, r, 0, 7); g.fill();
  }
  // glowing soft night clouds
  for (let i = 0; i < 34; i++) {
    const x = R(0, 4096), y = R(620, 970), w = R(130, 360);
    for (let q = 0; q < 18; q++) {
      const px = x + R(-1, 1) * w, py = y + R(-.1, .1) * w, r = w * R(.12, .30);
      const s = g.createRadialGradient(px, py, 0, px, py, r);
      s.addColorStop(0, "rgba(104,80,185,.22)"); s.addColorStop(1, "rgba(104,80,185,0)");
      g.fillStyle = s; g.fillRect(px - r, py - r, 2 * r, 2 * r);
    }
  }
  // warm crescent moon glow in upper sky
  const mx = 1650, my = 460;
  const mg = g.createRadialGradient(mx, my, 12, mx, my, 145);
  mg.addColorStop(0, "rgba(255,244,205,.85)"); mg.addColorStop(.25, "rgba(255,218,150,.28)"); mg.addColorStop(1, "rgba(255,218,150,0)");
  g.fillStyle = mg; g.fillRect(mx - 150, my - 150, 300, 300);
  g.fillStyle = "#fff6d6"; g.beginPath(); g.arc(mx, my, 26, 0, 7); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function makeWorld(canvas, width = 1080, height = 1920) {
  const renderer = new THREE.WebGLRenderer({ canvas, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(1); renderer.setSize(width, height, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.08;

  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, width / height, .15, 500);
  camera.layers.enable(1); scene.fog = new THREE.FogExp2("#282168", .0076);

  const map = sky(), dome = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 32), new THREE.MeshBasicMaterial({ map, side: 1, fog: false, depthWrite: false }));
  dome.renderOrder = -10; dome.frustumCulled = false; dome.layers.set(1); scene.add(dome);

  const es = new THREE.Scene();
  es.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ map, side: 1 })));
  for (let i = 0; i < 20; i++) {
    const b = new THREE.Mesh(new THREE.SphereGeometry(.85), new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffae54").multiplyScalar(10) }));
    b.position.set(14 * Math.cos(i * 2.4), 4 + (i % 4) * 2, 14 * Math.sin(i * 2.4)); es.add(b);
  }
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(es, .02).texture;
  scene.environmentIntensity = .46;

  const hemi = new THREE.HemisphereLight("#9698ff", "#614878", 1.32), moon = new THREE.DirectionalLight("#95a2ff", 1.05);
  moon.position.set(-30, 40, 16); scene.add(hemi, moon);

  const lamp = (c, i, p, t, a, size = 2048) => {
    const l = new THREE.SpotLight(c, i, 65, a, .75, 1.12);
    l.position.set(...p); l.target.position.set(...t); l.castShadow = true;
    l.shadow.mapSize.set(size, size); l.shadow.bias = -.0005; l.shadow.normalBias = .02;
    l.shadow.radius = 4; l.shadow.camera.near = 1; l.shadow.camera.far = 55;
    scene.add(l, l.target); return l;
  };
  const key = lamp("#ffc178", 78, [-8.5, 9.8, 12], [1, .5, -1], .64);
  const back = lamp("#ffa674", 30, [7, 8.8, -11], [0, 0, 0], .82);

  function world_bricks() { return (makeWorld.bricks = bricks()); }
  function world_river() { return (makeWorld.river = river()); }
  const floor = new Mirror(0, 540, 960, world_bricks()), water = new Mirror(WATER, 810, 1440, world_river());

  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(width, height, { type: THREE.HalfFloatType }));
  const ink = new InkPass(scene, camera, width, height);
  const bloom = new UnrealBloomPass(new THREE.Vector2(width, height), .16, .46, 1.18);
  const grade = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, t: common.t, dark: { value: 0 }, gold: { value: 0 } },
    vertexShader: VS,
    fragmentShader: `varying vec2 vUv;uniform sampler2D tDiffuse;uniform float t,dark,gold;
      void main(){
        vec3 c=texture2D(tDiffuse,vUv).rgb;
        float l=dot(c,vec3(.3,.59,.11));
        c=mix(vec3(l),c,1.06);
        c=mix(c,c*c*(3.-2.*c),.24);
        c+=vec3(.013,.005,.032)*(1.-l) + vec3(.024,.014,-.006)*smoothstep(.55,1.,l);
        if(gold>0.){ vec2 q2=vUv-vec2(.5,.48); float r=exp(-dot(q2,q2)*3.2)*smoothstep(.12,.55,length(q2)); c+=vec3(.22,.14,.03)*r*gold; }
        vec2 q=vUv-.5;
        c*=1.-.34*smoothstep(.38,.86,length(q*vec2(.95,.84)));
        c*=1.-dark;
        c+=(fract(sin(dot(gl_FragCoord.xy+floor(t*12.),vec2(12.9898,78.233)))*43758.5453)-.5)*.010;
        gl_FragColor=vec4(c,1.);
      }`,
  });
  composer.addPass(ink); composer.addPass(bloom); composer.addPass(new OutputPass()); composer.addPass(grade);

  return {
    renderer, scene, camera, hemi, moon, key, back, floor, water,
    brickMat: makeWorld.bricks, riverMat: makeWorld.river, ink, bloom,
    render(t, { mirror = "floor", blur = 0, focus = 8, dark = 0, line = 1, gold = 0 } = {}) {
      common.t.value = t;
      dome.position.copy(camera.position).setY(0);
      camera.updateMatrixWorld();
      renderer.shadowMap.needsUpdate = true;
      floor.u.mOn.value = mirror === "floor" ? 1 : 0;
      water.u.mOn.value = mirror === "water" ? 1 : 0;
      if (mirror === "floor") floor.draw(renderer, scene, camera);
      if (mirror === "water") water.draw(renderer, scene, camera);
      ink.u.blur.value = blur; ink.u.focus.value = focus; ink.u.line.value = line;
      grade.uniforms.dark.value = dark; grade.uniforms.gold.value = gold;
      composer.render();
    },
  };
}

export async function play(duration, build) {
  let last = window.__hfThreeTime ?? 0;
  const ready = build();
  addEventListener("hf-seek", e => {
    const t = last = Number(e.detail?.time) || 0;
    e.detail?.waitUntil?.(ready.then(d => { if (last === t) d(Math.min(duration, t)); }));
  });
  const draw = await ready;
  draw(last);
  window.__draw = draw;
  window.__timelines = window.__timelines || {};
  window.__timelines.main = gsap.timeline({ paused: true }).to({}, { duration });
}
