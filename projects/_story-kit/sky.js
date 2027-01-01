// The sky is a real HDR picture (an "HDRI"), made on this computer: light of the air, sun, soft clouds with light inside them, moon, stars.
// It lights the whole world and shines in windows, cars, gold and water.
// To use your own HDRI: put a .hdr file in assets/sky/ and name it here, for example  day: "assets/sky/my-sky.hdr"
import * as THREE from "three";
export const HDRI = {};
const C = h => new THREE.Color(h), FS = `varying vec2 vUv;uniform vec3 zen,mid,hor,lit,shade,sunC,sunD;uniform float cover,star,thick,gain;
float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);vec2 e=vec2(0.,1.);return mix(mix(mix(h3(i),h3(i+e.yxx),f.x),mix(h3(i+e.xyx),h3(i+e.yyx),f.x),f.y),mix(mix(h3(i+e.xxy),h3(i+e.yxy),f.x),mix(h3(i+e.xyy),h3(i+e.yyy),f.x),f.y),f.z);}
float fbm(vec3 p,int o){float a=.5,s=0.;for(int i=0;i<6;i++){if(i>=o)break;s+=a*n3(p);p=p*2.03+vec3(17.1,3.7,9.2);a*=.5;}return s;}
float dens(vec3 p,int o){float h=clamp((p.y-1.)/1.15,0.,1.),big=fbm(vec3(p.x*.80+5.,2.7,p.z*.80),3),f=fbm(p*vec3(2.3,2.9,2.3),o),top=.25+.75*smoothstep(cover,cover+.18,big);float m=smoothstep(cover-.03,cover+.13,big)*smoothstep(0.,.07,h)*smoothstep(top,top*.45,h);return clamp((m*1.3-f*1.22)*4.2,0.,1.);}
void main(){float th=3.14159265*(1.-vUv.y),ph=6.2831853*vUv.x;vec3 d=vec3(-cos(ph)*sin(th),cos(th),sin(ph)*sin(th));float e=max(d.y,0.),c=dot(d,sunD);
 vec3 col=mix(hor,mid,1.-exp(-e*8.5));col=mix(col,zen,smoothstep(.10,.80,e));
 float cs=max(c,0.);vec3 halo=sunC*(.055*pow(cs,5.)+.16*pow(cs,38.)+.55*pow(cs,420.));
 if(star>0.){vec3 q=d*190.,i=floor(q),f=fract(q)-.5;float r=h3(i),s=step(.9965,r)*smoothstep(.34,.0,length(f))*(.5+2.6*h3(i+7.));float band=exp(-pow(dot(d,normalize(vec3(.5,.55,-.66)))*3.4,2.));s+=band*step(.985,h3(floor(d*420.)))*.30*h3(floor(d*420.)+3.);col+=s*mix(vec3(.72,.82,1.25),vec3(1.25,1.,.72),h3(i+2.))*smoothstep(0.,.25,e);col+=band*(.35+.65*fbm(d*6.,4))*vec3(.10,.08,.20)*smoothstep(0.,.3,e);
  for(int k=0;k<2;k++){float a=k==0?1.38:4.525;vec3 m=normalize(vec3(-cos(a)*.79,.60,sin(a)*.79));float x=dot(d,m);vec3 u=normalize(cross(m,vec3(0,1,0))),v=cross(u,m);vec2 p=vec2(dot(d,u),dot(d,v))/.036;float r2=length(p);col+=vec3(1.,.86,.58)*(.10*pow(max(x,0.),40.)+.34*pow(max(x,0.),700.));if(r2<1.&&x>0.){float sea=smoothstep(.45,.62,fbm(vec3(p*1.7,3.+a),5));col=mix(col,vec3(2.2,2.05,1.62)*(1.-.34*sea)*(.72+.28*sqrt(1.-r2*r2)),smoothstep(1.,.93,r2));}}}
 // soft clouds: walk through them, and from each place walk a little to the sun
 float A=0.;vec3 K=vec3(0.);if(e>.012){float k=1./(e+.045),t0=k*1.,t1=min(k*2.15,t0+7.),st=(t1-t0)/40.,j=h3(vec3(gl_FragCoord.xy,1.));float T=1.,fade=exp(-t0*.050);for(int i=0;i<40;i++){float t=t0+(float(i)+j)*st;vec3 p=d*t;p.y=1.+(t-t0)/(t1-t0)*1.15;p.xz+=vec2(3.1,8.4);float q=dens(p,5);if(q>.01){float l=0.;for(int s=1;s<5;s++)l+=dens(p+sunD*float(s)*.13,3)*.13;float beer=exp(-l*6.5),powder=1.-exp(-q*5.),hg=.72+.9*pow(cs,6.);vec3 L=mix(shade,lit,clamp(beer*1.35,0.,1.))*(.80+.20*powder)+sunC*beer*hg*.10;float a=1.-exp(-q*st*9.*thick);K+=T*a*L;T*=1.-a;if(T<.02)break;}}A=(1.-T)*fade;K=K/max(1e-3,1.-T);K=mix(mix(hor,K,fade),K,.55);}
 col+=halo*(1.-A);if(star<.5&&cover>.1)col+=sunC*26.*smoothstep(.99955,.99985,c)*(1.-A*.97);col=mix(col,K+halo*.35,A*smoothstep(.0,.07,e));gl_FragColor=vec4(max(col,0.)*gain,1.);}`;
