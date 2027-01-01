// Living grass: thousands of small plants that move in the wind and let the low sun shine through. It grows where the map has a mark
// called grasszone_KIND_N (KIND = gold, reed or lawn, the size of the mark is the size of the field) and not inside the round marks grassfree_N.
// Far away fewer plants are drawn, so a normal computer can do it too. Grass between the camera and the people bends down (CUT).
import * as THREE from "three";
import { V, U, rng } from "./engine.js";
const { sin, cos, PI, max, min, floor } = Math, CELL = 12;
export const CUT = { a: { value: V(9e4, 0, 0) }, b: { value: V(9e4 + 1, 0, 0) }, r: { value: .8 } };
function plant(kind) {
  const R = rng(kind === "reed" ? 5 : 3), p = [], n = [], h = [], f = [], tri = (...q) => q.forEach(([x, y, z, t, k = 0]) => { p.push(x, y, z); n.push(x * .5, 1, z * .5); h.push(t); f.push(k); });
  const blade = (a, r0, H, out, w) => { const c = cos(a), s = sin(a), P = [0, .5, 1].map(u => [c * (r0 + out * u * u), H * (u - .18 * u * u * out), s * (r0 + out * u * u)]), W = [w, w * .72], L = (i, e) => [P[i][0] - s * e * W[i], P[i][1], P[i][2] + c * e * W[i], i / 2]; tri(L(0, -1), L(0, 1), L(1, 1)); tri(L(0, -1), L(1, 1), L(1, -1)); tri(L(1, -1), L(1, 1), [...P[2], 1]); };
  if (kind === "reed") {
    for (let i = 0; i < 9; i++) blade(i * 2.4, .03 + R(0, .08), R(.45, .85), R(.15, .38), .012);
    for (let i = 0; i < 4; i++) { const a = i * 1.7 + .4, o = R(.06, .24), H = R(.95, 1.3), x = cos(a), z = sin(a); blade(a, .02, H, o, .007); for (let q = 0; q < 26; q++) { const u = q / 25, y = H * (.74 + .36 * u), cx = x * o * (.8 + .6 * u), cz = z * o * (.8 + .6 * u), b = q * 2.4, l = .085 * (1 - .65 * u), X = cos(b), Z = sin(b); tri([cx - Z * .006, y, cz + X * .006, .9, 1], [cx + Z * .006, y, cz - X * .006, .9, 1], [cx + X * l, y + .07 + .03 * u, cz + Z * l, 1, 1]); } }
  } else for (let i = 0; i < 9; i++) blade(i * 2.4 + R(0, .5), .02 + R(0, .13), R(.30, .62), R(.08, .30), .013);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(n, 3)); g.setAttribute("tall", new THREE.Float32BufferAttribute(h, 1)); g.setAttribute("plume", new THREE.Float32BufferAttribute(f, 1)); return g;
}
function material() {
  const m = new THREE.MeshStandardMaterial({ roughness: .78, side: 2 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { T: U.T, sunV: U.sunV, sunC: U.sunC, cutA: CUT.a, cutB: CUT.b, cutR: CUT.r });
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute float tall,plume;varying float vT,vP;uniform float T,cutR;uniform vec3 cutA,cutB;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
vT=tall;vP=plume;vec3 at=(instanceMatrix*vec4(0.,0.,0.,1.)).xyz;float far=distance(at,cameraPosition);transformed.xz*=1.+min(far,80.)*.020;
float gust=sin(T*1.5+at.x*.30+at.z*.17)+.5*sin(T*3.1+at.x*.9-at.z*.6);transformed.x+=tall*tall*.065*gust;transformed.z+=tall*tall*.045*sin(T*1.9+at.z*.5);transformed.y-=tall*tall*.02*gust;
vec2 e=cutB.xz-cutA.xz;float k=clamp(dot(at.xz-cutA.xz,e)/max(.01,dot(e,e)),0.,1.);transformed.y*=mix(.34,1.,smoothstep(cutR*.7,cutR*1.9,distance(at.xz,cutA.xz+e*k)));`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vT,vP;uniform vec3 sunV,sunC;")
      .replace("#include <map_fragment>", "").replace("#include <color_fragment>", "#include <color_fragment>\ndiffuseColor.rgb=mix(diffuseColor.rgb*mix(vec3(.34,.42,.30),vec3(1.28,1.18,1.),vT),vec3(.95,.80,.56),vP);")
      .replace("#include <normal_fragment_begin>", "#include <normal_fragment_begin>\nnormal=normalize(vNormal);")
      .replace("#include <opaque_fragment>", "{float b=pow(clamp(dot(normalize(vViewPosition),-sunV),0.,1.),3.);outgoingLight+=diffuseColor.rgb*sunC*(b*1.5+.10)*(.15+.85*vT);}\n#include <opaque_fragment>");
  };
  m.customProgramCacheKey = () => "kit-grass1"; return m;
}
export function makeGrass(world, marks, light = false) {
  const zones = [], free = []; for (const [n, o] of marks) { const q = /^grass(zone|free)_(?:([a-z]+)_)?\d+$/.exec(n); if (!q) continue; const p = o.getWorldPosition(V()), s = o.getWorldScale(V()); (q[1] === "free" ? free : zones).push({ kind: q[2], x: p.x, y: p.y, z: p.z, w: s.x, d: s.z }); }
  if (!zones.length) return; const mat = material(), geo = { gold: plant("gold"), reed: plant("reed") }, cells = [], M = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = V(0, 1, 0), P = V(), K = V(), c = new THREE.Color();
  const wave = (x, z) => .5 + .25 * sin(x * .11 + sin(z * .07) * 2) + .25 * sin(z * .16 - x * .05), A = new THREE.Color("#b09a36"), B = new THREE.Color("#6f9634"), D = new THREE.Color("#d9b04a"), E = new THREE.Color("#4f8f2c");
  const near_ = (z, at) => Math.abs(at - 300) - 5;      // fields far from the country road need fewer plants
  zones.forEach((z, zi) => { const reed = z.kind === "reed", X0 = z.x - z.w / 2, Z0 = z.z - z.d / 2, nx = max(1, Math.round(z.w / CELL)), nz = max(1, Math.round(z.d / CELL)), cw = z.w / nx, cd = z.d / nz;
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
      const R = rng(1 + zi * 7919 + i * 131 + j * 17), x0 = X0 + i * cw, z0 = Z0 + j * cd, near = free.filter(f => f.x + f.w > x0 && f.x - f.w < x0 + cw && f.z + f.d > z0 && f.z - f.d < z0 + cd), n = Math.round(cw * cd * (reed ? 5 : z.kind === "lawn" ? 7 : near_(z, z0 + cd / 2) > 14 ? 6 : 13) * (light ? .45 : 1)), list = [];
      for (let k = 0; k < n; k++) { const x = x0 + R() * cw, y = z0 + R() * cd, r = R(), s = R(), v = R(); if (near.some(f => ((x - f.x) / f.w) ** 2 + ((y - f.z) / f.d) ** 2 < 1)) continue; list.push([x, y, r, s, v]); }
      if (!list.length) continue; const m = new THREE.InstancedMesh(geo[reed ? "reed" : "gold"], mat, list.length); m.layers.set(1); m.frustumCulled = true; m.receiveShadow = true; m.userData.grass = true;
      list.forEach(([x, y, r, s, v], k) => { const w = wave(x, y), h = (reed ? .85 + .5 * s : z.kind === "lawn" ? .34 + .34 * s * w : .7 + .75 * s * (.4 + w)); M.compose(P.set(x, z.y, y), Q.setFromAxisAngle(UP, r * 6.283), K.set(.9 + .5 * v, h, .9 + .5 * v)); m.setMatrixAt(k, M); (z.kind === "lawn" ? c.copy(E).lerp(B, w * .7 + .3 * v) : c.copy(B).lerp(A, min(1, w * 1.25)).lerp(D, v * v * .8)).multiplyScalar(.8 + .35 * s); m.setColorAt(k, c); });
      m.computeBoundingSphere(); m.boundingSphere.radius += 1; world.scene.add(m); cells.push({ m, n: list.length, x: x0 + cw / 2, z: z0 + cd / 2 });
    } });
  world.before.push(cam => { for (const q of cells) { const d = Math.hypot(q.x - cam.position.x, q.z - cam.position.z, cam.position.y * .7), f = d > (light ? 75 : 125) ? 0 : d < (light ? 12 : 18) ? 1 : max(.07, ((light ? 12 : 18) / d) ** 1.35); q.m.count = floor(q.n * f); q.m.visible = q.m.count > 0; } });
}
