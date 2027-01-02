// The shared picture engine. Every story uses it, so every video has the same look.
// 1 procedural noise      2 normal mapping       3 roughness map       4 ambient occlusion
// 5 soft shadows          6 subsurface light     7 planar reflection   8 water caustics
// 9 fresnel rim light    10 volumetric fog      11 emissive bloom     12 ACES tone mapping
// plus drawn ink lines, lens blur, rain and a colour grade.
import { makeSky, readSkies } from "./sky.js";
import { MotionPass, SHUTTER } from "./motion.js";
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { Pass, FullScreenQuad } from "three/addons/postprocessing/Pass.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";

export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), RIVER = -.6;
export const rng = (seed = 7) => (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };

// ---------- light for each time of day ----------
export const LIGHT = {
  day:    { sky: ["#2c64ac", "#79a6d0", "#cddbe3"], cloud: "#fffdf8", fog: ["#b4c5d2", .0030], hemi: ["#b9cde6", "#857458", .78], sun: ["#fff0d8", 4.9, [52, 58, 44]], env: .62, lamps: 0, window: .02, shaft: [1, .95, .85], shaftK: .022, mist: .03, rim: [.25, .28, .32], exposure: .88, card: 1.30 },
  sunset: { sky: ["#3f4f7e", "#c08a78", "#f2bd80"], cloud: "#f3bfa0", fog: ["#c99a80", .0046], hemi: ["#b09eb4", "#6f594e", .95], sun: ["#ff9a50", 4.4, [-62, 24, 40]], env: .55, lamps: .6, window: .6, shaft: [1, .66, .40], shaftK: .07, mist: .06, rim: [.40, .24, .16], exposure: .98, card: 1.12 },
  // the last hour before evening: low sun, long shadows, warm dust in the air, blue sky
  golden: { sky: ["#35679f", "#88aec8", "#f0cd96"], cloud: "#ffdcc0", fog: ["#dcb888", .0030], hemi: ["#9db4d6", "#8a6645", .92], sun: ["#ffb266", 5.6, [72, 21, 15]], env: .52, lamps: .25, window: .35, shaft: [1, .70, .38], shaftK: .085, mist: .05, rim: [.45, .30, .16], exposure: .94, card: 1.18, glow: .8, cover: .545 },
  night:  { sky: ["#04060f", "#0c1428", "#232a3c"], cloud: "#232a3e", fog: ["#151b2a", .0066], hemi: ["#6c80b4", "#3f3732", .78], sun: ["#a9bdf2", 1.05, [-34, 62, 34]], env: .55, lamps: 1, window: 1.3, shaft: [.50, .58, .85], shaftK: .035, mist: .10, rim: [.16, .19, .30], exposure: 1.30, card: .86, stars: true },
  rain:   { sky: ["#66727e", "#8b979f", "#b4bdc1"], cloud: "#a3adb3", fog: ["#9da8ae", .0080], hemi: ["#c0ccd6", "#6f6a62", 1.25], sun: ["#dbe6f2", .7, [30, 74, 40]], env: .8, lamps: .55, window: .5, shaft: [.8, .87, .95], shaftK: .02, mist: .12, rim: [.22, .25, .28], exposure: 1.0, card: 1.02 },
  inside: { sky: ["#2b6cb0", "#86b4d6", "#dfe9ee"], cloud: "#ffffff", fog: ["#efe2cf", .0008], hemi: ["#f6ead8", "#8d7560", .82], sun: ["#fff0d6", 2.3, [-12, 26, 46]], env: .52, lamps: .6, window: 1.15, pane: "#d9e6f0", shaft: [1, .93, .8], shaftK: .03, mist: 0, rim: [.28, .25, .22], exposure: 1.0, card: 1.10 },
  insideNight: { sky: ["#04060f", "#0c1428", "#232a3c"], cloud: "#232a3e", fog: ["#241f26", .001], hemi: ["#f0cfa4", "#40342f", .50], sun: ["#9db0ff", .4, [-12, 26, 46]], env: .34, lamps: 1.25, window: .2, shaft: [1, .8, .6], shaftK: .02, mist: 0, rim: [.26, .20, .14], exposure: 1.15, card: .90, stars: true },
  // a sports hall: no daylight, strong white lamps from above, the same by day and by night
  arena: { sky: ["#10151d", "#1a222d", "#2a3340"], cloud: "#1a222d", fog: ["#1b222c", .0006], hemi: ["#e6edf6", "#5d6470", 1.0], sun: ["#f6f9ff", 2.5, [-9, 60, 12]], env: .50, lamps: 0, window: 1, shaft: [1, 1, 1], shaftK: .01, mist: 0, rim: [.24, .26, .30], exposure: 1.05, card: 1.08 },
};

const NOISE = `float h1(float n){return fract(sin(n*91.3458)*47453.5453);}float h2(vec2 p){p=fract(p*vec2(.1031,.1030)+.07);p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*17.17);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return vn(p)*.55+vn(p*2.1+7.)*.3+vn(p*4.3+3.)*.15;}
float caustic(vec2 p,float t){p*=1.25;vec2 i=p;float c=1.;for(int n=0;n<4;n++){float k=t*(1.-3.5/float(n+1));i=p+vec2(cos(k-i.x)+sin(k+i.y),sin(k-i.y)+cos(k+i.x));c+=1./length(vec2(p.x/(sin(i.x+k)/.005),p.y/(cos(i.y+k)/.005)));}c=1.17-pow(c/4.,1.4);return min(1.,pow(abs(c),8.));}`;

// Shared numbers that every material reads
export const U = {
  T: { value: 0 }, sunV: { value: V(0, 1, 0) }, sunC: { value: new THREE.Color() }, rimC: { value: new THREE.Color() }, wet: { value: 0 }, day: { value: 1 },
  mMap: { value: null }, mMat: { value: new THREE.Matrix4() }, mOn: { value: 0 }, mY: { value: 0 }, hid: { value: new Array(32).fill(-9) },
};
const black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true; U.mMap.value = black;

