// The village with realistic light: soft shadows, wet floor and river mirrors, contact shade, lens blur, glow.
// setTime() can change between sunset, night and morning inside one film.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { Pass, FullScreenQuad } from "three/addons/postprocessing/Pass.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";

export const FLOOR = .12, WATER = -.6;
const LIGHT = {
  sunset: { sky: ["#3a55a8", "#a77bb4", "#f79a7a", "#ffd9a0"], fog: ["#dda598", .0042], hemi: ["#b9b0e6", "#7d6470", 1.25], sun: ["#ffc08a", 3.1, [-60, 24, 44]], cloud: "#ffb48f", lamps: .55, window: 1.1, env: .6, exposure: .98, water: "#2a4a66", tint: [1, .91, .83], grade: [1.0, 1.0, .98], disc: ["#fff0c0", 46] },
  night:  { sky: ["#070a2c", "#151a5c", "#33318a", "#5d418f"], fog: ["#231f58", .0060], hemi: ["#7d84e6", "#46325e", .75], sun: ["#8ea4ff", .85, [-46, 60, 34]], cloud: "#2c2f7c", lamps: 1, window: 1.5, env: .5, exposure: 1.06, water: "#0c1440", tint: [.95, .9, .9], grade: [1.02, .99, 1.05], stars: true, disc: ["#fff6da", 26] },
  morning:{ sky: ["#2f86d2", "#7cc0ea", "#cfe9f2", "#ffeccb"], fog: ["#dcebe6", .0044], hemi: ["#d6ebff", "#a08a5c", 1.35], sun: ["#ffe2b0", 3.6, [56, 44, 30]], cloud: "#ffffff", lamps: 0, window: .15, env: .8, exposure: 1, water: "#2b7fa0", tint: [1, .985, .95], grade: [1.02, 1.0, .98], disc: ["#fffbe6", 40] },
};
export const rng = (seed = 3) => (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };

