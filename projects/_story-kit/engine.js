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
  day:    { sky: ["#1f78d8", "#5fb4f0", "#c4e6f8"], cloud: "#ffffff", fog: ["#bcdff2", .0026], hemi: ["#d2e6ff", "#b39f74", 1.05], sun: ["#fff0d0", 3.5, [46, 74, 50]], env: .55, lamps: 0, window: .12, shaft: [1, .93, .76], shaftK: .045, mist: .03, rim: [.85, .95, 1.1], exposure: 1.06, card: 1.12 },
  sunset: { sky: ["#4b58b4", "#f08f78", "#ffd48c"], cloud: "#ffcfae", fog: ["#f0ad8c", .0044], hemi: ["#d9a6cc", "#8d6c6c", .95], sun: ["#ffa85c", 3.5, [-62, 30, 40]], env: .55, lamps: .6, window: .7, shaft: [1, .66, .36], shaftK: .10, mist: .06, rim: [1.2, .72, .44], exposure: 1.06, card: 1.04 },
  // the last hour before evening: low sun, long shadows, warm dust in the air, blue sky
  golden: { sky: ["#2a6fc4", "#7db4dc", "#ffd58e"], cloud: "#ffdcc0", fog: ["#f8c98c", .0027], hemi: ["#a9c4f2", "#a8683c", .80], sun: ["#ffb057", 5.4, [72, 21, 15]], env: .50, lamps: .25, window: .5, shaft: [1, .66, .30], shaftK: .13, mist: .05, rim: [1.5, .92, .45], exposure: 1.02, card: 1.10, glow: 1, cover: .545 },
  night:  { sky: ["#070a2c", "#1b2166", "#54468f"], cloud: "#33367e", fog: ["#252458", .0062], hemi: ["#8a94ff", "#54406a", 1.15], sun: ["#9db0ff", 1.15, [-34, 62, 34]], env: .50, lamps: 1, window: 1.5, shaft: [.50, .58, 1], shaftK: .07, mist: .16, rim: [.55, .62, 1.2], exposure: 1.20, card: .92, stars: true },
  rain:   { sky: ["#66788c", "#8fa1b0", "#bcc8cf"], cloud: "#a9b6c0", fog: ["#a9b7c0", .0105], hemi: ["#ccdaea", "#857f78", 1.7], sun: ["#dbe6f2", .9, [30, 74, 40]], env: .7, lamps: .55, window: .6, shaft: [.8, .87, .95], shaftK: .02, mist: .22, rim: [.75, .88, 1], exposure: 1.06, card: .98 },
  inside: { sky: ["#2b86dc", "#79c3f2", "#dff3fa"], cloud: "#ffffff", fog: ["#ffe9cf", .0008], hemi: ["#fff3df", "#b99a80", 1.35], sun: ["#fff0d6", 1.9, [-12, 26, 46]], env: .50, lamps: .55, window: .55, shaft: [1, .93, .8], shaftK: .05, mist: 0, rim: [1, .92, .85], exposure: 1.02, card: 1.08 },
  insideNight: { sky: ["#070a2c", "#1b2166", "#54468f"], cloud: "#33367e", fog: ["#3a2c50", .001], hemi: ["#ffd9ac", "#5c4468", .80], sun: ["#9db0ff", .5, [-12, 26, 46]], env: .36, lamps: 1.25, window: .25, shaft: [1, .8, .6], shaftK: .03, mist: 0, rim: [1, .72, .5], exposure: 1.12, card: .92, stars: true },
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
  wood:    { h: "return .0016*fb(vec2(q.x*3.,q.y*26.)+s*7.)+.0006*fb(q*19.);", c: "float g=fb(vec2(q.x*3.,q.y*26.)+vP*7.),n=vo(q*vec2(1.1,3.1)+vP*9.).x;col*=.76+.44*g;col*=1.-.30*smoothstep(.16,.03,n);col*=.93+.14*h1(vP*3.1);ro*=.82+.4*g;" },
  bark:    { h: "vec2 a=abs(N.y)>.6?q:vec2(q.x*9.,q.y*1.7);return .016*rid(a+s*5.)+.004*vn(a*5.3);", c: "vec2 a=vec2(q.x*9.,q.y*1.7);float g=rid(a+vP*5.);col*=.62+.55*g;col=mix(col,col*vec3(.72,1.02,.62),.5*smoothstep(.52,.75,fb(q*1.6+vP)));" },
  plaster: { h: "return .0024*fb(q*5.)+.0009*vn(q*46.)-.0016*smoothstep(.62,.72,fb(q*2.1+4.));", c: WARP + "float g=fb(q*1.3),d=fb(vec2(w.x*3.,w.y*.4)),f=vn(q*46.);col*=.90+.16*g;col*=1.-.17*smoothstep(.54,.84,d);col*=1.-.10*smoothstep(.06,.0,vo(w*.55).y)*smoothstep(.45,.7,g);ro*=.88+.25*f;" },
  ground:  { h: "vec3 v=vo(q*7.);return .011*fb(q*5.)+.0035*vn(q*31.)+.010*smoothstep(.30,.05,v.x)*step(.72,v.z);", c: WARP + "float g=fb(w*.9),f=fb(q*9.);vec3 v=vo(q*7.);col*=.80+.24*g+.16*f;col=mix(col,col*mix(vec3(.72),vec3(1.22,1.18,1.10),h1(v.z*9.)),smoothstep(.28,.18,v.x)*step(.72,v.z));col*=1.-.14*smoothstep(.55,.75,fb(w*.33+5.));ro*=.85+.25*f;" },
  stone:   { h: "return .012*fb(q*4.+s)+.004*fb(q*19.)-.009*smoothstep(.05,.0,vo(q*1.5+.3*fb(q*3.)+s).y);", c: WARP + "float g=fb(w*1.7+vP),f=fb(q*17.),k=smoothstep(.05,.0,vo(q*1.5+.3*fb(q*3.)+vP).y);col*=.76+.34*g+.14*f;col*=1.-.28*k;col=mix(col,col*vec3(.66,.92,.52),.55*smoothstep(.50,.72,fb(w*1.1+21.))*smoothstep(-.2,.7,Nw.y+.25));ro*=.9+.2*f;" },
  grass:   { h: "return .016*vn(q*vec2(64.,38.))+.020*fb(q*vec2(17.,23.));", c: WARP + "float g=fb(w*.55),f=fb(q*vec2(17.,23.)),b=vn(q*vec2(64.,38.)),y=fb(w*.16+3.);col*=.64+.36*g+.30*f;col*=.90+.22*b;col=mix(col,col*vec3(1.16,1.05,.62),.42*smoothstep(.48,.78,y));" },
  asphalt: { h: "return .0032*vn(q*58.)+.0018*vn(q*131.)-.005*smoothstep(.025,.0,vo(q*.32+.2*fb(q*1.3)).y);", c: "float g=fb(q*.5),f=vn(q*58.),k=smoothstep(.022,.0,vo(q*.32+.2*fb(q*1.3)).y);col*=.80+.24*g+.12*f;col*=1.-.25*k;ro*=.78+.34*f;" },
  tile:    { h: "return .0011*fb(q*3.2)+.0004*vn(q*38.);", c: "float g=fb(q*2.2+vP*3.),f=vn(q*30.);col*=.91+.16*g;ro*=.42+.45*g+.1*f;" },
  roof:    { h: "return .0040*fb(q*18.)+.0016*vn(q*55.);", c: WARP + "float g=fb(w*2.4),f=vn(q*18.);col*=.82+.30*g;col*=1.-.20*smoothstep(.56,.80,fb(vec2(w.x*2.2,w.y*.5)+7.));col*=.94+.12*f;ro*=.74+.34*g;" },
  leaf:    { h: "return .0060*fb(q*12.)+.0030*rid(q*vec2(9.,26.)+s);", c: "float g=fb(q*2.6+vP),f=vn(q*19.),v=rid(q*vec2(9.,26.)+vP);col*=.60+.50*g+.20*f;col=mix(col,col*vec3(1.22,1.10,.60),.30*smoothstep(.5,.85,h1(vP*7.)*.5+g*.6));col*=.95+.10*v;ro*=.85+.3*f;" },
  cloth:   { h: "return .0085*fb(q*2.2+s*3.)+.0007*sin(q.x*210.)*sin(q.y*210.);", c: "float g=fb(q*2.2+vP*3.),f=sin(q.x*210.)*sin(q.y*210.);col*=.87+.22*g+.04*f*smoothstep(.02,.0,fwidth(q.x));" },
  petal:   { h: "return .0022*rid(q*vec2(24.,60.)+s);", c: "float g=fb(q*9.+vP*3.),v=rid(q*vec2(24.,60.)+vP);col*=.90+.16*g;col*=.96+.07*v;ro*=.75;" },
  metal:   { h: "return .0005*vn(q*40.)+.00018*vn(q*vec2(9.,230.));", c: "float g=fb(q*vec2(1.,7.)*2.),f=vn(q*40.);col*=.88+.2*g;ro*=.6+.7*g+.15*f;" },
  coat:    { h: "return .00035*fb(q*5.);", c: "float g=fb(q*2.+vP),f=vn(q*260.);col*=.96+.07*g;col+=.05*step(.93,f)*smoothstep(.01,.0,fwidth(q.x));ro*=.85+.35*g;" },
  gold:    { h: "return .0020*fb(q*15.)+.0007*vn(q*62.);", c: "float g=fb(q*6.),f=vn(q*33.);col*=.80+.34*g;col=mix(col,col*vec3(1.08,.86,.62),.5*smoothstep(.5,.75,fb(q*3.+4.)));ro*=.62+.62*g+.1*f;" },
  fur:     { h: "return .0016*vn(vec2(q.x*70.,q.y*210.)+s)+.0030*fb(q*13.);", c: "FUR" },
  furp:    { h: "return .0016*vn(vec2(q.x*70.,q.y*210.)+s)+.0030*fb(q*13.);", c: "float k=smoothstep(.50,.53,fb(vL.zy*1.5+vec2(vL.x*.9,0.)+3.7));col=mix(col,vec3(.93,.86,.76),k);FUR" },
  furt:    { h: "return .0014*vn(vec2(q.x*90.,q.y*260.)+s)+.0020*fb(q*18.);", c: "float k=smoothstep(.10,.55,sin(vL.z*62.+4.*fb(vL.xy*9.)+vL.y*9.));col*=1.-.36*k*smoothstep(-.1,.5,Nl.y+.45);FUR" },
  hide:    { h: "vec2 w=q+.05*vec2(vn(q*7.),vn(q*7.+4.));return -.0045*smoothstep(.16,.0,vo(w*vec2(11.,17.)).y)+.0040*fb(q*8.);", c: "float g=fb(q*3.),k=smoothstep(.14,.0,vo(q*vec2(11.,17.)).y);col*=.84+.28*g;col*=1.-.14*k;col=mix(col,col*vec3(1.16,.98,.84),.4*smoothstep(.5,.75,fb(q*1.7+8.)));" },
  feather: { h: "return .0040*scl(q*vec2(26.,30.));", c: "float k=scl(q*vec2(26.,30.)),g=fb(q*5.);col*=.80+.20*g+.22*k;" },
  plain:   { h: "return .0005*fb(q*22.);", c: "float g=fb(q*3.);col*=.93+.12*g;ro*=.9+.2*g;" },
};
for (const k of Object.values(KIND)) k.c = k.c.replace("FUR", "float g=fb(q*4.+vP),f=vn(vec2(q.x*70.,q.y*210.));col*=.82+.24*g+.12*f;col=mix(col,col*1.25+.05,.45*smoothstep(-.25,-.9,Nl.y));");
const RO = { bark: .9, stone: .9, petal: .62, coat: .26, gold: .32, fur: .88, furp: .88, furt: .88, hide: .78, feather: .8, wood: .68, plaster: .88, ground: .95, grass: .95, asphalt: .86, tile: .42, roof: .62, leaf: .70, cloth: .92, metal: .34, plain: .6 };
export const SURFACE = {          // Blender material name -> how it behaves
  furp: /^furp_/, furt: /^furt_/, fur: /^fur_/, hide: /^(hide.*|buffalo|beast_hoof)$/, feather: /^feather_/, bark: /^(trunk.*|log.*)$/, stone: /^(stone|rock.*|concrete|bank)$/, gold: /^(gold|temple_gold|naga_gold|naga_deep)$/, petal: /^(petal_.*|tint_pink|pink|lotus)$/,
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
{ vec3 Nw=normalize(vNw),Nl=normalize(vNl),col=diffuseColor.rgb,A_,B_;vec2 q=flatq(Nl,A_,B_);float ro=1.,dist=length(cameraPosition-vW);
 ${(KIND[kind] ?? KIND.plain).c}
 float near=smoothstep(60.,16.,dist);col=mix(diffuseColor.rgb*.96,col,mix(.55,1.,near));
 ${/leaf|grass/.test(kind) ? "" : "col*=mix(.74,1.,smoothstep(-.05,.5,vW.y-floor(mY*0.)));"}
 gWet=wet*(Nw.y>.5?1.:.35);col*=1.-.34*gWet;gH=near*(1.-.8*gWet);gR=mix(ro,.28,gWet*.8);
 float up=smoothstep(1.6,-.5,vW.y)*smoothstep(13.,8.,abs(vW.x-58.-5.*sin(-vW.z/26.)));
 ${kind === "grass" || kind === "leaf" ? "" : "if(up>.01&&vW.y<1.6)col+=col*caustic(q*1.1,T*.5+23.)*up*(.3+.9*day);"}
 diffuseColor.rgb=col; }`)
      .replace("#include <lights_physical_fragment>", `#include <lights_physical_fragment>${/ground|grass|asphalt/.test(kind) ? "\nmaterial.specularColor*=.35;material.specularF90=.18;" : ""}`)      // earth and road do not turn white when we look at the sun
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor*gR,.05,1.);")
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\n{vec3 Nl=normalize(vNl),A,B;vec2 q=flatq(Nl,A,B);float fw=max(length(dFdx(q)),length(dFdy(q))),e=.0016+.75*fw,k=gH*smoothstep(.060,.012,fw);if(k>.01){float h0=hh(q,Nl,vP);vec3 g=(A*(hh(q+vec2(e,0.),Nl,vP)-h0)+B*(hh(q+vec2(0.,e),Nl,vP)-h0))/e*k;g-=Nl*dot(g,Nl);normal=normalize(normal-clamp(normalMatrix*g,-.9,.9));}}`)
      .replace("#include <opaque_fragment>", `{ vec3 E=normalize(vViewPosition);float fr=pow(1.-clamp(dot(E,normal),0.,1.),3.2);
 ${sss ? `float back=pow(clamp(dot(E,-normalize(sunV+normal*.35)),0.,1.),2.5)+.32*pow(clamp(.5+.5*dot(normal,-sunV),0.,1.),2.);outgoingLight+=diffuseColor.rgb*sunC*back*${sss.toFixed(2)}*${/skin|hide/.test(kind) ? "vec3(1.,.52,.40)" : kind === "leaf" ? "vec3(1.,1.12,.45)" : /fur|feather/.test(kind) ? "vec3(1.,.80,.62)" : "vec3(1.)"}*.30;float wr=dot(normal,sunV);outgoingLight+=diffuseColor.rgb*mix(diffuseColor.rgb,vec3(1.,.62,.48),${/skin|hide|petal/.test(kind) ? ".35" : ".12"})*sunC*smoothstep(-.55,.05,wr)*smoothstep(.45,.0,wr)*${(sss * .16).toFixed(3)};` : ""}
 ${rim ? `outgoingLight+=rimC*fr*${rim.toFixed(2)}*(.35+.65*clamp(normalize(vNw).y+.5,0.,1.))*(1.-.75*step(.9,normalize(vNw).y))*mix(vec3(1.),diffuseColor.rgb*2.,.6);` : ""}
 ${floor ? `if(mOn>0.&&normalize(vNw).y>.85&&abs(vW.y-mY)<.24){ float pud=${kind === "tile" || kind === "wood" ? "1." : "smoothstep(.40,.62,fb(vW.xz*.42+13.))"};vec2 rip=(vec2(vn(vW.xz*7.+T*.4),vn(vW.zx*7.+4.-T*.3))-.5)*.010*(1.+wet);vec4 uv=mMat*vec4(vW,1.);vec2 u=uv.xy/uv.w+rip;vec3 r=vec3(0.);float sf=mix(mix(3.,.8,pud),2.6+.5*gR,(1.-wet)*day);for(int i=0;i<9;i++){float a=float(i)*2.4,k=sqrt((float(i)+.5)/9.);r+=textureLod(mMap,u+vec2(cos(a)*.5,sin(a))*k*.0032*sf,sf).rgb;}r/=9.;float Ey=normalize(cameraPosition-vW).y;float dry=(1.-wet)*smoothstep(.3,.9,day);outgoingLight=mix(outgoingLight,min(r,vec3(2.2)),clamp((.07+.75*pow(1.-max(0.,Ey),2.8))*mix(.25,1.,mix(pud,.45,dry))*mOn*mix(${shiny ? ".70" : ".22"},${shiny ? ".62" : "0."},dry)*mix(1.,1.3,wet),0.,.9)); }` : ""}
 }\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => ["kit2", kind, sss, rim, sway, floor, coat].join();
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
 vec3 bed=mix(vec3(.030,.17,.21),vec3(.36,.36,.24)*(.7+.6*fb(q*2.3)),shallow*.8);float ca=caustic(q*.8+w*.5,T*.55+11.)*smoothstep(60.,14.,ds);
 ${pond ? "bed=mix(vec3(.018,.085,.075),vec3(.05,.10,.06),fb(q*.7));ca*=.15;" : ""}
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
 vec3 deep=vec3(.30,.62,.74),hi=vec3(.97,1.,1.);float w=smoothstep(.34,.66,foam)*.75+.25*smoothstep(.8,2.1,ta);
 outgoingLight=mix(deep,hi,clamp(w,0.,1.))*(.20+.80*day)*(.80+.28*max(sunC.r,.35)*.5)*(.88+.16*a); }` : `{ vec2 q=vW.xz;float ds=length(cameraPosition-vW);vec3 E=normalize(cameraPosition-vW);vec2 w;float foam=0.,shallow,ring=0.;
 ${flow ? `float u=vF.x,v=vF.y,mid=1.-pow(abs(u*2.-1.),2.),steep=1.-smoothstep(.80,.985,abs(vNw.y)),sp=.9+2.6*steep;vec2 f2=vec2(u*6.,v*.85-T*sp);w=vec2(vn(f2*vec2(1.3,1.))-.5,vn(f2*vec2(1.7,1.6)+5.)-.5);shallow=1.-.75*mid;
 float st=vn(vec2(u*15.,v*1.05-T*sp*1.1)),s2=vn(vec2(u*30.+4.,v*2.3-T*sp*2.2));foam=smoothstep(.72-.42*steep,.90-.36*steep,st*.62+s2*.38)+.55*smoothstep(.62,.95,abs(u*2.-1.))*smoothstep(.45,.7,s2);`
 : `vec2 c=${pool ? "vec2(-55.,-183.2)" : "vec2(-93.,-131.)"};float d=length((q-c)*vec2(${pool ? ".62" : "1."},1.)),dc=length(q-${pool ? "vec2(-55.,-173.)" : "vec2(-106.,-126.)"});w=vec2(vn(q*vec2(1.3,2.1)+T*.35)-.5,vn(q*vec2(1.5,1.9)-T*.31+9.)-.5)*${pool ? "1." : ".6"}+.4*vec2(vn(q*4.6+T*.8)-.5,vn(q*5.-T*.7+4.)-.5);
 ring=sin(d*3.6-T*5.2)*exp(-d*${pool ? ".20" : ".5"});w+=normalize(q-c+.001)*ring*.55;shallow=smoothstep(${pool ? "7.,12.4" : "8.5,15.3"},dc);
 float n=vn(q*3.1-normalize(q-c+.001)*T*.9),n2=vn(q*7.3+T*.5);foam=smoothstep(${pool ? "5.2,1.2" : "2.2,.3"},d+2.4*(n-.5))*(.55+.6*n2)+.5*smoothstep(.12,.0,abs(shallow-.93+.05*n))*step(.4,n2);`}
 float f=.04+.96*pow(1.-clamp(E.y+w.x*.12,0.,1.),3.2);vec3 stones=mix(vec3(.42,.40,.30),vec3(.62,.58,.47),fb(q*2.6))*(.7+.5*vn(q*6.));
 float ca=caustic(q*.9+w*.5,T*.6+11.)*smoothstep(50.,12.,ds);vec3 body=mix(vec3(.035,.30,.36),stones*vec3(.62,.92,.88),shallow*.85)*(.18+.92*day)+ca*mix(.25,.9,shallow)*max(sunC,vec3(.14,.17,.3))*.30*(.15+.55*day);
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
void main(){vec3 p=pos(vUv);float a0=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));
 float ao=1.;if(-p.z<90.){vec3 l=pos(vUv-vec2(px.x,0.)),r=pos(vUv+vec2(px.x,0.)),b=pos(vUv-vec2(0.,px.y)),t=pos(vUv+vec2(0.,px.y));vec3 dx=abs(l.z-p.z)<abs(r.z-p.z)?p-l:r-p,dy=abs(b.z-p.z)<abs(t.z-p.z)?p-b:t-p;vec3 n=normalize(cross(dx,dy));float o=0.;for(int i=0;i<16;i++){float k=(float(i)+.5)/16.,a=a0*6.2832+float(i)*2.39996;vec2 u=vUv+vec2(cos(a),sin(a))*.55*k*vec2(P[0][0],P[1][1])*.5/-p.z;vec3 v=pos(u)-p;float d=length(v)+1e-4;o+=max(0.,dot(v/d,n)-.12)*smoothstep(1.,.15,d);}ao=clamp(1.-o/16.*2.1,0.,1.);}
 // walk along the eye ray: how much mist, and how much of it is lit by the sun
 vec3 c=CW[3].xyz,w=(CW*vec4(p,1.)).xyz-c;float L=min(length(w),52.);w=normalize(w);float F=0.,G=0.;
 for(int i=0;i<18;i++){float d=L*(float(i)+a0)/18.;vec3 q=c+w*d;float den=exp(-max(0.,q.y-base)*.34)*(.55+.9*vn(q.xz*.22+vec2(T*.16,T*.05)+q.y*.3));F+=den;vec4 s=SM*vec4(q,1.);s.xyz/=s.w;float lit=(any(lessThan(s.xyz,vec3(0.)))||any(greaterThan(s.xyz,vec3(1.))))?1.:texture(S,vec3(s.xy,s.z-.0015));G+=lit*(.35+.65*den);}
 F*=L/18./26.;G*=L/18./26.;float ph=pow(max(0.,dot(w,sunD)),3.)*1.6+.35;gl_FragColor=vec4(ao,1.-exp(-F*mist*3.),G*ph,1.);}` }));
    this.u = { line: { value: 1 }, blur: { value: 0 }, focus: { value: 8 }, haze: { value: new THREE.Color() }, shaft: { value: V() }, sunS: { value: V(0, 0, 0) }, aoC: { value: V(.30, .22, .40) } };
    this.mix = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { C: { value: this.main.texture }, A: { value: this.ao.texture }, G: { value: this.geo.texture }, GD: { value: this.geo.depthTexture }, D, PI, ...this.u, px: { value: new THREE.Vector2(1 / w, 1 / h) } }, vertexShader: VS,
      fragmentShader: com + `uniform sampler2D C,A,G,GD;uniform vec2 px;uniform float line,blur,focus;uniform vec3 haze,shaft,aoC,sunS;