// every surface has its own noise. h: the small hills and holes at a place q (in metres). The normal map is made from it: we look at h a
// little to the right and a little up, so the light is clean and not in blocks. c: what the noise does to the colour and the shine (ro).
// q = flat position on the thing itself (so it does not swim when the thing moves), Nl = normal of the thing, s = a number for each thing, H = h
const NOISE2 = `vec3 vo(vec2 p){vec2 i=floor(p),f=fract(p);float a=9.,b=9.,k=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y),o=vec2(h2(i+g),h2(i+g+31.7))*.8+.1;float d=length(g+o-f);if(d<a){b=a;a=d;k=h2(i+g+5.3);}else if(d<b)b=d;}return vec3(a,b-a,k);}
float rid(vec2 p){return 1.-abs(2.*fb(p)-1.);}float scl(vec2 p){p.x+=.5*mod(floor(p.y),2.);vec2 f=fract(p)-vec2(.5,0.);return smoothstep(1.05,.15,length(f*vec2(1.5,1.)))*(.4+.6*f.y);}`;
const WARP = "vec2 w=q+.35*vec2(fb(q*.7+vP*3.),fb(q*.7+9.));";
const KIND = {
  wood   : { h: "float l=fb(vec2(q.x*2.,q.y*30.)+s*7.);return .0022*l+.0011*vn(vec2(q.x*9.,q.y*120.)+s)-.0022*smoothstep(.62,.75,fb(vec2(q.x*1.3,q.y*44.)+s*3.));", c: WARP + "float g=fb(vec2(q.x*2.,q.y*30.)+vP*7.),f=vn(vec2(q.x*9.,q.y*120.)+vP),n=vo(q*vec2(.9,2.7)+vP*9.).x,w1=fb(w*.8+vP);col*=.55+.62*g+.22*f;col*=1.-.45*smoothstep(.13,.02,n);col=mix(col,vec3(dot(col,vec3(.33)))*vec3(1.04,1.,.94),.45*smoothstep(.35,.75,w1));col*=.80+.34*h1(floor(vP*50.)*3.1);ro*=.80+.45*g;" },
  bark:    { h: "vec2 a=abs(N.y)>.6?q:vec2(q.x*9.,q.y*1.7);return .016*rid(a+s*5.)+.004*vn(a*5.3);", c: "vec2 a=vec2(q.x*9.,q.y*1.7);float g=rid(a+vP*5.);col*=.62+.55*g;col=mix(col,col*vec3(.72,1.02,.62),.5*smoothstep(.52,.75,fb(q*1.6+vP)));" },
  plaster: { h: "return .0016*fb(q*6.)+.0007*vn(q*70.)-.0030*smoothstep(.66,.70,fb(q*1.7+4.))-.0025*smoothstep(.018,.0,vo(q*.6+.25*fb(q*2.)).y)*step(.5,fb(q*.5+9.));", c: WARP + "float g=fb(q*1.1),d=fb(vec2(q.x*5.,q.y*.35)+3.),f=vn(q*70.),p=smoothstep(.66,.70,fb(q*1.7+4.));col*=.84+.20*g+.06*f;col*=mix(vec3(1.),vec3(.66,.62,.54),.55*smoothstep(.50,.80,d)*step(abs(Nl.y),.5));col=mix(col,vec3(.42,.39,.35),.40*p*smoothstep(.45,.65,fb(w*.4)));col*=1.-.20*smoothstep(.018,.0,vo(q*.6+.25*fb(q*2.)).y)*step(.5,fb(q*.5+9.));ro*=.9+.2*f;" },
  ground : { h: "vec3 v=vo(q*9.),y=vo(q*23.);return .020*fb(q*3.1)+.007*fb(q*17.)+.0030*vn(q*64.)+.009*smoothstep(.34,.08,v.x)*step(.80,v.z)+.0040*smoothstep(.36,.08,y.x)*step(.62,y.z);", c: WARP + "float g=fb(w*.45),f=fb(q*6.5),t=fb(q*31.);vec3 v=vo(q*9.),y=vo(q*23.);col*=.62+.34*g+.28*f+.16*t;col=mix(col,vec3(dot(col,vec3(.34)))*vec3(1.25,1.12,.96),.55*smoothstep(.45,.70,fb(w*.9+11.)));col=mix(col,mix(vec3(.13,.11,.09),vec3(.40,.36,.30),h1(v.z*9.)),.75*smoothstep(.32,.24,v.x)*step(.80,v.z));col=mix(col,mix(vec3(.12,.10,.08),vec3(.38,.33,.27),h1(y.z*7.)),.6*smoothstep(.34,.24,y.x)*step(.62,y.z));col*=1.-.34*smoothstep(.52,.72,fb(w*.28+5.));ro*=.85+.25*f;" },
  stone  : { h: "float w=.35*fb(q*2.4);return .050*fb(q*1.1+s)+.018*fb(q*5.+w)+.0050*fb(q*23.)-.014*smoothstep(.05,.0,vo(q*.8+w+s).y);", c: WARP + "float w2=.35*fb(q*2.4),g=fb(w*.8+vP),f=fb(q*13.),t=vn(q*60.),k=smoothstep(.05,.0,vo(q*.8+w2+vP).y),str=fb(vec2(q.x*.25,q.y*2.6)+w*.4);col*=.50+.42*g+.30*f+.10*t;col*=.82+.34*str;{float B=fb(vW.xz*.035+vW.y*.05),S_=fb(vec2(vW.y*.22+2.*fb(vW.xz*.04),dot(vW.xz,vec2(.02))));float big=smoothstep(4.,14.,vW.y);col*=mix(1.,(.62+.42*B+.46*S_),big);col=mix(col,vec3(.10,.125,.055),big*.75*smoothstep(.40,.58,fb(vW.xz*.11+vW.y*.06))*smoothstep(.30,.72,Nw.y));}col*=1.-.45*k;col=mix(col,vec3(.085,.105,.040),.62*smoothstep(.50,.70,fb(w*.9+21.))*smoothstep(.05,.8,Nw.y));col=mix(col,vec3(.50,.49,.44),.30*smoothstep(.64,.74,fb(q*3.3+40.)));ro*=.9+.2*f;" },
  grass  : { h: "return .018*vn(q*vec2(64.,38.))+.026*fb(q*vec2(17.,23.))+.03*fb(q*2.);", c: WARP + "float g=fb(w*.35),f=fb(q*vec2(17.,23.)),b=vn(q*vec2(64.,38.)),y=fb(w*.12+3.),e=fb(w*1.3+17.);col*=.42+.46*g+.42*f;col*=.80+.36*b;col=mix(col,col*vec3(1.45,1.10,.72),.60*smoothstep(.42,.72,y));col=mix(col,vec3(.20,.135,.075)*(.7+.6*f),.55*smoothstep(.60,.74,e));" },
  hill:    { h: "return 0.;", c: "vec2 w=q+1.6*vec2(fb(q*.31),fb(q*.31+9.));vec3 v=vo(w*.27),v2=vo(w*.9+4.);float g=fb(q*.035),f=fb(q*1.7);col*=(.34+.50*smoothstep(.75,.05,v.x)+.34*smoothstep(.6,.05,v2.x))*(.70+.34*v.z+.30*f);col=mix(col,col*vec3(1.42,1.12,.70),.55*smoothstep(.40,.66,g)+.25*step(.8,v.z));" },
  asphalt: { h: "return .0042*vn(q*85.)+.0026*vo(q*46.).x-.004*smoothstep(.009,.0,vo(q*.32+.25*fb(q*1.9)).y)*step(.5,fb(q*.3+2.));", c: WARP + "float g=fb(w*.35),f=vn(q*85.),p=vo(q*46.).z,k=smoothstep(.009,.0,vo(q*.32+.25*fb(q*1.9)).y)*step(.5,fb(q*.3+2.));col*=.66+.36*g+.20*f+.16*p;col=mix(col,vec3(.30,.26,.21),.28*smoothstep(.5,.78,fb(w*.8+6.)));col*=1.-.55*k;ro*=.80+.34*f;" },
  tile   : { h: "return .0016*fb(q*3.2)+.0006*vn(q*52.)-.0016*smoothstep(.66,.72,fb(q*4.4+8.));", c: WARP + "float g=fb(w*1.3+vP*3.),f=vn(q*52.),d=fb(w*.5+4.);col*=.72+.30*g+.08*f;col=mix(col,col*vec3(.62,.56,.48),.55*smoothstep(.45,.75,d));ro*=.55+.75*g+.1*f;" },
  roof   : { h: "return .0062*fb(q*14.)+.0022*vn(q*60.);", c: WARP + "float g=fb(w*1.8),f=vn(q*24.),m=fb(w*.9+31.);col*=.60+.50*g+.14*f;col=mix(col,vec3(.085,.085,.06),.42*smoothstep(.50,.76,m));col*=1.-.28*smoothstep(.50,.80,fb(vec2(w.x*2.6,w.y*.4)+7.));ro*=.80+.34*g;" },
  leaf   : { h: "return .0060*fb(q*12.)+.0040*rid(q*vec2(9.,26.)+s);", c: "float g=fb(q*2.6+vP),f=vn(q*19.),v=rid(q*vec2(9.,26.)+vP);col*=.48+.56*g+.24*f;col=mix(col,col*vec3(1.35,1.05,.60),.40*smoothstep(.5,.85,h1(vP*7.)*.5+g*.6));col*=.88+.18*v;ro*=.75+.35*f;" },
  cloth:   { h: "return .0085*fb(q*2.2+s*3.)+.0007*sin(q.x*210.)*sin(q.y*210.);", c: "float g=fb(q*2.2+vP*3.),f=sin(q.x*210.)*sin(q.y*210.);col*=.87+.22*g+.04*f*smoothstep(.02,.0,fwidth(q.x));" },
  petal:   { h: "return .0022*rid(q*vec2(24.,60.)+s);", c: "float g=fb(q*9.+vP*3.),v=rid(q*vec2(24.,60.)+vP);col*=.90+.16*g;col*=.96+.07*v;ro*=.75;" },
  metal  : { h: "return .0006*vn(q*40.)+.00022*vn(q*vec2(9.,230.));", c: WARP + "float g=fb(q*vec2(1.,7.)*2.),f=vn(q*40.),r=smoothstep(.62,.74,fb(w*2.3+vP*2.));col*=.80+.28*g;col=mix(col,vec3(.17,.085,.045),.35*r);ro*=.6+.7*g+.15*f+.5*r;" },
  coat:    { h: "return .00035*fb(q*5.);", c: "float g=fb(q*2.+vP),f=vn(q*260.);col*=.96+.07*g;col+=.05*step(.93,f)*smoothstep(.01,.0,fwidth(q.x));ro*=.85+.35*g;" },
  gold:    { h: "return .0020*fb(q*15.)+.0007*vn(q*62.);", c: "float g=fb(q*6.),f=vn(q*33.);col*=.80+.34*g;col=mix(col,col*vec3(1.08,.86,.62),.5*smoothstep(.5,.75,fb(q*3.+4.)));ro*=.62+.62*g+.1*f;" },
  fur:     { h: "return .0016*vn(vec2(q.x*70.,q.y*210.)+s)+.0030*fb(q*13.);", c: "FUR" },
  furp:    { h: "return .0016*vn(vec2(q.x*70.,q.y*210.)+s)+.0030*fb(q*13.);", c: "float k=smoothstep(.50,.53,fb(vL.zy*1.5+vec2(vL.x*.9,0.)+3.7));col=mix(col,vec3(.93,.86,.76),k);FUR" },
  furt:    { h: "return .0014*vn(vec2(q.x*90.,q.y*260.)+s)+.0020*fb(q*18.);", c: "float k=smoothstep(.10,.55,sin(vL.z*62.+4.*fb(vL.xy*9.)+vL.y*9.));col*=1.-.36*k*smoothstep(-.1,.5,Nl.y+.45);FUR" },
  hide:    { h: "vec2 w=q+.05*vec2(vn(q*7.),vn(q*7.+4.));return -.0045*smoothstep(.16,.0,vo(w*vec2(11.,17.)).y)+.0040*fb(q*8.);", c: "float g=fb(q*3.),k=smoothstep(.14,.0,vo(q*vec2(11.,17.)).y);col*=.84+.28*g;col*=1.-.14*k;col=mix(col,col*vec3(1.16,.98,.84),.4*smoothstep(.5,.75,fb(q*1.7+8.)));" },
  feather: { h: "return .0040*scl(q*vec2(26.,30.));", c: "float k=scl(q*vec2(26.,30.)),g=fb(q*5.);col*=.80+.20*g+.22*k;" },
  plain  : { h: "return .0008*fb(q*22.);", c: WARP + "float g=fb(q*3.+vP),f=vn(q*34.),d=fb(w*1.1+vP*4.);col*=.80+.24*g+.06*f;col*=mix(vec3(1.),vec3(.74,.70,.63),.45*smoothstep(.5,.8,d));ro*=.85+.35*g;" },
  clean  : { h: "return .0002*fb(q*22.);", c: "float g=fb(q*3.+vP);col*=.95+.07*g;" },      // new and clean: sports floors, glass, metal plates
};
for (const k of Object.values(KIND)) k.c = k.c.replace("FUR", "float g=fb(q*4.+vP),f=vn(vec2(q.x*70.,q.y*210.));col*=.82+.24*g+.12*f;col=mix(col,col*1.25+.05,.45*smoothstep(-.25,-.9,Nl.y));");
const RO = { bark: .9, stone: .9, petal: .62, coat: .26, gold: .32, fur: .88, furp: .88, furt: .88, hide: .78, feather: .8, wood: .68, plaster: .88, ground: .95, grass: .95, hill: .97, asphalt: .86, tile: .42, roof: .62, leaf: .70, cloth: .92, metal: .34, plain: .6 };
export const SURFACE = {          // Blender material name -> how it behaves
  hill: /^hill/,  furp: /^furp_/, furt: /^furt_/, fur: /^fur_/, hide: /^(hide.*|buffalo|beast_hoof)$/, feather: /^feather_/, bark: /^(trunk.*|log.*)$/, stone: /^(stone|rock.*|concrete|bank)$/, gold: /^(gold|temple_gold|naga_gold|naga_deep)$/, petal: /^(petal_.*|tint_pink|pink|lotus)$/,
  wood: /^(bamboo|log.*|wood.*|trunk.*|wall_wood|floor_wood|board)$/, tile: /^(tile_.*|floor_tile|sheet)$/, asphalt: /^(asphalt|paint_white|kerb|pave)$/, grass: /^(grass.*|terrace_.*|lawn|hill.*)$/,
  ground: /^(dirt|yard|bank|clay|stone|concrete|soil|rock.*|pot_.*)$/, roof: /^(roof_.*|thatch|tin_.*|straw|brick)$/, leaf: /^(stem|leaf.*|palm.*|rice.*|skin_banana)$/, cloth: /^(petal_.*|cloth.*|gold_cloth|pink_cloth)$/, metal: /^(metal|gold|glass|rubber|dark2?|coat_.*|chrome|spoke|tyre|engine|glass_dark)$/, plaster: /^(wall_.*|shop_.*|yellow_wall|cream|tower_.*|white)$/,
};
export const kindOf = n => Object.keys(SURFACE).find(k => SURFACE[k].test(n)) || "plain";

