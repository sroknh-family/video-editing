// Motion blur, like a real film camera (the shutter stays open for half a picture). Only things that move fast get soft in their direction.
import * as THREE from "three";
import { Pass, FullScreenQuad } from "three/addons/postprocessing/Pass.js";
export const SHUTTER = 1 / 50;
export class MotionPass extends Pass {
  constructor(scene, camera, ink, w, h) {
    super(); Object.assign(this, { scene, camera, ink }); this.enabled = false; this.movers = []; this.prev = new THREE.Matrix4(); this.on = false;
    this.rt = new THREE.WebGLRenderTarget(w >> 1, h >> 1, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    const D = { value: ink.main.depthTexture }, PV = { value: this.prev }, px = { value: new THREE.Vector2(1 / w, 1 / h) };
    this.mat = new THREE.ShaderMaterial({ side: 2, uniforms: { D, PV, pM: { value: new THREE.Matrix4() }, px }, vertexShader: "uniform mat4 PV,pM;varying vec4 a,b;void main(){a=projectionMatrix*modelViewMatrix*vec4(position,1.);b=PV*pM*vec4(position,1.);gl_Position=a;}",
      fragmentShader: "uniform sampler2D D;varying vec4 a,b;void main(){vec2 u=a.xy/a.w*.5+.5;float z=texture2D(D,u).r;float e=.00004+.0004*(1.-z),d=a.z/a.w*.5+.5;if(abs(d-z)>e)discard;      /* in front too: that is the empty part of a person's card */gl_FragColor=vec4((a.xy/a.w-b.xy/b.w)*.5,0.,1.);}" });
    this.q = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { C: { value: null }, W: { value: this.rt.texture }, D, PV, IV: { value: new THREE.Matrix4() }, px }, vertexShader: "varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}",
      fragmentShader: `varying vec2 vUv;uniform sampler2D C,W,D;uniform mat4 PV,IV;uniform vec2 px;
void main(){vec3 c=texture2D(C,vUv).rgb;vec4 o=texture2D(W,vUv);vec4 w=IV*vec4(vec3(vUv,texture2D(D,vUv).r)*2.-1.,1.);vec4 p=PV*(w/w.w);vec2 bg=clamp(vUv-(p.xy/p.w*.5+.5),-.05,.05),v=o.a>.5?clamp(o.xy,-.07,.07):bg;float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 if(o.a<.5){vec2 m=vec2(0.);for(int i=0;i<14;i++){float a=(float(i)+j)/14.*2.-1.;for(int k=0;k<2;k++){vec4 n=texture2D(W,vUv+(k==0?vec2(a*.05,0.):vec2(a*.02,a*.02)));if(n.a>.5&&dot(n.xy,n.xy)>dot(m,m))m=n.xy;}}
  if(length(m/px)>length(v/px)+2.){vec3 s=vec3(0.);for(int i=0;i<16;i++){vec2 u=vUv+m*((float(i)+j)/16.-.5)*1.;vec4 n=texture2D(W,u);s+=n.a>.5?texture2D(C,u).rgb:c;}gl_FragColor=vec4(s/16.,1.);return;}}
 if(length(v/px)<.7){gl_FragColor=vec4(c,1.);return;}vec3 s=vec3(0.);float t=0.;for(int i=0;i<16;i++){vec2 u=vUv+v*((float(i)+j)/16.-.5);float n=texture2D(W,u).a,k=o.a>.5?1.:1.-.97*step(.5,n);s+=texture2D(C,u).rgb*k;t+=k;}gl_FragColor=vec4(s/max(t,.001),1.);}` }));
  }
  // movers: [thing, speed (metres a second), turn] . before: the camera a moment ago
  set(movers, before) { this.movers = movers; const c = this.camera; this.prev.multiplyMatrices(c.projectionMatrix, before.matrixWorldInverse); const d = before.position.distanceTo(c.position); this.enabled = movers.length > 0 || d > .012; }
  render(r, write, read) {
    const list = [], back = []; for (const [o, v, spin] of this.movers) o.traverse(m => { if (!m.isMesh || !m.visible) return; const p = m.matrixWorld.clone(); if (spin && m.parent?.userData.turn) p.multiply(new THREE.Matrix4().makeRotationZ(spin / m.parent.userData.turn * SHUTTER)); p.premultiply(new THREE.Matrix4().makeTranslation(-v.x * SHUTTER, -v.y * SHUTTER, -v.z * SHUTTER)); m.userData.was = p; list.push(m); });
    const old = r.getClearColor(new THREE.Color()).clone(), al = r.getClearAlpha(); r.setRenderTarget(this.rt); r.setClearColor(0, 0); r.clear();
    if (list.length) { const mask = this.camera.layers.mask, up = this.mat.uniforms.pM, sky = this.scene.background; for (const m of list) { back.push([m, m.layers.mask, m.onBeforeRender]); m.layers.enable(5); m.onBeforeRender = () => { up.value.copy(m.userData.was); this.mat.uniformsNeedUpdate = true; }; } this.camera.layers.set(5); this.scene.overrideMaterial = this.mat; const sh = r.shadowMap.needsUpdate; r.shadowMap.needsUpdate = false; r.render(this.scene, this.camera); r.shadowMap.needsUpdate = sh; this.scene.overrideMaterial = null; this.scene.background = sky; this.camera.layers.mask = mask; for (const [m, l, f] of back) { m.layers.mask = l; m.onBeforeRender = f; } }
    r.setClearColor(old, al); const u = this.q.material.uniforms; u.C.value = read.texture; u.IV.value.copy(this.camera.matrixWorld).multiply(this.camera.projectionMatrixInverse); r.setRenderTarget(this.renderToScreen ? null : write); this.q.render(r);
  }
}