function skyTexture(L) {
  const rnd = rng(7), c = document.createElement("canvas"); c.width = 4096; c.height = 2048; const g = c.getContext("2d");
  const k = g.createLinearGradient(0, 0, 0, 1060); L.sky.forEach((s, i) => k.addColorStop([0, .5, .82, 1][i], s)); g.fillStyle = k; g.fillRect(0, 0, 4096, 2048);
  if (L.stars) for (let i = 0; i < 1500; i++) { const y = rnd(40, 960), r = rnd() ** 3 * 2.1 + .5; g.fillStyle = `rgba(${rnd() > .7 ? "255,226,190" : "214,226,255"},${rnd(.2, 1) * (1 - y / 1150)})`; g.beginPath(); g.arc(rnd(0, 4096), y, r, 0, 7); g.fill(); }
  for (let i = 0; i < 26; i++) {                       // soft layered clouds, lighter on the sun side
    const x = rnd(0, 4096), y = rnd(700, 985), w = rnd(90, 240);
    for (let q = 0; q < 26; q++) { const a = rnd(-1, 1), px = x + a * w, py = y - rnd(0, 1) * w * .26 * (1 - a * a), r = w * rnd(.12, .3) * (1 - .55 * a * a); const s = g.createRadialGradient(px, py - r * .25, 0, px, py, r); s.addColorStop(0, L.cloud + (L.stars ? "55" : "8c")); s.addColorStop(1, L.cloud + "00"); g.fillStyle = s; g.fillRect(px - r, py - r, 2 * r, 2 * r); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// ---------- mirror: draws the scene again from under a flat surface ----------
class Mirror {
  constructor(y, w, h) { this.y = y; this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cam = new THREE.PerspectiveCamera(); this.matrix = { value: new THREE.Matrix4() }; this.map = { value: this.rt.texture }; this.skins = []; this.plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -y + .02); }
  draw(renderer, scene, camera) {
    const c = this.cam, d = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion), p = camera.position, at = camera.getWorldDirection(d).add(p);
    c.position.set(p.x, 2 * this.y - p.y, p.z); c.up.set(up.x, -up.y, up.z).negate(); c.lookAt(at.x, 2 * this.y - at.y, at.z); c.projectionMatrix.copy(camera.projectionMatrix); c.projectionMatrixInverse.copy(camera.projectionMatrixInverse); c.updateMatrixWorld();
    this.matrix.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    this.skins.forEach(m => m.visible = false); renderer.clippingPlanes = [this.plane]; renderer.setRenderTarget(this.rt); renderer.clear(); renderer.render(scene, c); renderer.clippingPlanes = []; renderer.setRenderTarget(null); this.skins.forEach(m => m.visible = true);
  }
  // puts the mirror into a material. kind: "water" or "floor"
  wear(material, kind, time, on) {
    material.onBeforeCompile = s => {
      s.uniforms.mMap = this.map; s.uniforms.mMat = this.matrix; s.uniforms.mTime = time; s.uniforms.mOn = on;
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vMW;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvMW=(modelMatrix*vec4(position,1.)).xyz;");
      s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
varying vec3 vMW; uniform sampler2D mMap; uniform mat4 mMat; uniform float mTime, mOn;
float mh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float mn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mh(i),mh(i+vec2(1,0)),f.x),mix(mh(i+vec2(0,1)),mh(i+vec2(1,1)),f.x),f.y);}`)
        .replace("#include <opaque_fragment>", (kind === "water" ? `
{ vec2 q=vMW.xz; float T=mTime; vec2 w=vec2(mn(q*vec2(.9,2.6)+vec2(T*.35,T*.5))-.5, mn(q*vec2(1.1,2.2)-vec2(T*.42,-T*.3)+9.)-.5)+.45*vec2(mn(q*4.+T*.9)-.5,mn(q*4.3-T*.8+4.)-.5);
  float dist=length(cameraPosition-vMW); vec4 uv=mMat*vec4(vMW.x+w.x*.35,vMW.y,vMW.z+w.y*.5,1.); vec2 u=uv.xy/uv.w+w*vec2(.022,.07)*min(1.,9./dist);
  vec3 r=textureLod(mMap,u,.8).rgb*.6+textureLod(mMap,u+vec2(0.,.012),2.2).rgb*.4; vec3 V=normalize(cameraPosition-vMW); float f=.16+.84*pow(1.-max(0.,V.y+w.x*.12),3.);
  float glint=smoothstep(.80,.97,mn(q*3.1+T*.6))*.16; outgoingLight=mix(diffuseColor.rgb*(.55+.45*outgoingLight),r,clamp(f,0.,.94)*mOn)+glint*r*mOn; }` : `
{ vec4 uv=mMat*vec4(vMW,1.); vec2 u=uv.xy/uv.w; float wet=smoothstep(.30,.72,mn(vMW.xz*.42+3.)*.65+mn(vMW.xz*1.7)*.35); float rough=mix(3.6,1.4,wet);
  vec2 n=(vec2(mn(vMW.xz*9.),mn(vMW.zx*9.+5.))-.5)*.007; vec3 r=vec3(0.); for(int i=0;i<5;i++){ r+=textureLod(mMap,u+n+vec2(0.,float(i)-1.)*.006*rough,rough).rgb; } r/=5.;
  vec3 V=normalize(cameraPosition-vMW); float f=.10+.62*pow(1.-max(0.,V.y),2.8); outgoingLight+=min(r,vec3(1.6))*f*mix(.3,.95,wet)*mOn*(.45+.9*diffuseColor.rgb); }`) + "\n#include <opaque_fragment>");
    }; material.customProgramCacheKey = () => "mirror-" + kind;
  }
}

// ---------- lens: contact shade, blur by distance ----------
const VS = "varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}";
class LensPass extends Pass {
  constructor(scene, camera, w, h) {
    super(); Object.assign(this, { scene, camera }); this.main = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 }); this.main.depthTexture = new THREE.DepthTexture(w, h, THREE.FloatType);
    this.ao = new THREE.WebGLRenderTarget(w >> 1, h >> 1); const proj = { value: camera.projectionMatrixInverse }, D = { value: this.main.depthTexture };
    const common = "varying vec2 vUv;uniform sampler2D D;uniform mat4 PI;vec3 pos(vec2 u){vec4 p=PI*vec4(u*2.-1.,textureLod(D,u,0.).r*2.-1.,1.);return p.xyz/p.w;}";
    this.aoQuad = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { D, PI: proj, px: { value: new THREE.Vector2(1 / w, 1 / h) }, P: { value: camera.projectionMatrix } }, vertexShader: VS, fragmentShader: common + `uniform vec2 px;uniform mat4 P;
      void main(){ vec3 p=pos(vUv); if(-p.z>90.){gl_FragColor=vec4(1.);return;} vec3 l=pos(vUv-vec2(px.x,0.)),r=pos(vUv+vec2(px.x,0.)),b=pos(vUv-vec2(0.,px.y)),t=pos(vUv+vec2(0.,px.y));
        vec3 dx=abs(l.z-p.z)<abs(r.z-p.z)?p-l:r-p, dy=abs(b.z-p.z)<abs(t.z-p.z)?p-b:t-p; vec3 n=normalize(cross(dx,dy)); vec2 g=floor(gl_FragCoord.xy); float a0=fract(52.9829189*fract(dot(g,vec2(.06711056,.00583715))))*6.2832; float o=0.;
        for(int i=0;i<16;i++){ float k=(float(i)+.5)/16., a=a0+float(i)*2.39996; float R=.75*k; vec2 u=vUv+vec2(cos(a),sin(a))*R*vec2(P[0][0],P[1][1])*.5/-p.z; vec3 v=pos(u)-p; float d=length(v)+1e-4; o+=max(0.,dot(v/d,n)-.12)*smoothstep(1.3,.2,d); }
        gl_FragColor=vec4(vec3(clamp(1.-o/16.*2.1,0.,1.)),1.); }` }));
    this.u = { focus: { value: 8 }, blur: { value: 0 } };
    this.mix = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { C: { value: this.main.texture }, A: { value: this.ao.texture }, D, PI: proj, ...this.u, asp: { value: h / w } }, vertexShader: VS, fragmentShader: common + `uniform sampler2D C,A;uniform float focus,blur,asp;
      float ao(vec2 u,float z){float s=0.,w=0.;vec2 e=2./vec2(textureSize(C,0));for(int x=-2;x<2;x++)for(int y=-2;y<2;y++){vec2 q=u+(vec2(x,y)+.5)*e;float k=exp(-abs(-pos(q).z-z)*4./(1.+z*.12))+1e-4;s+=texture2D(A,q).r*k;w+=k;}return s/w;}
      float coc(float z){return clamp(abs(z-focus)/max(focus,.1)-.12,0.,1.5)*blur*mix(1.,.55,step(z,focus));}
      void main(){ float z=-pos(vUv).z; vec3 c=textureLod(C,vUv,0.).rgb*mix(vec3(.30,.24,.38),vec3(1.),ao(vUv,z)); float r=coc(z);
        if(blur>0.){ vec3 s=c;float w=1.; float a0=6.2832*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); for(int i=0;i<40;i++){ float k=sqrt((float(i)+.5)/40.),a=float(i)*2.39996+a0*.12; vec2 u=vUv+vec2(cos(a),sin(a)/asp)*k*max(r,.0015); float zz=-pos(u).z,rr=coc(zz); float q=zz<z-.3?smoothstep(k*r*.5,k*r+.0005,rr):smoothstep(0.,.0012,r)*(.35+smoothstep(k*r*.6,k*r+.001,rr)); vec3 t=min(textureLod(C,u,0.).rgb,vec3(6.)); s+=t*q;w+=q; } c=s/w; }
        gl_FragColor=vec4(c,1.); }` }));
  }
  render(renderer, write) {
    renderer.setRenderTarget(this.main); renderer.clear(); renderer.render(this.scene, this.camera);
    renderer.setRenderTarget(this.ao); this.aoQuad.render(renderer); renderer.setRenderTarget(this.renderToScreen ? null : write); this.mix.render(renderer);
  }
}

export async function makeWorld(canvas, { width = 1080, height = 1920, url = "assets/village.glb" } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, preserveDrawingBuffer: true, powerPreference: "high-performance" }); renderer.setPixelRatio(1); renderer.setSize(width, height, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.toneMapping = THREE.NeutralToneMapping;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, width / height, .2, 700), root = (await new GLTFLoader().loadAsync(url)).scene; scene.add(root); scene.fog = new THREE.FogExp2("#fff", .005);
  const time = { value: 0 }, riverM = new Mirror(WATER, 720, 1280), floorM = new Mirror(FLOOR, 540, 960), riverOn = { value: 0 }, floorOn = { value: 0 };

  // paint every surface with a realistic material
  const ROUGH = { pave: .5, gold: .28, metal: .3, roof_tile: .55, roof_gold: .38, roof_green: .4, leaf_gold: .4, tin_blue: .38, tin_red: .38, tin_grey: .35, clay: .5, wood: .62, wood_dark: .6, wood_pale: .62, white: .55, concrete: .8, dirt: .95, grass: 1, yard: .95 };
  const mats = new Map(), glow = [], waters = [], find = n => { const o = root.getObjectByName(n); if (!o) throw new Error("The village has nothing called " + n); return o; };
  const meshes = []; root.traverse(o => { if (o.isMesh) meshes.push(o); });
  for (const o of meshes) {
    const old = o.material, name = old.name;
    if (!mats.has(old)) {
      const m = new THREE.MeshStandardMaterial({ name, color: old.color, map: old.map, side: old.side, roughness: ROUGH[name] ?? .78, metalness: /gold|metal/.test(name) ? .45 : /tin/.test(name) ? .25 : 0 });
      if (m.map) { m.color.set("#fff"); m.map.anisotropy = 16; if (!/water/.test(name)) { m.bumpMap = m.map; m.bumpScale = /pave|wood|tile|roof/.test(name) ? 3 : 1.4; } }
      if (name === "window") { m.emissive.set("#ffb24f"); glow.push([m, "window", 1]); } if (name === "lamp") { m.emissive.set("#ffc36b"); glow.push([m, "lamps", 5]); }
      if (/^(rice|leaf|palm)/.test(name) && !/gold/.test(name)) { m.emissive.copy(old.color); m.emissiveIntensity = .07; }
      if (name === "water") { m.map = null; m.roughness = .2; riverM.wear(m, "water", time, riverOn); waters.push(m); }
      mats.set(old, m);
    }
    o.material = mats.get(old); if (o.material.name === "water") riverM.skins.push(o);
    o.castShadow = !/^(grass|dirt|yard|bank|water|paddy_water|pave|hill.*)$/.test(name); o.receiveShadow = true;
    if (/market_floor/.test(o.name + o.parent.name)) { o.material = o.material.clone(); o.material.color.set("#b98363"); floorM.wear(o.material, "floor", time, floorOn); floorM.skins.push(o); }
  }
  // light
  const hemi = new THREE.HemisphereLight(), sun = new THREE.DirectionalLight(); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.0004; sun.shadow.normalBias = .04; Object.assign(sun.shadow.camera, { left: -34, right: 34, top: 34, bottom: -34, near: 1, far: 220 }); scene.add(hemi, sun, sun.target);
  const lamps = [], pool = []; root.updateMatrixWorld(true); root.traverse(o => { if (/^lamp_\d+$/.test(o.name)) lamps.push(o.getWorldPosition(new THREE.Vector3())); }); for (let i = 0; i < 9; i++) { const l = new THREE.PointLight("#ff9f4a", 0, 13, 1.6); scene.add(l); pool.push(l); }
  const dome = new THREE.Mesh(new THREE.SphereGeometry(430, 48, 32), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, depthWrite: false })); dome.renderOrder = -10; dome.frustumCulled = false; scene.add(dome);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshBasicMaterial({ fog: false, transparent: true, depthWrite: false })); disc.renderOrder = -9; scene.add(disc);
  const pm = new THREE.PMREMGenerator(renderer), kits = {};
  for (const [k, L] of Object.entries(LIGHT)) {
    const s = new THREE.Scene(), map = skyTexture(L); s.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ map, side: THREE.BackSide })));
    const ground = new THREE.Mesh(new THREE.CircleGeometry(49, 24), new THREE.MeshBasicMaterial({ color: k === "night" ? "#3a2030" : "#8a7a50" })); ground.rotation.x = -Math.PI / 2; ground.position.y = -1; s.add(ground);
    if (k === "night") for (let i = 0; i < 16; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(.7), new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffab52").multiplyScalar(9) })); b.position.set(14 * Math.cos(i * 2.4), 5 + (i % 4) * 2, 14 * Math.sin(i * 2.4)); s.add(b); }
    kits[k] = { map, env: pm.fromScene(s, .02).texture };
  }
  let now = null, L = LIGHT.night; const listeners = [];
  const world = {
    THREE, renderer, scene, camera, root, time, get L() { return L; }, get mode() { return now; }, onTime: f => listeners.push(f), get: find, spot: n => find(n).getWorldPosition(new THREE.Vector3()), pool,
    flash: 0, flashColor: new THREE.Color("#fff"),
    setTime(name) {
      if (now === name) return; now = name; L = LIGHT[name]; scene.fog.color.set(L.fog[0]); scene.fog.density = L.fog[1]; dome.material.map = kits[name].map; dome.material.needsUpdate = true; scene.environment = kits[name].env; scene.environmentIntensity = L.env;
      sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; glow.forEach(([m, k, v]) => m.emissiveIntensity = .05 + v * L[k]); waters.forEach(m => m.color.set(L.water)); disc.material.color.set(L.disc[0]).multiplyScalar(name === "night" ? 1.5 : 2.2); renderer.toneMappingExposure = L.exposure; listeners.forEach(f => f(name, L));
    },
    // focus: metres to the sharp part. blur: 0 to 1. mirror: "river", "floor" or ""
    render(t, { focus = 8, blur = .4, mirror = "" } = {}) {
      time.value = t; const p = camera.position; dome.position.set(p.x, 0, p.z); const d = new THREE.Vector3(...L.sun[2]).normalize(); disc.position.copy(p).addScaledVector(d, 400); disc.scale.setScalar(L.disc[1] * .62); disc.lookAt(p);
      const f = camera.getWorldDirection(new THREE.Vector3()).setY(0).normalize().multiplyScalar(20).add(p); f.set(Math.round(f.x), 0, Math.round(f.z)); sun.target.position.copy(f); sun.position.copy(f).addScaledVector(d, 110);
      hemi.color.set(L.hemi[0]).lerp(world.flashColor, Math.min(.8, world.flash)); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2] + world.flash * 1.6;
      const near = lamps.map(q => [q.distanceTo(f), q]).sort((a, b) => a[0] - b[0]); pool.forEach((l, i) => { const [r, q] = near[i], end = near[pool.length][0]; l.position.copy(q).setY(q.y - .25); l.intensity = 9 * L.lamps * Math.min(1, Math.max(0, (end - r) / (end * .3))); });
      camera.updateMatrixWorld(); renderer.shadowMap.needsUpdate = true; riverOn.value = mirror === "river" ? 1 : 0; floorOn.value = mirror === "floor" ? (now === "night" ? .95 : .4) : 0;
      if (mirror === "river") riverM.draw(renderer, scene, camera); if (mirror === "floor") floorM.draw(renderer, scene, camera);
      lens.u.focus.value = focus; lens.u.blur.value = blur * .012; bloom.strength = now === "night" ? .26 : .14; grade.uniforms.tint.value.set(...L.grade); grade.uniforms.t.value = Math.floor(t * 12); composer.render();
    },
  };
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(width, height, { type: THREE.HalfFloatType })), lens = new LensPass(scene, camera, width, height), bloom = new UnrealBloomPass(new THREE.Vector2(width, height), .4, .62, 1.0);
  const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, tint: { value: new THREE.Vector3(1, 1, 1) }, t: { value: 0 } }, vertexShader: VS, fragmentShader: `varying vec2 vUv;uniform sampler2D tDiffuse;uniform vec3 tint;uniform float t;
    void main(){ vec3 c=texture2D(tDiffuse,vUv).rgb*tint; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.04); c=mix(c,c*c*(3.-2.*c),.28); vec2 q=vUv-.5; c*=1.-.42*smoothstep(.32,.78,length(q*vec2(.95,.85))); c+=(fract(sin(dot(gl_FragCoord.xy+t,vec2(12.9898,78.233)))*43758.5453)-.5)*.012; gl_FragColor=vec4(c,1.); }` });
  composer.addPass(lens); composer.addPass(bloom); composer.addPass(new OutputPass()); composer.addPass(grade);
  const trees = root.children.filter(o => /^(palm|tree|banana|big_tree)/.test(o.name)).map((o, i) => ({ o, i, x: o.rotation.x, z: o.rotation.z })), flag = root.getObjectByName("flag");
  world.sway = t => { trees.forEach(({ o, i, x, z }) => { o.rotation.x = x + .014 * Math.sin(t * 1.3 + i * 1.7); o.rotation.z = z + .016 * Math.sin(t * 1.1 + i); }); if (flag) flag.rotation.y = .18 * Math.sin(t * 2.2); };
  world.floorMirror = floorM; world.riverMirror = riverM; return world;
}
export async function play(duration, build) {
  let last = window.__hfThreeTime ?? 0; const ready = build();
  addEventListener("hf-seek", e => { const t = last = Number(e.detail?.time) || 0; e.detail?.waitUntil?.(ready.then(d => { if (last === t) d(Math.min(duration, t)); })); });
  const draw = await ready; draw(last); window.__draw = draw; window.__timelines = window.__timelines || {}; window.__timelines.main = gsap.timeline({ paused: true }).to({}, { duration });
}