// One material with all the surface effects. sss = how much light shines through (leaves, cloth, skin).
export function surface(kind, { color = "#fff", map = null, two = false, sss = { leaf: 1.05, petal: 1.15, cloth: .55, skin: .6, fur: .28, furp: .28, furt: .28, feather: .5, hide: .2 }[kind] || 0, rim = .30, emissive, glow = 0, metal = kind === "metal" || kind === "gold" ? .55 : 0, coat = 0, rough = RO[kind] ?? .8, sway = false, flat = false, clear = false, vertexColors = false } = {}) {
  const o_ = { color, map, roughness: rough, metalness: metal, side: two ? 2 : 0, transparent: clear, vertexColors }, m = coat ? new THREE.MeshPhysicalMaterial({ ...o_, clearcoat: coat, clearcoatRoughness: .07 }) : new THREE.MeshStandardMaterial(o_);
  if (emissive) { m.emissive.set(emissive); m.emissiveIntensity = glow; }
  const floor = /ground|asphalt|tile|plaster|wood|grass|stone/.test(kind), shiny = /asphalt|tile|wood|plaster|stone/.test(kind);
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { fD: { value: 46 } });
    s.vertexShader = s.vertexShader
      .replace("#include <common>", `#include <common>\nattribute float pid;attribute vec2 sway;uniform float T;uniform float hid[32];varying vec3 vW,vNw,vL,vNl;varying float vP;`).replace("#include <project_vertex>", `#include <project_vertex>\nfor(int i=0;i<32;i++)if(abs(floor(pid+.05)-hid[i])<.5)gl_Position=vec4(2.,2.,2.,1.);`)
      .replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\nvNl=objectNormal;vL=position;vNw=normalize(mat3(modelMatrix)*objectNormal);")
      .replace("#include <begin_vertex>", `#include <begin_vertex>\nvP=pid;${sway ? "transformed.xz+=sway.x*vec2(sin(T*1.25+sway.y),sin(T*1.05+sway.y*1.7));transformed.y+=sway.x*.25*sin(T*2.1+sway.y+position.x);" : ""}vW=(modelMatrix*vec4(transformed,1.)).xyz;`);
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", `#include <common>\nvarying vec3 vW,vNw,vL,vNl;varying float vP;uniform mat3 normalMatrix;uniform float T,wet,mOn,mY,day;uniform vec3 sunV,sunC,rimC;uniform sampler2D mMap;uniform mat4 mMat;float gH,gR,gWet;${NOISE}${NOISE2}
float hh(vec2 q,vec3 N,float s){ ${(KIND[kind] ?? KIND.plain).h} }
vec2 flatq(vec3 N,out vec3 A,out vec3 B){vec3 n=abs(N);if(n.y>.6){A=vec3(1.,0.,0.);B=vec3(0.,0.,1.);return vL.xz;}if(n.x>n.z){A=vec3(0.,0.,1.);B=vec3(0.,1.,0.);return vL.zy;}A=vec3(1.,0.,0.);B=vec3(0.,1.,0.);return vL.xy;}
vec3 bump(vec3 p,vec3 n,float h){vec3 a=dFdx(p),b=dFdy(p),r1=cross(b,n),r2=cross(n,a);float d=dot(a,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-g);}`)
      .replace("#include <map_fragment>", `#include <map_fragment>
