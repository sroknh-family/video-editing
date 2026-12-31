// Flat paper stick people. Each one is a drawing, redrawn every frame on a card in the 3D world.
import * as THREE from "three";

const CW = 1140, CH = 1560, INK = "#17131c";
const clamp = u => Math.min(1, Math.max(0, u));
const ease = u => { u = clamp(u); return u * u * (3 - 2 * u); };
const mix = (a, b, u) => a + (b - a) * u;
// notice = the moment they see the camera

export const dara = {
  skin: "#fff4e3", blinkAt: [1.1, 3.4, 5.3, 6.72, 8.9], look: 1,
  talk: t => t > 5.0 && t < 6.5,
  hair(c) {
    c.beginPath(); c.moveTo(-236, -20); c.bezierCurveTo(-285, -270, -110, -330, 20, -300);
    c.bezierCurveTo(190, -310, 275, -190, 238, -10); c.lineTo(205, -70); c.lineTo(170, -120);
    c.lineTo(110, -92); c.lineTo(60, -140); c.lineTo(-15, -98); c.lineTo(-75, -142); c.lineTo(-140, -88); c.lineTo(-196, -96); c.closePath();
    paint(c, "#252033");
    c.beginPath(); c.moveTo(0, -290); c.quadraticCurveTo(20, -370, 85, -372); c.quadraticCurveTo(62, -330, 72, -288); c.closePath(); paint(c, "#252033");
  },
  body(c) {
    // navy trousers, white student shirt, pen in the pocket
    c.beginPath(); c.moveTo(-122, -400); c.lineTo(122, -400); c.lineTo(136, -250); c.lineTo(22, -250); c.lineTo(0, -325); c.lineTo(-22, -250); c.lineTo(-136, -250); c.closePath(); paint(c, "#2f5bb0");
    c.beginPath(); c.moveTo(-95, -735); c.quadraticCurveTo(-165, -700, -152, -378); c.quadraticCurveTo(0, -352, 152, -378); c.quadraticCurveTo(165, -700, 95, -735); c.closePath(); paint(c, "#fbfdff");
    c.strokeStyle = "#b9c6de"; c.lineWidth = 7; line(c, 0, -700, 0, -372);
    c.fillStyle = INK; [-610, -530, -450].forEach(y => dot(c, 0, y, 8));
    c.beginPath(); c.moveTo(-70, -738); c.lineTo(0, -672); c.lineTo(70, -738); c.closePath(); paint(c, "#fbfdff", 9);
    c.beginPath(); c.rect(48, -600, 72, 82); paint(c, "#eef3ff", 8);
    c.strokeStyle = "#e8542f"; c.lineWidth = 13; line(c, 84, -635, 84, -570);
  },
  shoe: "#ef5a34",
};

export const mae = {
  skin: "#fff0dc", blinkAt: [.7, 2.6, 4.7, 6.78, 8.3], look: -1, lashes: true,
  talk: t => t > 2.2 && t < 5.0,
  hair(c) {
    c.beginPath(); c.ellipse(0, -318, 98, 84, 0, 0, 7); paint(c, "#382a3f");
    c.strokeStyle = "#ffcf4a"; c.lineWidth = 18; line(c, -128, -350, 130, -300); c.fillStyle = "#ff5a7d"; dot(c, 136, -298, 24);
    c.beginPath(); c.moveTo(-242, 40); c.bezierCurveTo(-300, -240, -140, -292, 0, -290); c.bezierCurveTo(140, -292, 300, -240, 242, 40);
    c.bezierCurveTo(222, -80, 130, -160, 0, -178); c.bezierCurveTo(-130, -160, -222, -80, -242, 40); c.closePath(); paint(c, "#382a3f");
  },
  body(c) {
    // purple sampot with a gold hem, pink flower blouse
    c.beginPath(); c.moveTo(-135, -440); c.lineTo(135, -440); c.lineTo(168, -175); c.quadraticCurveTo(0, -150, -168, -175); c.closePath(); paint(c, "#7a45c4");
    c.strokeStyle = "#ffcf4a"; c.lineWidth = 22; c.beginPath(); c.moveTo(-158, -212); c.quadraticCurveTo(0, -186, 158, -212); c.stroke();
    c.beginPath(); c.moveTo(-92, -735); c.quadraticCurveTo(-190, -690, -172, -412); c.quadraticCurveTo(0, -375, 172, -412); c.quadraticCurveTo(190, -690, 92, -735); c.closePath(); paint(c, "#f0569f");
    [[-92, -640], [30, -655], [110, -575], [-40, -560], [-115, -490], [35, -470], [118, -455]].forEach(([x, y]) => {
      c.fillStyle = "#fff"; for (let k = 0; k < 5; k++) dot(c, x + 17 * Math.cos(k * 1.257), y + 17 * Math.sin(k * 1.257), 12);
      c.fillStyle = "#ffcf4a"; dot(c, x, y, 9);
    });
  },
  shoe: "#27b0b8",
};

