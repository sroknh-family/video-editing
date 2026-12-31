// Rain, splashes, water on the window, and romduol petals (the national flower of Cambodia).
// Everything depends only on the time, so every render gives the same picture.
import * as THREE from "three";
import { rng } from "./engine.js";

function many(world, n, geo, attrs, uniforms, vs, fsx, blending = 2, order = 4) {
  const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; g.setAttribute("position", geo.attributes.position); g.setAttribute("uv", geo.attributes.uv); g.instanceCount = n;
  for (const [k, [size, f]] of Object.entries(attrs)) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: n }, f).flat()), size));
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, blending, uniforms, vertexShader: vs, fragmentShader: fsx }));
  m.frustumCulled = false; m.layers.set(1); m.renderOrder = order; world.scene.add(m); return m;
}

export function makeWeather(world) {
  const R = rng(9), plane = new THREE.PlaneGeometry(1, 1), v3 = () => [R(), R(), R()];
  const mk = (n, box) => many(world, n, plane, { s: [3, v3], k: [1, () => [R(.6, 1)]] },
    { T: { value: 0 }, c: { value: new THREE.Vector3() }, box: { value: new THREE.Vector3(...box) }, amt: { value: 0 }, wind: { value: 0 }, near: { value: 1.2 } },
    `attribute vec3 s;attribute float k;uniform float T,amt,wind,near;uniform vec3 c,box;varying float a;varying vec2 u;
     void main(){u=uv;vec3 p=s*box+vec3(wind*T*k,-15.*T*k,0.);p=mod(p,box)-.5*box+c;vec3 d=normalize(vec3(wind,-15.,0.));vec3 e=normalize(cross(d,normalize(cameraPosition-p)));
     float z=distance(cameraPosition,p);p+=d*position.y*.62*k+e*position.x*(.006+.0011*z);a=step(s.x*.999,amt)*smoothstep(near,near+1.2,z)*k*step(0.,p.y);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    `varying float a;varying vec2 u;void main(){float f=a*(1.-abs(u.x*2.-1.))*smoothstep(0.,.3,u.y)*smoothstep(1.,.6,u.y);gl_FragColor=vec4(vec3(.62,.74,1.)*f*.46,1.);}`);
  const out = mk(5200, [22, 11, 22]), street = mk(1500, [12, 7, 7]);
  street.material.uniforms.c.value.set(59, 3.2, -6.6); street.material.uniforms.near.value = 0;

  const flat = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
  const splash = many(world, 900, flat, { s: [3, v3] }, { T: { value: 0 }, c: { value: new THREE.Vector3() }, amt: { value: 0 } },
    `attribute vec3 s;uniform float T,amt;uniform vec3 c;varying float a;varying vec2 u;void main(){u=uv-.5;float q=T*1.7+s.y*17.,n=floor(q),f=fract(q);vec2 r=fract(s.xz+n*vec2(.618,.377))*vec2(17.,15.)-vec2(8.5,7.5);float w=.05+.24*f;a=(1.-f)*amt;vec3 p=vec3(c.x+r.x,.022,c.z+r.y)+position*w;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    `varying float a;varying vec2 u;void main(){float r=length(u)*2.;float f=smoothstep(.62,.84,r)*smoothstep(1.,.86,r);gl_FragColor=vec4(vec3(.7,.82,1.)*f*a*.50,1.);}`);

  const glass = new THREE.Mesh(new THREE.PlaneGeometry(4.9, 1.9), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: 2, uniforms: { T: { value: 0 }, amt: { value: 0 } },
    vertexShader: "varying vec2 u;void main(){u=uv*vec2(4.9,1.9);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `varying vec2 u;uniform float T,amt;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
      float layer(vec2 q,float n,float sp){q*=vec2(n,n*.32);float i=floor(q.x);float k=h(vec2(i,n));q.y+=T*sp*(.4+k)+k*9.+.25*sin(T*1.7+k*20.);vec2 c=vec2(i,floor(q.y));vec2 f=fract(vec2(q.x,q.y));float x=.5+.24*sin(q.y*2.1+k*9.);float on=step(.45,h(c));
      float d=length((f-vec2(x,.22))*vec2(1.,3.1));float tail=smoothstep(.10,.0,abs(f.x-x))*smoothstep(.22,.30,f.y)*smoothstep(1.,.3,f.y);return on*(smoothstep(.20,.05,d)*.9+tail*.28);}
      void main(){float d=layer(u,7.,.55)+.7*layer(u+3.3,13.,.34);gl_FragColor=vec4(vec3(.72,.82,1.)*d*amt*.42,1.);}`,
  }));
  glass.position.set(58.83, 2.0, -2.36); glass.layers.set(1); glass.renderOrder = 5; world.scene.add(glass);

  // Pale gold petals with a pink edge, slowly turning in the air
  const petals = many(world, 130, plane, { s: [3, v3], k: [1, () => [R(.6, 1.25)]] }, { T: { value: 0 }, c: { value: new THREE.Vector3() }, box: { value: new THREE.Vector3(6, 4, 5) }, amt: { value: 0 } },
    `attribute vec3 s;attribute float k;uniform float T,amt;uniform vec3 c,box;varying vec2 u;varying float a;
     void main(){u=uv-.5;vec3 p=s*box+vec3(.34*T*k,-.42*T*k,.10*T);p.x+=.3*sin(T*1.1*k+s.z*20.);p=mod(p,box)-.5*box+c;float r=T*1.6*k+s.x*20.,q=T*1.1+s.y*20.;vec3 o=vec3(position.x*cos(r),position.x*sin(r)*sin(q)+position.y*cos(q),position.y*sin(q))*.085*k;a=step(s.y,amt)*smoothstep(.6,1.4,distance(cameraPosition,p));gl_Position=projectionMatrix*viewMatrix*vec4(p+o,1.);}`,
    `varying vec2 u;varying float a;void main(){vec2 q=u*vec2(1.,1.7);q.y+=u.x*u.x*.7;float r=length(q);if(r>.42||a<.02)discard;gl_FragColor=vec4(mix(vec3(1.,.90,.56),vec3(1.,.56,.62),smoothstep(.10,.42,r)),a*.95);}`, 1, 6);

  return (t, { rain = 0, wind = 1.5, at = [0, 0], inside = 0, petal = 0, petalAt = [0, 1.6, 0] } = {}) => {
    for (const m of [out, street, splash, glass, petals]) m.material.uniforms.T.value = t;
    out.visible = splash.visible = !inside && rain > 0; street.visible = glass.visible = !!inside && rain > 0; petals.visible = petal > 0;
    out.material.uniforms.amt.value = rain; out.material.uniforms.wind.value = wind; out.material.uniforms.c.value.set(at[0], 5.4, at[1]);
    street.material.uniforms.amt.value = rain; street.material.uniforms.wind.value = wind * .6; glass.material.uniforms.amt.value = rain;
    splash.material.uniforms.amt.value = rain; splash.material.uniforms.c.value.set(at[0], 0, at[1]);
    petals.material.uniforms.amt.value = petal; petals.material.uniforms.c.value.set(...petalAt);
  };
}