${map ? "{vec3 m_=diffuseColor.rgb;float l_=dot(m_,vec3(.3,.6,.1));diffuseColor.rgb=mix(vec3(l_),m_,.74)*.80;}" : ""}
{ vec3 Nw=normalize(vNw),Nl=normalize(vNl),col=diffuseColor.rgb,A_,B_;vec2 q=flatq(Nl,A_,B_);float ro=1.,dist=length(cameraPosition-vW);
 ${(KIND[kind] ?? KIND.plain).c}
 float near=${kind === "hill" ? "1." : kind === "stone" ? "smoothstep(500.,40.,dist)" : "smoothstep(90.,20.,dist)"};col=mix(diffuseColor.rgb*.96,col,mix(.55,1.,near));
 ${/leaf|grass|hill/.test(kind) ? "" : "col*=mix(.74,1.,smoothstep(-.05,.5,vW.y-floor(mY*0.)));"}
 gWet=wet*(Nw.y>.5?1.:.35);col*=1.-.34*gWet;gH=near*(1.-.8*gWet);gR=mix(ro,.28,gWet*.8);
 float up=smoothstep(1.6,-.5,vW.y)*smoothstep(13.,8.,abs(vW.x-58.-5.*sin(-vW.z/26.)));
 ${kind === "grass" || kind === "leaf" ? "" : "if(up>.01&&vW.y<1.6)col+=col*caustic(q*1.1,T*.5+23.)*up*(.3+.9*day);"}
 diffuseColor.rgb=col; }`)
      .replace("#include <lights_physical_fragment>", `#include <lights_physical_fragment>${/ground|grass|asphalt|hill/.test(kind) ? "\nmaterial.specularColor*=.35;material.specularF90=.18;" : ""}`)      // earth and road do not turn white when we look at the sun
      .replace("#include <fog_fragment>", "#ifdef USE_FOG\n{float ff=1.-exp(-fogDensity*fogDensity*vFogDepth*vFogDepth),fk=smoothstep(170.,420.,vFogDepth);float fl=dot(fogColor,vec3(.3,.6,.1));gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(fogColor,fl*vec3(.80,.98,1.22),.62*fk),ff*(1.-.20*fk));}\n#endif")      // far hills and mountains get blue air in front of them, like real ones, not one flat yellow shape
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor*gR,.05,1.);")
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\n${map ? "{float lm=dot(texture2D(map,vMapUv).rgb,vec3(.33));normal=bump(-vViewPosition,normal,sqrt(lm)*.016*gH);}" : ""}{vec3 Nl=normalize(vNl),A,B;vec2 q=flatq(Nl,A,B);float fw=max(length(dFdx(q)),length(dFdy(q))),e=.0016+.75*fw,k=gH*smoothstep(.060,.012,fw);if(k>.01){float h0=hh(q,Nl,vP);vec3 g=(A*(hh(q+vec2(e,0.),Nl,vP)-h0)+B*(hh(q+vec2(0.,e),Nl,vP)-h0))/e*k;g-=Nl*dot(g,Nl);normal=normalize(normal-clamp(normalMatrix*g,-.9,.9));}}`)
      .replace("#include <opaque_fragment>", `{ vec3 E=normalize(vViewPosition);float fr=pow(1.-clamp(dot(E,normal),0.,1.),3.2);
 ${sss ? `float back=pow(clamp(dot(E,-normalize(sunV+normal*.35)),0.,1.),2.5)+.32*pow(clamp(.5+.5*dot(normal,-sunV),0.,1.),2.);outgoingLight+=diffuseColor.rgb*sunC*back*${sss.toFixed(2)}*${/skin|hide/.test(kind) ? "vec3(1.,.52,.40)" : kind === "leaf" ? "vec3(1.,1.12,.45)" : /fur|feather/.test(kind) ? "vec3(1.,.80,.62)" : "vec3(1.)"}*.30;float wr=dot(normal,sunV);outgoingLight+=diffuseColor.rgb*mix(diffuseColor.rgb,vec3(1.,.62,.48),${/skin|hide|petal/.test(kind) ? ".35" : ".12"})*sunC*smoothstep(-.55,.05,wr)*smoothstep(.45,.0,wr)*${(sss * .16).toFixed(3)};` : ""}
 ${rim ? `outgoingLight+=rimC*fr*${rim.toFixed(2)}*(.35+.65*clamp(normalize(vNw).y+.5,0.,1.))*(1.-.75*step(.9,normalize(vNw).y))*mix(vec3(1.),diffuseColor.rgb*2.,.6);` : ""}
 ${floor ? `if(mOn>0.&&normalize(vNw).y>.85&&abs(vW.y-mY)<.24){ float pud=${kind === "tile" || kind === "wood" ? "1." : "smoothstep(.40,.62,fb(vW.xz*.42+13.))"};vec2 rip=(vec2(vn(vW.xz*7.+T*.4),vn(vW.zx*7.+4.-T*.3))-.5)*.010*(1.+wet);vec4 uv=mMat*vec4(vW,1.);vec2 u=uv.xy/uv.w+rip;vec3 r=vec3(0.);float sf=mix(mix(3.,.8,pud),2.6+.5*gR,(1.-wet)*day);for(int i=0;i<9;i++){float a=float(i)*2.4,k=sqrt((float(i)+.5)/9.);r+=textureLod(mMap,u+vec2(cos(a)*.5,sin(a))*k*.0032*sf,sf).rgb;}r/=9.;float Ey=normalize(cameraPosition-vW).y;float dry=(1.-wet)*smoothstep(.3,.9,day);outgoingLight=mix(outgoingLight,min(r,vec3(2.2)),clamp((.07+.75*pow(1.-max(0.,Ey),2.8))*mix(.25,1.,mix(pud,.45,dry))*mOn*mix(${shiny ? ".70" : ".22"},${shiny ? ".62" : "0."},dry)*mix(1.,1.3,wet)${kind === "asphalt" ? "*mix(1.,.10,dry)" : /tile|wood/.test(kind) ? "*mix(1.,.55,dry)" : /ground|grass/.test(kind) ? "*wet" : ""},0.,.9)); }` : ""}
 }\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => ["kit3", kind, sss, rim, sway, floor, coat, !!map].join();
  return m;
}