function paint(c, fill, w = 13) { c.fillStyle = fill; c.fill(); c.strokeStyle = INK; c.lineWidth = w; c.stroke(); }
function line(c, a, b, d, e) { c.beginPath(); c.moveTo(a, b); c.lineTo(d, e); c.stroke(); }
function dot(c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }

const EDGE = "#c98f73";       // thin warm edge, so black arms show at night
function limb(c, x, y, ex, ey, hx, hy) {
  [[EDGE, 36], [INK, 27]].forEach(([col, w]) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(ex, ey, hx, hy); c.stroke(); });
}
function hand(c, x, y, open, turn) {
  [[EDGE, 4.5], [INK, 0]].forEach(([col, e]) => {
    c.fillStyle = c.strokeStyle = col; dot(c, x, y, 28 + e); c.lineWidth = 17 + 2 * e;
    if (open) for (let k = -2; k <= 2; k++) { const a = turn - Math.PI / 2 + k * .42; line(c, x, y, x + 60 * Math.cos(a), y + 60 * Math.sin(a)); }
  });
}

function drawPerson(c, who, t, notice, talk) {
  const isMae = who === mae, k = t - notice, seen = ease(k / .22);
  const hop = k > .1 && k < .55 ? Math.sin((k - .1) / .45 * Math.PI) * 95 : 0;
  const land = k > .55 && k < .85 ? Math.sin((k - .55) / .3 * Math.PI) * .07 : 0;
  const crouch = k > -.02 && k < .12 ? Math.sin((k + .02) / .14 * Math.PI) * .05 : 0;
  const breathe = .012 * Math.sin(t * 3.1 + (isMae ? 1 : 0));
  const talking = talk(t), happy = ease((k - .5) / .25);
  const wave = ease((k - .5) / .3);

  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, CW, CH);
  c.lineCap = c.lineJoin = "round";
  const sy = 1 - land - crouch + breathe;
  c.setTransform(2 - sy, 0, 0, sy, CW / 2, CH - 34 - hop);

  // legs
  const kick = hop * .35;
  [-1, 1].forEach(s => {
    limb(c, s * 62, -270, s * (66 + kick * .5), -130, s * (70 + kick), -14);
    c.beginPath(); c.ellipse(s * (92 + kick), -14, 58, 27, 0, 0, 7); paint(c, who.shoe, 11);
  });

  const lean = (talking ? .02 * Math.sin(t * 7) : .012 * Math.sin(t * 2)) + (1 - seen) * who.look * .03;
  c.rotate(lean);

  // arms: [elbow x, elbow y, hand x, hand y]
  const outer = -who.look;                         // side away from the friend
  const w = Math.sin(k * 11 + (isMae ? 1.2 : 0));
  const up = [outer * 300, -640, outer * (330 + 55 * w), -1010 + 10 * w];
  const down = isMae ? [outer * 285, -560, outer * 205, -385] : [outer * 250, -560, outer * 215, -370];
  const near = -outer;
  const chat = talking ? [near * 270, -540, near * (285 + 25 * Math.sin(t * 9)), -690 + 65 * Math.sin(t * 6.5)] : [near * 245, -560, near * 205, -380];
  const hip = [near * 330, -560, near * 165, -430];
  const A = down.map((v, i) => mix(v, up[i], wave)), B = chat.map((v, i) => mix(v, hip[i], seen));

  limb(c, outer * 118, -668, ...A); hand(c, A[2], A[3], wave > .4, outer * .15 + .28 * w);
  who.body(c);
  limb(c, near * 118, -668, ...B); hand(c, B[2], B[3], talking, near * .5);

  // head
  c.save(); c.translate(0, -955);
  c.rotate(.035 * Math.sin(t * 2.3 + (isMae ? 2 : 0)) + (talking ? .03 * Math.sin(t * 8) : 0) + happy * .04 * w);
  const look = who.look * (1 - seen), fx = look * 52;
  [-1, 1].forEach(s => { c.beginPath(); c.ellipse(s * 238 - look * 12, 22, 38, 52, 0, 0, 7); paint(c, who.skin); });
  if (isMae) { c.fillStyle = "#ffcf4a"; [-1, 1].forEach(s => dot(c, s * 244 - look * 12, 86, 17)); }
  c.beginPath(); c.moveTo(0, -245); c.bezierCurveTo(215, -245, 262, -70, 244, 60); c.bezierCurveTo(225, 210, 110, 246, 0, 246); c.bezierCurveTo(-110, 246, -225, 210, -244, 60); c.bezierCurveTo(-262, -70, -215, -245, 0, -245); c.closePath(); paint(c, who.skin);

  c.fillStyle = "rgba(255,120,110,.42)"; [-1, 1].forEach(s => { c.beginPath(); c.ellipse(fx + s * 152, 96, 38, 24, 0, 0, 7); c.fill(); });
  const blink = who.blinkAt.some(b => t >= b && t < b + .1);
  const surprise = seen * (1 - happy), ry = 42 + 18 * surprise;
  [-1, 1].forEach(s => {
    const x = fx + s * 88;
    c.strokeStyle = INK;
    if (blink) { c.lineWidth = 14; line(c, x - 34, 14, x + 34, 14); }
    else if (happy > .5 && isMae) { c.lineWidth = 16; c.beginPath(); c.arc(x, 32, 38, Math.PI * 1.08, Math.PI * 1.92); c.stroke(); }
    else {
      c.beginPath(); c.ellipse(x, 10, 36 + 8 * surprise, ry, 0, 0, 7); paint(c, "#fff", 11);
      c.fillStyle = INK; dot(c, x + look * 13, 12, 17); c.fillStyle = "#fff"; dot(c, x + look * 13 + 6, 5, 6);
      if (who.lashes) { c.lineWidth = 9; [-.5, .1].forEach(a => line(c, x + s * (30 + a * 10), -18 - a * 14, x + s * (56 + a * 6), -34 - a * 26)); }
    }
    c.lineWidth = isMae ? 12 : 17;
    const by = -72 - 34 * surprise - 12 * happy;
    c.beginPath(); c.moveTo(x - 38, by + 8); c.quadraticCurveTo(x, by - 16, x + 38, by + 8); c.stroke();
  });
  c.lineWidth = 9; c.strokeStyle = INK; c.beginPath(); c.moveTo(fx * 1.35 - 9, 62); c.quadraticCurveTo(fx * 1.35 + who.look * 16, 78, fx * 1.35 - 4, 90); c.stroke();
  const m = [fx, 142];
  if (happy > .4) {
    c.beginPath(); c.moveTo(-82, m[1] - 18); c.quadraticCurveTo(0, m[1] + 4, 82, m[1] - 18); c.quadraticCurveTo(62, m[1] + 74, 0, m[1] + 74); c.quadraticCurveTo(-62, m[1] + 74, -82, m[1] - 18); c.closePath(); paint(c, "#7a1f33", 11);
    c.save(); c.clip(); c.fillStyle = "#ff7d86"; c.beginPath(); c.ellipse(0, m[1] + 74, 46, 30, 0, 0, 7); c.fill(); c.restore();
  } else if (surprise > .3) { c.beginPath(); c.ellipse(m[0], m[1] + 14, 27, 36, 0, 0, 7); paint(c, "#7a1f33", 11); }
  else if (talking) { c.beginPath(); c.ellipse(m[0], m[1], 42, 8 + 27 * Math.abs(Math.sin(t * 10.5) * Math.cos(t * 3.7)), 0, 0, 7); paint(c, "#7a1f33", 11); }
  else { c.lineWidth = 12; c.beginPath(); c.moveTo(m[0] - 48, m[1] - 6); c.quadraticCurveTo(m[0], m[1] + 32, m[0] + 48, m[1] - 6); c.stroke(); }
  who.hair(c);
  c.restore();
  return hop;
}