// reads a .hdr picture (Radiance RGBE)
async function readHdr(url) {
  const b = new Uint8Array(await (await fetch(url)).arrayBuffer()); let p = 0; const line = () => { let s = ""; while (b[p] !== 10) s += String.fromCharCode(b[p++]); p++; return s; }; let l = line(); while (!/^-Y \d+ \+X \d+/.test(l)) { if (p >= b.length) throw new Error(url + " is not a .hdr picture"); l = line(); }
  const [, h, w] = /^-Y (\d+) \+X (\d+)/.exec(l).map(Number), out = new Uint16Array(w * h * 4), row = new Uint8Array(w * 4), half = THREE.DataUtils.toHalfFloat;
  for (let y = 0; y < h; y++) {
    if (b[p] === 2 && b[p + 1] === 2 && !(b[p + 2] & 128)) { p += 4; for (let c = 0; c < 4; c++) for (let x = 0; x < w;) { let n = b[p++]; if (n > 128) { const v = b[p++]; n -= 128; while (n--) row[x++ * 4 + c] = v; } else while (n--) row[x++ * 4 + c] = b[p++]; } } else { row.set(b.subarray(p, p + w * 4)); p += w * 4; }
    for (let x = 0; x < w; x++) { const k = 2 ** (row[x * 4 + 3] - 136), o = ((h - 1 - y) * w + x) * 4; for (let c = 0; c < 3; c++) out[o + c] = half(Math.min(60000, row[x * 4 + c] * k)); out[o + 3] = 15360; }
  }
  const t = new THREE.DataTexture(out, w, h, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
export async function readSkies() { const out = {}; for (const [n, u] of Object.entries(HDRI)) { const t = await readHdr(u); t.mapping = THREE.UVMapping; out[n] = t; } return out; }
export function makeSky(renderer, L, name, size = 4096) {
  const rain = name === "rain", night = !!L.stars, rt = new THREE.WebGLRenderTarget(size, size / 2, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, depthBuffer: false }), k = night ? .8 : 1;
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, vertexShader: "varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: FS, uniforms: { zen: { value: C(L.sky[0]) }, mid: { value: C(L.sky[1]) }, hor: { value: C(L.sky[2]) }, lit: { value: C(L.cloud).multiplyScalar(night ? .9 : rain ? .9 : 1.16) }, shade: { value: C(L.cloud).lerp(C(L.sky[1]), night ? .6 : rain ? .5 : .62).multiplyScalar(night ? .55 : rain ? .66 : .80) }, sunC: { value: C(L.sun[0]).multiplyScalar(night ? .35 : rain ? .2 : 1) }, sunD: { value: new THREE.Vector3(...L.sun[2]).normalize() }, cover: { value: rain ? .05 : night ? .53 : L.cover ?? .485 }, star: { value: night ? 1 : 0 }, thick: { value: rain ? 1.6 : 1 }, gain: { value: k * (rain ? 1 : 1.06) } } });
  const s = new THREE.Scene(), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m), cam = new THREE.Camera(), old = renderer.getRenderTarget(), n = 8, tone = renderer.toneMapping; q.frustumCulled = false; s.add(q); renderer.toneMapping = THREE.NoToneMapping; renderer.setRenderTarget(rt);
  for (let i = 0; i < n; i++) { rt.scissorTest = true; rt.scissor.set(0, i * size / 2 / n, size, size / 2 / n); renderer.setRenderTarget(rt); renderer.render(s, cam); }      // in strips, so a small computer does not stop
  rt.scissorTest = false; renderer.setRenderTarget(old); renderer.toneMapping = tone; m.dispose(); rt.texture.anisotropy = 8; rt.texture.wrapS = THREE.RepeatWrapping; return rt.texture;
}