// River and pond: mirror, fresnel, moving ripples and caustics on the river bed
export function waterSurface(color = "#1f7c96", pond = false) {
  const m = new THREE.MeshStandardMaterial({ color, roughness: .12, metalness: 0 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vW;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vW;uniform float T,mOn,mY,day;uniform vec3 sunC,rimC;uniform sampler2D mMap;uniform mat4 mMat;${NOISE}`)
      .replace("#include <opaque_fragment>", `{ vec2 q=vW.xz;float ds=length(cameraPosition-vW);vec2 w=vec2(vn(q*vec2(1.1,2.6)+vec2(T*.30,T*.44))-.5,vn(q*vec2(1.3,2.4)-vec2(T*.34,-T*.28)+9.)-.5)+.45*vec2(vn(q*4.8+T*.82)-.5,vn(q*5.2-T*.72+4.)-.5);
 vec3 E=normalize(cameraPosition-vW);float f=.05+.95*pow(1.-clamp(E.y+w.x*.10,0.,1.),3.4);
 float side=abs(q.x-58.-5.*sin(-q.y/26.)),shallow=smoothstep(4.5,9.,side);
 vec3 bed=mix(vec3(.050,.085,.065),vec3(.26,.22,.14)*(.7+.6*fb(q*2.3)),shallow*.8);float ca=caustic(q*.8+w*.5,T*.55+11.)*smoothstep(60.,14.,ds);
 ${pond ? "bed=mix(vec3(.018,.085,.075),vec3(.05,.10,.06),fb(q*.7));ca*=.15;" : "ca*=.30;"}
 vec3 deep=bed*(.25+.9*day)+ca*(.10+.55*day)*mix(.35,1.,shallow)*max(sunC,vec3(.14,.17,.3))*.42;
 vec3 r=deep;if(mOn!=0.&&abs(vW.y-mY)<.3){vec4 uv=mMat*vec4(vW.x+w.x*.16,vW.y,vW.z+w.y*.16,1.);vec2 u=uv.xy/uv.w+w*vec2(.013,.042)*min(1.,10./ds);r=textureLod(mMap,u,.4).rgb*.65+textureLod(mMap,u+vec2(0.,.012),1.8).rgb*.35;}else{r=mix(vec3(.36,.58,.80),vec3(.80,.92,1.),w.x+.5)*(.18+.82*day)*.8;f*=.8;}
 outgoingLight=mix(deep,r,clamp(f,0.,.96))+outgoingLight*.10;outgoingLight+=smoothstep(.80,.95,vn(q*vec2(2.2,6.)+T*.6))*.16*(r+sunC*.1); }\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => "kit-water1" + pond; return m;
}

// Mountain water. "fall" = thrown over the edge, uv.y is the seconds it has fallen, so it speeds up like real water.
// "flow" = a stream, uv.y is metres along the way. "pool" and "lake" = still water; the pool has rings where the fall hits it.
export function runningWater(type) {
  const fall = type === "fall", flow = type === "flow", pool = type === "pool", m = new THREE.MeshStandardMaterial({ color: fall ? "#e8f7fb" : "#1f8fa0", roughness: fall ? .5 : .1, side: 2 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vW,vNw;varying vec2 vF;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;vNw=normalize(mat3(modelMatrix)*normal);vF=vec2(uv.x,1.-uv.y);");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vW,vNw;varying vec2 vF;uniform float T,mOn,mY,day;uniform vec3 sunC,rimC;uniform sampler2D mMap;uniform mat4 mMat;${NOISE}`)
      .replace("#include <opaque_fragment>", (fall ? `{ float u=vF.x,ta=vF.y,k=fract(u),sh=floor(u),b=T-ta;
 float a=vn(vec2(u*34.,b*3.1)),c=vn(vec2(u*78.+7.,b*6.5)),d=vn(vec2(u*9.+3.,b*1.5)),foam=.42*a+.25*c+.33*d; // b stays the same for one drop: every drop keeps falling
 float edge=min(k,1.-k)*2.,hole=smoothstep(.0,.16,edge)*(1.-.35*smoothstep(.5,2.2,ta));if(foam+hole*.9<(sh<.5?.52:.98+.10*sh))discard;
 vec3 deep=vec3(.42,.56,.60),hi=vec3(.97,1.,1.);float w=smoothstep(.34,.66,foam)*.75+.25*smoothstep(.8,2.1,ta);
 outgoingLight=mix(deep,hi,clamp(w,0.,1.))*(.20+.80*day)*(.80+.28*max(sunC.r,.35)*.5)*(.88+.16*a); }` : `{ vec2 q=vW.xz;float ds=length(cameraPosition-vW);vec3 E=normalize(cameraPosition-vW);vec2 w;float foam=0.,shallow,ring=0.;
 ${flow ? `float u=vF.x,v=vF.y,mid=1.-pow(abs(u*2.-1.),2.),steep=1.-smoothstep(.80,.985,abs(vNw.y)),sp=.9+2.6*steep;vec2 f2=vec2(u*6.,v*.85-T*sp);w=vec2(vn(f2*vec2(1.3,1.))-.5,vn(f2*vec2(1.7,1.6)+5.)-.5);shallow=1.-.75*mid;
 float st=vn(vec2(u*15.,v*1.05-T*sp*1.1)),s2=vn(vec2(u*30.+4.,v*2.3-T*sp*2.2));foam=smoothstep(.72-.42*steep,.90-.36*steep,st*.62+s2*.38)+.55*smoothstep(.62,.95,abs(u*2.-1.))*smoothstep(.45,.7,s2);`
 : `vec2 c=${pool ? "vec2(-55.,-183.2)" : "vec2(-93.,-131.)"};float d=length((q-c)*vec2(${pool ? ".62" : "1."},1.)),dc=length(q-${pool ? "vec2(-55.,-173.)" : "vec2(-106.,-126.)"});w=vec2(vn(q*vec2(1.3,2.1)+T*.35)-.5,vn(q*vec2(1.5,1.9)-T*.31+9.)-.5)*${pool ? "1." : ".6"}+.4*vec2(vn(q*4.6+T*.8)-.5,vn(q*5.-T*.7+4.)-.5);
 ring=sin(d*3.6-T*5.2)*exp(-d*${pool ? ".20" : ".5"});w+=normalize(q-c+.001)*ring*.55;shallow=smoothstep(${pool ? "7.,12.4" : "8.5,15.3"},dc);
 float n=vn(q*3.1-normalize(q-c+.001)*T*.9),n2=vn(q*7.3+T*.5);foam=smoothstep(${pool ? "5.2,1.2" : "2.2,.3"},d+2.4*(n-.5))*(.55+.6*n2)+.5*smoothstep(.12,.0,abs(shallow-.93+.05*n))*step(.4,n2);`}
 float f=.04+.96*pow(1.-clamp(E.y+w.x*.12,0.,1.),3.2);vec3 stones=mix(vec3(.42,.40,.30),vec3(.62,.58,.47),fb(q*2.6))*(.7+.5*vn(q*6.));
 float ca=caustic(q*.9+w*.5,T*.6+11.)*smoothstep(50.,12.,ds);vec3 body=mix(vec3(.040,.150,.125),stones*vec3(.70,.84,.72),shallow*.85)*(.18+.92*day)+ca*mix(.25,.9,shallow)*max(sunC,vec3(.14,.17,.3))*.30*(.15+.55*day);
 vec3 r=mix(vec3(.34,.57,.80),vec3(.84,.94,1.),clamp(.5+w.y+w.x,0.,1.))*(.15+.85*day)*.85;if(mOn!=0.&&abs(vW.y-mY)<.25){vec4 uv=mMat*vec4(vW.x+w.x*.2,vW.y,vW.z+w.y*.2,1.);vec2 p=uv.xy/uv.w+w*vec2(.014,.045)*min(1.,10./ds);r=textureLod(mMap,p,.4).rgb*.7+textureLod(mMap,p+vec2(0.,.012),1.8).rgb*.3;}
 float spark=smoothstep(.80,.96,vn(q*vec2(3.2,5.)+w*2.+T*.7))*.35*day;outgoingLight=mix(body,r,clamp(f,0.,.92))+outgoingLight*.06+spark*sunC*.25;outgoingLight=mix(outgoingLight,vec3(.95,1.,1.)*(.2+.8*day),clamp(foam,0.,1.)*.88); }`) + "\n#include <opaque_fragment>");
  };
  m.customProgramCacheKey = () => "kit-run1" + type; return m;
}

// ---------- mirror ----------
class Mirror {
  constructor(w, h) { this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cam = new THREE.PerspectiveCamera(); this.cam.layers.enable(1); this.plane = new THREE.Plane(V(0, 1, 0), 0); }
  draw(renderer, scene, camera, y, on) {
    const c = this.cam, up = V(0, 1, 0).applyQuaternion(camera.quaternion), p = camera.position, at = camera.getWorldDirection(V()).add(p);
    c.position.set(p.x, 2 * y - p.y, p.z); c.up.set(up.x, -up.y, up.z).negate(); c.lookAt(at.x, 2 * y - at.y, at.z);
    c.projectionMatrix.copy(camera.projectionMatrix); c.projectionMatrixInverse.copy(camera.projectionMatrixInverse); c.updateMatrixWorld();
    U.mOn.value = 0; U.mMap.value = black; this.plane.constant = -y + .03;
    renderer.clippingPlanes = [this.plane]; renderer.setRenderTarget(this.rt); renderer.clear(); renderer.render(scene, c); renderer.clippingPlanes = []; renderer.setRenderTarget(null);
    U.mMat.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    U.mMap.value = this.rt.texture; U.mOn.value = on; U.mY.value = y;
  }
}

// ---------- ink lines, ambient occlusion, volumetric fog, lens blur ----------
const VS = "varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}";
class InkPass extends Pass {
  constructor(scene, camera, w, h, sun) {
    super(); Object.assign(this, { scene, camera, sun }); const hf = THREE.HalfFloatType;
    this.main = new THREE.WebGLRenderTarget(w, h, { type: hf, samples: 4 }); this.main.depthTexture = new THREE.DepthTexture(w, h, THREE.FloatType);
    this.geo = new THREE.WebGLRenderTarget(w * 2, h * 2, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.geo.depthTexture = new THREE.DepthTexture(w * 2, h * 2, THREE.FloatType);
    this.ao = new THREE.WebGLRenderTarget(w >> 1, h >> 1, { type: hf }); this.eye = camera.clone(); this.eye.layers.set(0);
    this.over = new THREE.ShaderMaterial({ side: 2, uniforms: { T: U.T, hid: U.hid }, blending: THREE.NoBlending,
      vertexShader: "attribute float pid;attribute vec2 sway;uniform float T;uniform float hid[32];varying vec3 n;varying float p;void main(){p=pid;\n#ifdef USE_INSTANCING\np=float(gl_InstanceID);\n#endif\n#include <beginnormal_vertex>\n#include <defaultnormal_vertex>\nn=transformedNormal;\n#include <begin_vertex>\ntransformed.xz+=sway.x*vec2(sin(T*1.25+sway.y),sin(T*1.05+sway.y*1.7));transformed.y+=sway.x*.25*sin(T*2.1+sway.y+position.x);\n#include <project_vertex>\nfor(int i=0;i<32;i++)if(abs(floor(pid+.05)-hid[i])<.5)gl_Position=vec4(2.,2.,2.,1.);}",
      fragmentShader: "varying vec3 n;varying float p;void main(){vec3 q=normalize(n);if(!gl_FrontFacing)q=-q;gl_FragColor=vec4(q*.5+.5,fract(p*.6180339));}" });
    const PI = { value: camera.projectionMatrixInverse }, D = { value: this.main.depthTexture };
    const com = "varying vec2 vUv;uniform sampler2D D;uniform mat4 PI;float lz(sampler2D d,vec2 u){float z=textureLod(d,u,0.).r*2.-1.;vec4 p=PI*vec4(0.,0.,z,1.);return -p.z/p.w;}vec3 pos(vec2 u){vec4 p=PI*vec4(u*2.-1.,textureLod(D,u,0.).r*2.-1.,1.);return p.xyz/p.w;}";
    this.fog = { S: { value: null }, SM: { value: new THREE.Matrix4() }, CW: { value: camera.matrixWorld }, T: U.T, sunD: { value: V(0, 1, 0) }, base: { value: 0 }, mist: { value: 0 } };
    this.aoQ = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { D, PI, px: { value: new THREE.Vector2(1 / w, 1 / h) }, P: { value: camera.projectionMatrix }, ...this.fog }, vertexShader: VS,
      fragmentShader: com + NOISE + `uniform vec2 px;uniform mat4 P,SM,CW;uniform highp sampler2DShadow S;uniform vec3 sunD;uniform float T,base,mist;
vec3 at(vec2 u){return pos((floor(u/px)+.5)*px);}      /* the middle of a dot: between two dots the depth is wrong and the road gets stripes */
void main(){vec2 U=(floor(vUv/px-.25)+.5)*px;vec3 p=pos(U);float a0=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));
 float ao=1.;if(-p.z<90.){vec3 l=pos(U-vec2(px.x,0.)),r=pos(U+vec2(px.x,0.)),b=pos(U-vec2(0.,px.y)),t=pos(U+vec2(0.,px.y));vec3 dx=abs(l.z-p.z)<abs(r.z-p.z)?p-l:r-p,dy=abs(b.z-p.z)<abs(t.z-p.z)?p-b:t-p;vec3 n=normalize(cross(dx,dy));float o=0.;for(int i=0;i<16;i++){float k=(float(i)+.5)/16.,a=a0*6.2832+float(i)*2.39996;vec2 u=vUv+vec2(cos(a),sin(a))*.55*k*vec2(P[0][0],P[1][1])*.5/-p.z;vec3 v=at(u)-p;float d=length(v)+1e-4;o+=max(0.,dot(v/d,n)-.12)*smoothstep(1.,.15,d);}ao=clamp(1.-o/16.*2.1,0.,1.);}
 // walk along the eye ray: how much mist, and how much of it is lit by the sun
 vec3 c=CW[3].xyz,w=(CW*vec4(p,1.)).xyz-c;float L=min(length(w),52.);w=normalize(w);float F=0.,G=0.;
 for(int i=0;i<18;i++){float d=L*(float(i)+a0)/18.;vec3 q=c+w*d;float den=exp(-max(0.,q.y-base)*.34)*(.55+.9*vn(q.xz*.22+vec2(T*.16,T*.05)+q.y*.3));F+=den;vec4 s=SM*vec4(q,1.);s.xyz/=s.w;float lit=(any(lessThan(s.xyz,vec3(0.)))||any(greaterThan(s.xyz,vec3(1.))))?1.:texture(S,vec3(s.xy,s.z-.0015));G+=lit*(.35+.65*den);}
 F*=L/18./26.;G*=L/18./26.;float ph=pow(max(0.,dot(w,sunD)),3.)*1.6+.35;gl_FragColor=vec4(ao,1.-exp(-F*mist*3.),G*ph,1.);}` }));
    this.u = { line: { value: 1 }, blur: { value: 0 }, focus: { value: 8 }, haze: { value: new THREE.Color() }, shaft: { value: V() }, sunS: { value: V(0, 0, 0) }, aoC: { value: V(.10, .09, .09) } };
    this.mix = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { C: { value: this.main.texture }, A: { value: this.ao.texture }, G: { value: this.geo.texture }, GD: { value: this.geo.depthTexture }, D, PI, ...this.u, px: { value: new THREE.Vector2(1 / w, 1 / h) } }, vertexShader: VS,
      fragmentShader: com + `uniform sampler2D C,A,G,GD;uniform vec2 px;uniform float line,blur,focus;uniform vec3 haze,shaft,aoC,sunS;
vec3 soft(vec2 u){vec3 s=vec3(0.);vec2 e=px*2.;for(int x=-2;x<2;x++)for(int y=-2;y<2;y++)s+=texture2D(A,u+(vec2(x,y)+.5)*e).rgb;return s/16.;}
float edge(vec2 u,float r){float z=min(90.,lz(GD,u));vec4 g=textureLod(G,u,0.);float o=0.;vec2 d[4];d[0]=vec2(r,0.);d[1]=vec2(0.,r);d[2]=vec2(r,r)*.7;d[3]=vec2(-r,r)*.7;
 for(int i=0;i<4;i++){vec2 q=d[i]*px;float a=min(90.,lz(GD,u+q)),b=min(90.,lz(GD,u-q));vec4 ga=textureLod(G,u+q,0.),gb=textureLod(G,u-q,0.);o=max(o,smoothstep(.012,.04,abs(a+b-2.*z)/z));float nn=max(distance(ga.xyz,g.xyz),distance(gb.xyz,g.xyz));o=max(o,.78*smoothstep(.26,.58,nn));o=max(o,.55*step(.003,abs(ga.w-gb.w)));}return o*smoothstep(62.,10.,z);}
void main(){float zm=lz(D,vUv),zg=lz(GD,vUv);vec3 c=textureLod(C,vUv,0.).rgb;
 if(blur>0.){float coc=clamp((zm-focus)/max(3.5,focus*.85)-.18,0.,1.4)*blur*.0075;if(coc>.0004){vec3 s=c;float w=1.;for(int i=0;i<24;i++){float k=sqrt((float(i)+.5)/24.),a=float(i)*2.39996;vec2 u=vUv+vec2(cos(a),sin(a)*px.y/px.x)*k*coc;if(lz(D,u)>focus*.92){vec3 t=min(textureLod(C,u,0.).rgb,vec3(4.8));float l=max(t.r,max(t.g,t.b)),b=1.+smoothstep(1.,2.5,l)*2.4;s+=t*b;w+=b;}}c=s/w;}}
 vec3 A3=soft(vUv);c*=mix(aoC,vec3(1.),A3.r);
 if(line>0.&&zm>zg-.06-zg*.01){float r=mix(1.30,.62,smoothstep(5.,30.,zg));float e=.25*(edge(vUv+px*vec2(.25,.12),r)+edge(vUv+px*vec2(-.25,-.12),r)+edge(vUv+px*vec2(.12,-.25),r)+edge(vUv+px*vec2(-.12,.25),r));c=mix(c,c*vec3(.13,.08,.12)+vec3(.006,.003,.010),e*line*mix(1.,.30,clamp((zm-focus)/14.*blur,0.,1.)));}
 c=mix(c,haze,clamp(A3.g,0.,.75));c+=shaft*A3.b;
 // low sun: light comes between the trees in long rays
 if(sunS.z>0.){vec2 q=(vUv-sunS.xy)*vec2(px.y/px.x,1.);float r=length(q),j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),g=0.;for(int i=0;i<28;i++){vec2 u=mix(vUv,sunS.xy,(float(i)+j)/28.);u=clamp(u,.002,.998);g+=step(140.,lz(D,u));}g/=28.;c+=vec3(1.,.64,.28)*sunS.z*g*(.36*exp(-r*1.6)+.75*exp(-r*5.));c=mix(c,haze*1.1,.20*sunS.z*exp(-r*1.4)*smoothstep(8.,90.,zm));}
 if(!(c.r+c.g+c.b<1e4))c=haze;gl_FragColor=vec4(max(c,0.),1.);}      /* isnan: one broken point must not fill the picture */` }));
  }
  render(r, write) {
    r.setRenderTarget(this.main); r.clear(); r.render(this.scene, this.camera); const e = this.eye, c = this.camera;
    e.position.copy(c.position); e.quaternion.copy(c.quaternion); e.projectionMatrix.copy(c.projectionMatrix); e.projectionMatrixInverse.copy(c.projectionMatrixInverse); e.updateMatrixWorld();
    if (this.u.line.value > 0) { this.scene.overrideMaterial = this.over; r.setRenderTarget(this.geo); r.setClearColor("#808080", 0); r.clear(); r.render(this.scene, e); this.scene.overrideMaterial = null; r.setClearColor("#000", 1); }
    this.fog.S.value = this.sun.shadow.map.depthTexture; this.fog.SM.value.copy(this.sun.shadow.matrix);
    r.setRenderTarget(this.ao); this.aoQ.render(r); r.setRenderTarget(this.renderToScreen ? null : write); this.mix.render(r);
  }
}