export function makePerson(scene, who, { x, y = 0, z, height = 2.6, notice = 1e9, talk = who.talk, tint = [.97, .94, .9] }) {
  const canvas = document.createElement("canvas"); canvas.width = CW; canvas.height = CH;
  const c = canvas.getContext("2d");
  const map = new THREE.CanvasTexture(canvas); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  const geo = new THREE.PlaneGeometry(height * CW / CH, height); geo.translate(0, height / 2 - .03, 0);
  // Slightly warm and below full white, so faces stay bright but do not glow
  const card = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ fog: false, map, color: new THREE.Color(...tint), transparent: true, alphaTest: .02, side: THREE.DoubleSide }));
  card.castShadow = true;
  card.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map, alphaTest: .5 });
  card.position.set(x, y, z); card.renderOrder = 5;
  scene.add(card);

  const s = document.createElement("canvas"); s.width = s.height = 128;
  const g = s.getContext("2d"), r = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  r.addColorStop(0, "rgba(15,5,30,.75)"); r.addColorStop(1, "rgba(15,5,30,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(1.25, .7), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(s), transparent: true, depthWrite: false }));
  blob.rotation.x = -Math.PI / 2; blob.position.set(x, y + .06, z + .02); blob.renderOrder = 4; scene.add(blob);

  return { update(t, camera) {
    const hop = drawPerson(c, who, t, notice, talk);
    map.needsUpdate = true;
    // The card turns to face the camera
    card.rotation.y = Math.atan2(camera.position.x - x, camera.position.z - z);
    const k = 1 - hop / 260; blob.scale.set(k, k, 1);
  } };
}