vec3 soft(vec2 u){vec3 s=vec3(0.);vec2 e=px*2.;for(int x=-2;x<2;x++)for(int y=-2;y<2;y++)s+=texture2D(A,u+(vec2(x,y)+.5)*e).rgb;return s/16.;}
float edge(vec2 u,float r){float z=min(90.,lz(GD,u));vec4 g=textureLod(G,u,0.);float o=0.;vec2 d[4];d[0]=vec2(r,0.);d[1]=vec2(0.,r);d[2]=vec2(r,r)*.7;d[3]=vec2(-r,r)*.7;
 for(int i=0;i<4;i++){vec2 q=d[i]*px;float a=min(90.,lz(GD,u+q)),b=min(90.,lz(GD,u-q));vec4 ga=textureLod(G,u+q,0.),gb=textureLod(G,u-q,0.);o=max(o,smoothstep(.012,.04,abs(a+b-2.*z)/z));float nn=max(distance(ga.xyz,g.xyz),distance(gb.xyz,g.xyz));o=max(o,.78*smoothstep(.26,.58,nn));o=max(o,.55*step(.003,abs(ga.w-gb.w)));}return o*smoothstep(62.,10.,z);}
void main(){float zm=lz(D,vUv),zg=lz(GD,vUv);vec3 c=textureLod(C,vUv,0.).rgb;
 if(blur>0.){float coc=clamp((zm-focus)/max(3.5,focus*.85)-.18,0.,1.4)*blur*.0075;if(coc>.0004){vec3 s=c;float w=1.;for(int i=0;i<24;i++){float k=sqrt((float(i)+.5)/24.),a=float(i)*2.39996;vec2 u=vUv+vec2(cos(a),sin(a)*px.y/px.x)*k*coc;if(lz(D,u)>focus*.92){vec3 t=min(textureLod(C,u,0.).rgb,vec3(4.8));float l=max(t.r,max(t.g,t.b)),b=1.+smoothstep(1.,2.5,l)*2.4;s+=t*b;w+=b;}}c=s/w;}}
 vec3 A3=soft(vUv);c*=mix(aoC,vec3(1.),A3.r);
 if(zm>zg-.06-zg*.01){float r=mix(1.30,.62,smoothstep(5.,30.,zg));float e=.25*(edge(vUv+px*vec2(.25,.12),r)+edge(vUv+px*vec2(-.25,-.12),r)+edge(vUv+px*vec2(.12,-.25),r)+edge(vUv+px*vec2(-.12,.25),r));c=mix(c,c*vec3(.13,.08,.12)+vec3(.006,.003,.010),e*line*mix(1.,.30,clamp((zm-focus)/14.*blur,0.,1.)));}
 c=mix(c,haze,clamp(A3.g,0.,.75));c+=shaft*A3.b;
 // low sun: light comes between the trees in long rays
 if(sunS.z>0.){vec2 q=(vUv-sunS.xy)*vec2(px.y/px.x,1.);float r=length(q),j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),g=0.;for(int i=0;i<28;i++){vec2 u=mix(vUv,sunS.xy,(float(i)+j)/28.);u=clamp(u,.002,.998);g+=step(140.,lz(D,u));}g/=28.;c+=vec3(1.,.64,.28)*sunS.z*g*(.36*exp(-r*1.6)+.75*exp(-r*5.));c=mix(c,haze*1.1,.20*sunS.z*exp(-r*1.4)*smoothstep(8.,90.,zm));}
 if(!(c.r+c.g+c.b<1e4))c=haze;gl_FragColor=vec4(max(c,0.),1.);}      /* isnan: one broken point must not fill the picture */` }));
  }
  render(r, write) {
    r.setRenderTarget(this.main); r.clear(); r.render(this.scene, this.camera); const e = this.eye, c = this.camera;
    e.position.copy(c.position); e.quaternion.copy(c.quaternion); e.projectionMatrix.copy(c.projectionMatrix); e.projectionMatrixInverse.copy(c.projectionMatrixInverse); e.updateMatrixWorld();
    this.scene.overrideMaterial = this.over; r.setRenderTarget(this.geo); r.setClearColor("#808080", 0); r.clear(); r.render(this.scene, e); this.scene.overrideMaterial = null; r.setClearColor("#000", 1);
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
  const petal = mk(90, {}, `attribute vec3 s;attribute float n;uniform float T;uniform vec3 c;varying float a;varying vec2 u;varying float k;void main(){u=uv-.5;k=s.x;vec3 B=vec3(18.,6.,18.),p=s*B+vec3(T*.45+.4*sin(T+n),-T*(.22+.2*s.y),.3*sin(T*.7+n*2.));p=mod(p,B)-.5*B+c+vec3(0.,2.8,0.);a=smoothstep(1.8,3.,distance(p,cameraPosition));float q=T*(1.+s.z)+n,z=1.;mat2 m=mat2(cos(q),-sin(q),sin(q),cos(q));vec2 e=m*(position.xy*vec2(.085,.05*(.35+.65*abs(sin(q*1.7)))));gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.)+vec4(e,0.,0.));}`,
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
  day:    { lo: [.006, .012, .034], hi: [.022, .014, -.006], gam: [1, 1, 1], sat: 1.26, con: .34, bloom: [.18, .55, 1.45] },
  sunset: { lo: [.014, .006, .046], hi: [.022, .012, -.004], gam: [1, 1, .97], sat: 1.04, con: .30, bloom: [.20, .60, 1.45] },
  golden: { lo: [.004, .010, .040], hi: [.034, .016, -.012], gam: [1, 1, 1], sat: 1.22, con: .46, bloom: [.22, .70, 1.55] },
  night:  { lo: [.004, .008, .046], hi: [.040, .018, -.010], gam: [1, .99, .96], sat: 1.28, con: .30, bloom: [.30, .72, 1.12] },
  rain:   { lo: [.002, .014, .026], hi: [.004, .010, .012], gam: [1, .99, .98], sat: 1.12, con: .30, bloom: [.30, .62, 1.15] },
  inside: { lo: [.014, .008, .022], hi: [.024, .014, -.006], gam: [1, 1, 1.01], sat: 1.24, con: .32, bloom: [.18, .55, 1.45] },
  insideNight: { lo: [.012, .004, .036], hi: [.036, .016, -.010], gam: [1, 1, 1], sat: 1.24, con: .32, bloom: [.20, .60, 1.35] },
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
void main(){vec3 c=texture2D(tDiffuse,vUv).rgb;vec3 hal=vec3(0.);for(int i=0;i<10;i++){float a=float(i)*2.4,k=sqrt((float(i)+.5)/10.);vec3 s=texture2D(tDiffuse,vUv+vec2(cos(a),sin(a))*k*13.*px).rgb;hal+=max(vec3(0.),s-.86);}c+=hal/10.*vec3(.34,.12,.05)*(1.-c);
 c=pow(max(c,0.),gam);float l=dot(c,vec3(.25,.62,.13)),mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),v=(mx-mn)/max(mx,.001);c=mix(vec3(l),c,mix(sat+(1.-v)*.16-.14*v,.78,sad));c=mix(c,c*c*(3.-2.*c),con);
 c+=lo*(1.-l)*(1.-l)+hi*smoothstep(.45,1.,l)*(1.-.5*l);if(sad>0.)c=mix(c,c*vec3(.84,.92,1.12)+vec3(-.006,.002,.022)*(1.-l),sad);if(warm>0.)c=mix(c,c*vec3(1.08,1.01,.88)+vec3(.02,.01,-.006),warm);
 vec2 q=vUv-.5;c*=1.-.26*smoothstep(.40,.90,length(q*vec2(.95,.84)));c*=1.-dark;c+=(fract(sin(dot(gl_FragCoord.xy+floor(t*12.),vec2(12.9898,78.233)))*43758.5453)-.5)*.008;gl_FragColor=vec4(c,1.);}` });
  const motion = new MotionPass(scene, camera, ink, width, height), was = new THREE.PerspectiveCamera(); composer.addPass(ink); composer.addPass(motion); composer.addPass(bloom); composer.addPass(new OutputPass()); composer.addPass(grade);
  let L = LIGHT.day, lamps = [], onTime = []; const before = [];
  const look = n => { if (!cache.has(n)) { const map = skies[n] || makeSky(renderer, LIGHT[n], n, light ? 2048 : 4096), es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ map, side: 1, toneMapped: false }))); cache.set(n, { map, env: pm.fromScene(es, .02).texture }); } return cache.get(n); };
  return {
    before, light: light || !!size, renderer, scene, camera, sun, hemi, bloom, grade, motion, get light() { return L; }, setLamps: l => { lamps = l; }, onTime: f => onTime.push(f),
    setTime(name) {
      const q = look(name); L = LIGHT[name]; dome.material.map = q.map; dome.material.needsUpdate = true; scene.environment = q.env; scene.environmentIntensity = L.env; scene.fog.color.set(L.fog[0]); scene.fog.density = L.fog[1];
      hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2]; sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; renderer.toneMappingExposure = L.exposure;
      U.sunC.value.set(L.sun[0]).multiplyScalar(Math.min(1, L.sun[1] / 2.6)); U.rimC.value.setRGB(...L.rim); U.day.value = L.stars ? .12 : 1; U.wet.value = name === "rain" ? 1 : 0;
      ink.u.haze.value.set(L.fog[0]); ink.u.shaft.value.set(...L.shaft).multiplyScalar(L.shaftK); ink.fog.mist.value = L.mist; { const g = GRADE[name] || GRADE.day, u = grade.uniforms; u.lo.value.set(...g.lo); u.hi.value.set(...g.hi); u.gam.value.set(...g.gam); u.sat.value = g.sat; u.con.value = g.con; bloom.strength = g.bloom[0]; bloom.radius = g.bloom[1]; bloom.threshold = g.bloom[2]; } onTime.forEach(f => f(L, name));
    },
    // at = the place we are looking at. mirror = [height, strength] or null
    render(t, at, { mirror: mi = null, blur = .8, focus = 6, dark = 0, sad = 0, warm = 0, line = 1, raining = false, inAir = [], skyAt = null, movers = [], eye = null, clear = 0 } = {}) {
      scene.fog.density = L.fog[1] * (1 - .62 * clear); ink.fog.mist.value = L.mist * (1 - .7 * clear);      // clean air when the camera is high, so the whole village can be seen
      U.T.value = t; dome.position.copy(camera.position).setY(0); camera.updateMatrixWorld();
      const d = V(...L.sun[2]).normalize(), sn = 60 / SH, tx = Math.round(at.x / sn) * sn, tz = Math.round(at.z / sn) * sn; sun.target.position.set(tx, at.y, tz); sun.position.copy(sun.target.position).addScaledVector(d, 90); sun.target.updateMatrixWorld(); sun.updateMatrixWorld();
      fill.position.copy(camera.position).add(V(0, 3, 0)); fill.target.position.copy(at); fill.target.updateMatrixWorld(); fill.intensity = L.stars ? .55 : .35;
      U.sunV.value.copy(d).transformDirection(camera.matrixWorldInverse); ink.fog.sunD.value.copy(d); { const s = camera.position.clone().addScaledVector(d, 400), q = s.clone().applyMatrix4(camera.matrixWorldInverse), k = L.glow && q.z < 0 ? L.glow * Math.min(1, -q.z / 400 * 1.6) : 0; s.project(camera); ink.u.sunS.value.set(s.x * .5 + .5, s.y * .5 + .5, k * Math.max(0, 1 - Math.max(0, Math.hypot(s.x, s.y) - 1) * .45)); } before.forEach(f => f(camera, t)); ink.fog.base.value = at.y;
      if (L.lamps) { const near = lamps.map(p => [p.distanceTo(at), p]).sort((a, b) => a[0] - b[0]); pool.forEach((l, i) => { const q = near[i]; l.intensity = q && q[0] < 34 ? 12 * L.lamps : 0; if (q) l.position.copy(q[1]); }); } else pool.forEach(l => { l.intensity = 0; });
      rain(raining, at); air(inAir, at, skyAt); renderer.shadowMap.needsUpdate = true; if (mi) mirror.draw(renderer, scene, camera, mi[0], mi[1]); else { U.mOn.value = 0; U.mMap.value = black; }
      ink.u.blur.value = blur; ink.u.focus.value = focus; ink.u.line.value = line; grade.uniforms.dark.value = dark; grade.uniforms.sad.value = sad; grade.uniforms.warm.value = warm; if (eye) { was.position.copy(eye.p); was.up.copy(camera.up); was.lookAt(eye.look); was.updateMatrixWorld(); } motion.set(movers, eye ? was : camera); composer.render();
    },
  };
}