// ---------- rain ----------
function makeRain(scene) {
  const R = rng(9), v3 = () => [R(), R(), R()], mk = (n, geo, uniforms, vs, fs) => {
    const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; g.setAttribute("position", geo.attributes.position); g.setAttribute("uv", geo.attributes.uv); g.instanceCount = n; g.setAttribute("s", new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: n }, v3).flat()), 3));
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, blending: 2, uniforms: { T: U.T, amt: U.wet, ...uniforms }, vertexShader: vs, fragmentShader: fs })); m.frustumCulled = false; m.layers.set(1); m.renderOrder = 4; m.visible = false; scene.add(m); return m;
  }, c = { value: V() };
  const drops = mk(5200, new THREE.PlaneGeometry(1, 1), { c }, `attribute vec3 s;uniform float T,amt;uniform vec3 c;varying float a;varying vec2 u;void main(){u=uv;float k=.6+.4*s.y;vec3 B=vec3(22.,11.,22.),p=s*B+vec3(1.5*T*k,-15.*T*k,0.);p=mod(p,B)-.5*B+c+vec3(0.,5.,0.);vec3 d=normalize(vec3(1.5,-15.,0.)),e=normalize(cross(d,normalize(cameraPosition-p)));float z=distance(cameraPosition,p);p+=d*position.y*.62*k+e*position.x*(.006+.0011*z);a=amt*smoothstep(1.2,2.4,z)*k*step(c.y,p.y);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    "varying float a;varying vec2 u;void main(){float f=a*(1.-abs(u.x*2.-1.))*smoothstep(0.,.3,u.y)*smoothstep(1.,.6,u.y);gl_FragColor=vec4(vec3(.72,.80,.95)*f*.40,1.);}");
  const rings = mk(900, new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), { c }, `attribute vec3 s;uniform float T,amt;uniform vec3 c;varying float a;varying vec2 u;void main(){u=uv-.5;float q=T*1.7+s.y*17.,n=floor(q),f=fract(q);vec2 r=fract(s.xz+n*vec2(.618,.377))*17.-8.5;a=(1.-f)*amt;vec3 p=vec3(c.x+r.x,c.y+.03,c.z+r.y)+position*(.05+.24*f);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    "varying float a;varying vec2 u;void main(){float r=length(u)*2.;gl_FragColor=vec4(vec3(.75,.84,1.)*smoothstep(.62,.84,r)*smoothstep(1.,.86,r)*a*.42,1.);}");
  return (on, at) => { drops.visible = rings.visible = on; c.value.copy(at); };
}

// ---------- small living things in the air: fireflies at night, petals and seeds by day, fireworks ----------
function makeAir(scene) {
  const R = rng(23), base = new THREE.PlaneGeometry(1, 1), c = { value: V() }, glow = { value: 1 }, sky = { value: V() };
  const mk = (n, uniforms, vs, fs, blending) => { const g = new THREE.InstancedBufferGeometry(); g.index = base.index; g.setAttribute("position", base.attributes.position); g.setAttribute("uv", base.attributes.uv); g.instanceCount = n; g.setAttribute("s", new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: n * 3 }, () => R())), 3)); g.setAttribute("n", new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: n }, (_, i) => i)), 1)); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, blending, uniforms: { T: U.T, c, ...uniforms }, vertexShader: vs, fragmentShader: fs })); m.frustumCulled = false; m.layers.set(1); m.renderOrder = 3; m.visible = false; scene.add(m); return m; };
  const board = "gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.)+vec4(position.xy*z,0.,0.));";
  const fly = mk(260, {}, `attribute vec3 s;attribute float n;uniform float T;uniform vec3 c;varying float a;varying vec2 u;void main(){u=uv-.5;vec3 p=c+vec3((s.x-.5)*26.,.25+s.y*s.y*4.2,(s.z-.5)*26.)+vec3(sin(T*.5+n),.35*sin(T*.9+n*2.),cos(T*.42+n*1.7))*.8;a=pow(.5+.5*sin(T*(1.1+s.x)+n*3.),3.)*smoothstep(1.6,3.2,distance(p,cameraPosition));float z=.16+.08*s.z;${board}}`,
    "varying float a;varying vec2 u;void main(){float r=length(u)*2.;gl_FragColor=vec4((vec3(1.,.92,.38)*smoothstep(.22,.05,r)*3.2+vec3(.75,1.,.25)*pow(max(0.,1.-r),3.)*.55)*a,1.);}", 2);
  const petal = mk(90, {}, `attribute vec3 s;attribute float n;uniform float T;uniform vec3 c;varying float a;varying vec2 u;varying float k;void main(){u=uv-.5;k=s.x;vec3 B=vec3(18.,6.,18.),p=s*B+vec3(T*.45+.4*sin(T+n),-T*(.22+.2*s.y),.3*sin(T*.7+n*2.));p=mod(p,B)-.5*B+c+vec3(0.,2.8,0.);a=smoothstep(1.8,3.,distance(p,cameraPosition));float q=T*(1.+s.z)+n,z=1.;mat2 m=mat2(cos(q),-sin(q),sin(q),cos(q));vec2 e=m*(position.xy*vec2(.050,.030*(.35+.65*abs(sin(q*1.7)))));gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.)+vec4(e,0.,0.));}`,
    "varying float a,k;varying vec2 u;void main(){float r=length(u*vec2(1.,1.3))*2.;if(r>1.)discard;gl_FragColor=vec4(mix(vec3(1.,.62,.76),vec3(1.,.93,.70),step(.5,k)),a*.92);}", 1);
  const fire = mk(1100, { sky }, `attribute vec3 s;attribute float n;uniform float T;uniform vec3 sky;varying float a;varying vec2 u;varying vec3 col;float h(float x){return fract(sin(x*91.3)*4753.5);}void main(){u=uv-.5;float b=floor(n/110.),q=T*.42+b*.137,w=floor(q),f=fract(q),id=b+w*17.;vec3 o=sky+vec3((h(id)-.5)*46.,15.+h(id+3.)*15.,(h(id+7.)-.5)*10.);float th=s.x*6.2832,y=s.y*2.-1.;vec3 d=vec3(sqrt(1.-y*y)*cos(th),y,sqrt(1.-y*y)*sin(th));float e=1.-pow(1.-min(1.,f*1.5),3.);vec3 p=o+d*(5.5+3.*h(id+5.))*e*(.82+.18*s.z)-vec3(0.,5.*f*f,0.);a=smoothstep(0.,.04,f)*pow(1.-f,1.4)*(.7+.3*sin(T*30.+n));float z=.42*(1.-f*.5);float c=h(id+9.)*6.2832;col=.62+.55*cos(c+vec3(0.,2.1,4.2));${board}}`,
    "varying float a;varying vec2 u;varying vec3 col;void main(){float r=length(u)*2.;gl_FragColor=vec4((col*smoothstep(1.,.1,r)*1.5+smoothstep(.3,0.,r)*1.6)*a,1.);}", 2);
  const board2 = "gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.)+vec4(position.xy*z*vec2(w,1.),0.,0.));";
  // birds far away by day, butterflies near the flowers
  const bird = mk(13, {}, `attribute vec3 s;attribute float n;uniform float T;uniform vec3 c;varying float a;varying vec2 u;varying float k;void main(){u=uv-.5;k=sin(T*(6.+s.x*2.)+n*2.);float g=floor(n/5.),j=n-g*5.,q=T*.035+g*2.1;vec3 p=c+vec3(cos(q)*46.,15.+g*3.5,sin(q)*46.)+vec3(j*1.6,abs(j-2.)*.5+.4*sin(T+n),-abs(j-2.)*1.4);a=1.;float z=1.15,w=1.;${board2}}`,
    "varying float a,k;varying vec2 u;void main(){float x=abs(u.x)*2.,y=(.34*k)*x*(1.5-x)+.05;if(abs(u.y-y*.8)>.075*(1.-x)+.018||x>.98)discard;gl_FragColor=vec4(.16,.13,.24,.9);}", 1);
  const fly2 = mk(16, {}, `attribute vec3 s;attribute float n;uniform float T;uniform vec3 c;varying float a;varying vec2 u;varying vec3 col;void main(){u=uv-.5;vec3 p=c+vec3((s.x-.5)*13.,.35+s.y*1.5,(s.z-.5)*11.)+vec3(sin(T*.6+n*2.)*1.1,.3*sin(T*1.9+n),cos(T*.5+n*3.)*.9);a=smoothstep(1.8,2.8,distance(p,cameraPosition));col=.62+.5*cos(s.x*6.28+vec3(0.,2.1,4.2));float z=.17,w=.25+.75*abs(sin(T*9.+n));${board2}}`,
    "varying float a;varying vec2 u;varying vec3 col;void main(){vec2 q=vec2(abs(u.x),u.y);float d=min(length((q-vec2(.24,.14))*vec2(1.,1.15))-.21,length(q-vec2(.18,-.20))-.15);d=min(d,max(q.x-.03,abs(q.y)-.3));if(d>0.)discard;gl_FragColor=vec4(d>-.035||q.x<.03?vec3(.08,.05,.13):col,a);}", 1);
  // little lotus lights that float down the river at night
  const petals = []; for (let r = 0; r < 2; r++) for (let i = 0; i < 7; i++) { const g = new THREE.SphereGeometry(.1, 7, 5); g.scale(.62, 1.15, .28); g.translate(0, .09, 0); g.rotateX(r ? .95 : .45); g.translate(0, .02, r ? .13 : .07); g.rotateY(i * Math.PI * 2 / 7 + r * .45); petals.push(g); }
  const lotus = new THREE.InstancedMesh(mergeGeometries(petals), new THREE.MeshStandardMaterial({ roughness: .6, emissive: "#ff5f9a", emissiveIntensity: .55 }), 210), flame = new THREE.InstancedMesh(new THREE.SphereGeometry(.05, 8, 6).scale(1, 1.7, 1).translate(0, .19, 0), new THREE.MeshBasicMaterial({ color: new THREE.Color(3.4, 2.1, .8) }), 210), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = V(0, 1, 0), P = V(), K = V(), spots = Array.from({ length: 210 }, () => [R(-1, 1), R(), R(0, 6.3), R(.95, 1.55)]);
  spots.forEach((_, i) => lotus.setColorAt(i, new THREE.Color(["#ff9cc4", "#fff0d8", "#ffc46b", "#ff8aa8", "#c9a6ff"][i % 5]))); for (const m of [lotus, flame]) { m.frustumCulled = false; m.visible = false; scene.add(m); }
  const float = (at, t) => { spots.forEach(([x, z, q, k], i) => { const zz = at.z - 45 + (z * 90 + t * .22) % 90; P.set(58 + 5 * Math.sin(-zz / 26) + x * 6.3, RIVER + .02 + .025 * Math.sin(t * 1.4 + q), zz); M.compose(P, Q.setFromAxisAngle(UP, q + t * .1), K.setScalar(k)); lotus.setMatrixAt(i, M); flame.setMatrixAt(i, M); }); lotus.instanceMatrix.needsUpdate = flame.instanceMatrix.needsUpdate = true; };
  return (what, at, back) => { bird.visible = fly2.visible = what.includes("petals"); lotus.visible = flame.visible = what.includes("lanterns"); if (lotus.visible) float(at, U.T.value); c.value.copy(at); if (back) sky.value.copy(back); fly.visible = what.includes("fireflies"); petal.visible = what.includes("petals"); fire.visible = what.includes("fireworks"); };
}

// The film colours of each time of day. lo = colour added to the shadows, hi = to the lights, gam under 1 = brighter middle, sat = strong colours,
// con = contrast, bloom = [how strong, how wide, how bright a thing must be before it glows]
export const GRADE = {
  day:    { lo: [.002, .005, .012], hi: [.012, .008, -.004], gam: [1, 1, 1], sat: .98, con: .30, bloom: [.10, .55, 1.6] },
  sunset: { lo: [.004, .004, .016], hi: [.018, .010, -.004], gam: [1, 1, .99], sat: .98, con: .32, bloom: [.16, .60, 1.5] },
  golden: { lo: [.002, .005, .014], hi: [.020, .010, -.008], gam: [1, 1, 1], sat: .98, con: .36, bloom: [.15, .65, 1.6] },
  night:  { lo: [.001, .003, .012], hi: [.020, .010, -.006], gam: [1, 1, .99], sat: .98, con: .26, bloom: [.26, .70, 1.2] },
  rain:   { lo: [.002, .006, .010], hi: [.002, .004, .006], gam: [1, 1, 1], sat: .92, con: .24, bloom: [.20, .62, 1.3] },
  inside: { lo: [.004, .003, .006], hi: [.014, .008, -.004], gam: [1, 1, 1], sat: .98, con: .28, bloom: [.12, .55, 1.5] },
  insideNight: { lo: [.003, .002, .010], hi: [.018, .008, -.006], gam: [1, 1, 1], sat: .98, con: .28, bloom: [.20, .60, 1.35] },
  arena: { lo: [.002, .004, .010], hi: [.006, .006, .004], gam: [1, 1, 1], sat: 1.02, con: .30, bloom: [.12, .5, 1.5] },
};

// light = for a normal laptop: a smaller picture (made bigger again on the page) and smaller shadows
// size = [width, height] for another shape of picture, for example the walk page
const skies = await readSkies();
export function makeWorld(canvas, light = false, size = null) {
  const width = size ? size[0] : light ? 720 : 1080, height = size ? size[1] : light ? 1280 : 1920, SH = light ? 2048 : 4096;
  const renderer = new THREE.WebGLRenderer({ canvas, preserveDrawingBuffer: true, powerPreference: "high-performance" }); renderer.setPixelRatio(1); renderer.setSize(width, height, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, width / height, .12, 900); camera.layers.enable(1); scene.fog = new THREE.FogExp2("#fff", .003);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(620, 48, 32), new THREE.MeshBasicMaterial({ side: 1, fog: false, depthWrite: false, toneMapped: false })); dome.renderOrder = -10; dome.frustumCulled = false; dome.layers.set(1); scene.add(dome);
  const hemi = new THREE.HemisphereLight(), sun = new THREE.DirectionalLight(), fill = new THREE.DirectionalLight("#fff", 0); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 34, bottom: -26, near: 1, far: 220 }); sun.shadow.mapSize.set(SH, SH); sun.shadow.bias = -.0004; sun.shadow.normalBias = .03; sun.shadow.radius = 3.2; scene.add(hemi, sun, sun.target, fill, fill.target);
  const pool = Array.from({ length: 10 }, () => { const l = new THREE.PointLight("#ffb765", 0, 15, 1.5); scene.add(l); return l; });
  const pm = new THREE.PMREMGenerator(renderer), cache = new Map(), rain = makeRain(scene), air = makeAir(scene), mirror = new Mirror(width >> 1, height >> 1);
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(width, height, { type: THREE.HalfFloatType })), ink = new InkPass(scene, camera, width, height, sun), bloom = new UnrealBloomPass(new THREE.Vector2(width, height), .24, .50, 1.35);
  // the colour grade, like in a film: shadows get one colour, lights another, then contrast and a soft glow of warm light round bright things
  const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: U.T, dark: { value: 0 }, sad: { value: 0 }, warm: { value: 0 }, lo: { value: V() }, hi: { value: V() }, gam: { value: V(1, 1, 1) }, sat: { value: 1.3 }, con: { value: .34 }, px: { value: new THREE.Vector2(1 / width, 1 / height) } }, vertexShader: VS, fragmentShader: `varying vec2 vUv;uniform sampler2D tDiffuse;uniform float t,dark,sad,warm,sat,con;uniform vec3 lo,hi,gam;uniform vec2 px;
void main(){vec3 c=texture2D(tDiffuse,vUv).rgb;vec3 hal=vec3(0.);for(int i=0;i<10;i++){float a=float(i)*2.4,k=sqrt((float(i)+.5)/10.);vec3 s=texture2D(tDiffuse,vUv+vec2(cos(a),sin(a))*k*13.*px).rgb;hal+=max(vec3(0.),s-.86);}c+=hal/10.*vec3(.14,.07,.04)*(1.-c);
 c=pow(max(c,0.),gam);float l=dot(c,vec3(.25,.62,.13)),mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),v=(mx-mn)/max(mx,.001);c=mix(vec3(l),c,mix(sat+(1.-v)*.16-.14*v,.78,sad));c=mix(c,c*c*(3.-2.*c),con);
 c+=lo*(1.-l)*(1.-l)+hi*smoothstep(.45,1.,l)*(1.-.5*l);if(sad>0.)c=mix(c,c*vec3(.84,.92,1.12)+vec3(-.006,.002,.022)*(1.-l),sad);if(warm>0.)c=mix(c,c*vec3(1.08,1.01,.88)+vec3(.02,.01,-.006),warm);
 vec2 q=vUv-.5;c*=1.-.26*smoothstep(.40,.90,length(q*vec2(.95,.84)));c*=1.-dark;c+=(fract(sin(dot(gl_FragCoord.xy+floor(t*12.),vec2(12.9898,78.233)))*43758.5453)-.5)*.008;gl_FragColor=vec4(c,1.);}` });
  const motion = new MotionPass(scene, camera, ink, width, height), was = new THREE.PerspectiveCamera(); composer.addPass(ink); composer.addPass(motion); composer.addPass(bloom); composer.addPass(new OutputPass()); composer.addPass(grade);
  let L = LIGHT.day, lamps = [], onTime = []; const before = [];
  const look = n => { if (!cache.has(n)) { const map = skies[n] || makeSky(renderer, LIGHT[n], n, light ? 2048 : 4096), es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ map, side: 1, toneMapped: false }))); cache.set(n, { map, env: pm.fromScene(es, .02).texture }); } return cache.get(n); };
  return {
    before, small: light || !!size, renderer, scene, camera, sun, hemi, bloom, grade, motion, get light() { return L; }, setLamps: l => { lamps = l; }, onTime: f => onTime.push(f),
    setTime(name) {
      const q = look(name); L = LIGHT[name]; dome.material.map = q.map; dome.material.needsUpdate = true; scene.environment = q.env; scene.environmentIntensity = L.env; scene.fog.color.set(L.fog[0]); scene.fog.density = L.fog[1];
      hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2]; sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; renderer.toneMappingExposure = L.exposure;
      U.sunC.value.set(L.sun[0]).multiplyScalar(Math.min(1, L.sun[1] / 2.6)); U.rimC.value.setRGB(...L.rim); U.day.value = L.stars ? .12 : 1; U.wet.value = name === "rain" ? 1 : 0;
      ink.u.haze.value.set(L.fog[0]); ink.u.shaft.value.set(...L.shaft).multiplyScalar(L.shaftK); ink.fog.mist.value = L.mist; { const g = GRADE[name] || GRADE.day, u = grade.uniforms; u.lo.value.set(...g.lo); u.hi.value.set(...g.hi); u.gam.value.set(...g.gam); u.sat.value = g.sat; u.con.value = g.con; bloom.strength = g.bloom[0]; bloom.radius = g.bloom[1]; bloom.threshold = g.bloom[2]; } onTime.forEach(f => f(L, name));
    },
    // at = the place we are looking at. mirror = [height, strength] or null
    render(t, at, { mirror: mi = null, blur = .8, focus = 6, dark = 0, sad = 0, warm = 0, line = 0 /* 1 = black ink lines on the world, as in a cartoon. The people have their own lines */, raining = false, inAir = [], skyAt = null, movers = [], eye = null, clear = 0 } = {}) {
      scene.fog.density = L.fog[1] * (1 - .62 * clear); ink.fog.mist.value = L.mist * (1 - .7 * clear);      // clean air when the camera is high, so the whole village can be seen
      U.T.value = t; dome.position.copy(camera.position).setY(0); camera.updateMatrixWorld();
      const d = V(...L.sun[2]).normalize(), sn = 60 / SH, tx = Math.round(at.x / sn) * sn, tz = Math.round(at.z / sn) * sn; sun.target.position.set(tx, at.y, tz); sun.position.copy(sun.target.position).addScaledVector(d, 90); sun.target.updateMatrixWorld(); sun.updateMatrixWorld();
      fill.position.copy(camera.position).add(V(0, 3, 0)); fill.target.position.copy(at); fill.target.updateMatrixWorld(); fill.intensity = L.stars ? .55 : .35;
      U.sunV.value.copy(d).transformDirection(camera.matrixWorldInverse); ink.fog.sunD.value.copy(d); { const s = camera.position.clone().addScaledVector(d, 400), q = s.clone().applyMatrix4(camera.matrixWorldInverse), k = L.glow && q.z < 0 ? L.glow * Math.min(1, -q.z / 400 * 1.6) : 0; s.project(camera); ink.u.sunS.value.set(s.x * .5 + .5, s.y * .5 + .5, k * Math.max(0, 1 - Math.max(0, Math.hypot(s.x, s.y) - 1) * .45)); } before.forEach(f => f(camera, t, at)); ink.fog.base.value = at.y;
      if (L.lamps) { const near = lamps.map(p => [p.distanceTo(at), p]).sort((a, b) => a[0] - b[0]); pool.forEach((l, i) => { const q = near[i]; l.intensity = q && q[0] < 34 ? (L.lamps === 1 ? 7.5 : 11) * L.lamps : 0; if (q) l.position.copy(q[1]); }); } else pool.forEach(l => { l.intensity = 0; });
      rain(raining, at); air(inAir, at, skyAt); renderer.shadowMap.needsUpdate = true; if (mi) mirror.draw(renderer, scene, camera, mi[0], mi[1]); else { U.mOn.value = 0; U.mMap.value = black; }
      ink.u.blur.value = blur; ink.u.focus.value = focus; ink.u.line.value = line; grade.uniforms.dark.value = dark; grade.uniforms.sad.value = sad; grade.uniforms.warm.value = warm; if (eye) { was.position.copy(eye.p); was.up.copy(camera.up); was.lookAt(eye.look); was.updateMatrixWorld(); } motion.set(movers, eye ? was : camera); composer.render();
    },
  };
}
