/* The Pig That Was Hanged for Murder (France, 1386): shots, extra sets, sound.
   Injected into engine/beyond-engine.html by tools/build_page.py. Every engine function and constant is in scope
   (see engine/ASSETS.md). Shot 01 is the APPROVED shot: it replays applyPose/applyCine unchanged. Do not edit it. */
const PROJECT = {
  slug: 'pig-hanged-for-murder-1386',
  title: 'The Pig That Was Hanged for Murder (France, 1386)',
  note: 'The full Short: 8 shots, 59.5 s. Shot 01 is the approved shot. Drag to orbit, scroll to zoom, space to pause.',
  xf: 0.5,
};
// tin: transition INTO this shot (fade | fadeblack | any ffmpeg xfade name). freeCam: skip the street camera clamp in free orbit.
const SHOTS = [
  { id: '01', dur: 8.0, name: 'The sow of Falaise' },
  { id: '02', dur: 7.5, name: 'The cradle', tin: 'fade' },
  { id: '03', dur: 6.0, name: 'Held for trial', tin: 'fade' },
  { id: '04', dur: 9.0, name: 'The sentence', tin: 'fadeblack' },
  { id: '05', dur: 7.0, name: "In a man's clothes", tin: 'fade' },
  { id: '06', dur: 9.5, name: 'The gallows', tin: 'fadeblack' },
  { id: '07', dur: 6.5, name: 'The fresco', tin: 'fade', freeCam: true },
  { id: '08', dur: 6.0, name: 'The eye', tin: 'fadeblack' },
];
let JACKET = null;

// the lost Holy Trinity wall painting, reimagined: earth pigments on lime plaster, partly lost under later whitewash
const frescoTex = () => canvasTex(2048, 1280, (g, w, h) => {
  g.fillStyle = '#cdb994'; g.fillRect(0, 0, w, h);
  blotches(g, w, h, 260, 'rgba(150,110,70,A)', 40, 260, 0.03, 0.09);
  // faded azurite sky band, ochre ground
  g.fillStyle = 'rgba(92,110,120,0.55)'; g.fillRect(90, 90, w - 180, 520);
  g.fillStyle = 'rgba(176,132,70,0.55)'; g.fillRect(90, 880, w - 180, h - 970);
  // town on the left: gabled houses, red-ochre roofs
  for (let i = 0; i < 4; i++) {
    const x = 140 + i * 150, by = 880, hh = 260 + (i % 2) * 70, ww = 130;
    g.fillStyle = 'rgba(210,190,150,0.9)'; g.fillRect(x, by - hh, ww, hh);
    g.strokeStyle = 'rgba(70,45,28,0.85)'; g.lineWidth = 7; g.strokeRect(x, by - hh, ww, hh);
    g.fillStyle = 'rgba(140,52,32,0.9)'; g.beginPath(); g.moveTo(x - 14, by - hh); g.lineTo(x + ww / 2, by - hh - 95); g.lineTo(x + ww + 14, by - hh); g.fill();
    g.fillStyle = 'rgba(50,34,22,0.85)'; g.fillRect(x + 45, by - 110, 40, 110); g.fillRect(x + 30, by - hh + 50, 26, 34); g.fillRect(x + 76, by - hh + 50, 26, 34);
  }
  // gallows
  g.fillStyle = 'rgba(78,50,28,0.95)'; g.fillRect(980, 300, 34, 600); g.fillRect(1400, 300, 34, 600); g.fillRect(960, 285, 494, 36);
  g.save(); g.translate(1014, 321); g.rotate(-0.78); g.fillRect(0, -10, 120, 20); g.restore();
  g.save(); g.translate(1400, 321); g.rotate(-2.36); g.fillRect(0, -10, 120, 20); g.restore();
  g.strokeStyle = 'rgba(60,40,22,0.9)'; g.lineWidth = 6; g.beginPath(); g.moveTo(1205, 321); g.lineTo(1205, 470); g.stroke();
  // the sow, dressed in a red jacket, hanging
  g.save(); g.translate(1205, 600); g.rotate(0.06);
  g.fillStyle = 'rgba(190,140,120,0.95)'; g.beginPath(); g.ellipse(0, 0, 70, 125, 0, 0, 7); g.fill();
  g.fillStyle = 'rgba(150,40,28,0.95)'; g.beginPath(); g.ellipse(0, 10, 74, 92, 0, 0, 7); g.fill();
  g.fillStyle = 'rgba(190,140,120,0.95)'; g.beginPath(); g.ellipse(0, -140, 46, 52, 0, 0, 7); g.fill();
  g.beginPath(); g.ellipse(0, -190, 20, 14, 0, 0, 7); g.fill();
  g.beginPath(); g.moveTo(-34, -168); g.lineTo(-52, -205); g.lineTo(-18, -180); g.fill(); g.beginPath(); g.moveTo(34, -168); g.lineTo(52, -205); g.lineTo(18, -180); g.fill();
  g.fillStyle = 'rgba(60,40,30,0.9)'; for (const s of [-1, 1]) { g.fillRect(s * 30 - 9, 100, 18, 95); g.fillRect(s * 60 - 9, -40, 18, 80); }
  g.strokeStyle = 'rgba(60,40,22,0.9)'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, -130); g.lineTo(0, -40 - 90 - 0); g.stroke();
  g.restore();
  // hangman on a ladder
  g.strokeStyle = 'rgba(78,50,28,0.95)'; g.lineWidth = 9; g.beginPath(); g.moveTo(1520, 900); g.lineTo(1440, 330); g.moveTo(1580, 900); g.lineTo(1500, 330); g.stroke();
  g.lineWidth = 6; for (let k = 0; k < 9; k++) { const y = 860 - k * 62; g.beginPath(); g.moveTo(1520 - (900 - y) * 0.14, y); g.lineTo(1580 - (900 - y) * 0.14, y); g.stroke(); }
  // crowd: robed figures with hoods
  const fig = (x, y, s, col, hood) => {
    g.fillStyle = col; g.beginPath(); g.moveTo(x - 40 * s, y); g.lineTo(x - 26 * s, y - 190 * s); g.lineTo(x + 26 * s, y - 190 * s); g.lineTo(x + 40 * s, y); g.fill();
    g.fillStyle = 'rgba(214,170,140,0.95)'; g.beginPath(); g.arc(x, y - 215 * s, 24 * s, 0, 7); g.fill();
    g.fillStyle = hood; g.beginPath(); g.arc(x, y - 222 * s, 27 * s, Math.PI, 0); g.fill(); g.fillRect(x - 27 * s, y - 222 * s, 54 * s, 12 * s);
  };
  const cols = ['rgba(120,44,30,0.9)', 'rgba(70,82,60,0.9)', 'rgba(60,70,92,0.9)', 'rgba(140,100,50,0.9)', 'rgba(96,60,40,0.9)'];
  for (let i = 0; i < 7; i++) fig(760 + i * 70 + (i % 2) * 20, 1010 + (i % 3) * 22, 0.95 + (i % 2) * 0.1, cols[i % 5], cols[(i + 2) % 5]);
  for (let i = 0; i < 5; i++) fig(1650 + i * 60, 1000 + (i % 2) * 30, 0.9, cols[(i + 1) % 5], cols[(i + 3) % 5]);
  // inscription band (illegible), red-ochre double border
  scriptLines(g, 160, 170, w - 160, 200, 40, 28, 'rgba(60,30,20,0.7)');
  g.strokeStyle = 'rgba(140,50,30,0.85)'; g.lineWidth = 26; g.strokeRect(60, 60, w - 120, h - 120);
  g.strokeStyle = 'rgba(60,40,30,0.7)'; g.lineWidth = 8; g.strokeRect(100, 100, w - 200, h - 200);
  // age: losses to bare plaster, a veil of later whitewash over the right side, cracks
  blotches(g, w, h, 70, 'rgba(212,196,165,A)', 15, 90, 0.5, 0.9);
  const wh = g.createLinearGradient(w * 0.62, 0, w, 0); wh.addColorStop(0, 'rgba(232,228,215,0)'); wh.addColorStop(0.35, 'rgba(232,228,215,0.55)'); wh.addColorStop(1, 'rgba(232,228,215,0.9)');
  g.fillStyle = wh; g.fillRect(0, 0, w, h);
  blotches(g, w, h, 60, 'rgba(236,232,220,A)', 40, 200, 0.2, 0.6);
  g.strokeStyle = 'rgba(70,55,40,0.55)';
  for (let i = 0; i < 26; i++) { let x = wr() * w, y = wr() * h; g.lineWidth = wrr(1, 3); g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 18; k++) { x += wrr(-26, 26); y += wrr(6, 30); g.lineTo(x, y); } g.stroke(); }
  blotches(g, w, h, 120, 'rgba(80,60,40,A)', 20, 140, 0.03, 0.08);
  g.fillStyle = 'rgba(205,190,160,0.2)'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 60000; i++) { g.fillStyle = wr() < 0.5 ? 'rgba(90,70,50,0.10)' : 'rgba(240,230,210,0.12)'; g.fillRect(wr() * w, wr() * h, 2, 2); }
});

/* ---------- build every extra set once ---------- */
async function buildShort() {
  const qYaw = a => qAx(YAX, a);
  const alongYaw = Math.PI - PHI;          // local +x points down the street (SB)

  // shot 02: an overturned cradle by the house wall, its blanket spilled into the mud
  {
    const s = -4.3, t = cen(s) - hwid(s) + 0.95, gy = gAt(s, t), B = bucketSet();
    const M = new THREE.Matrix4().compose(toW(s, t, gy + 0.215), qYaw(alongYaw).multiply(qAx(XAX, Math.PI / 2 - 0.08)), ONE);
    const oc = [1e4, gy];
    const P = (b, geo, pos, q, sc, o) => { _m.compose(pos, q || IDQ, sc || ONE); b.add(geo, M.clone().multiply(_m), null, { sd: wr(), oc, ...o }); };
    P(B.plank, UB, new V(0, 0.012, 0), null, new V(0.8, 0.024, 0.36));
    for (const z of [-0.18, 0.18]) P(B.plank, UB, new V(0, 0.15, z), null, new V(0.8, 0.27, 0.024));
    for (const x of [-0.4, 0.4]) P(B.plank, UB, new V(x, 0.17, 0), null, new V(0.026, 0.34, 0.4));
    P(B.plank, UB, new V(-0.36, 0.33, 0), null, new V(0.1, 0.022, 0.4));
    for (const x of [-0.27, 0.27]) P(B.timber, new THREE.TorusGeometry(0.34, 0.018, 6, 18, 1.15), new V(x, 0.28, 0), qAx(YAX, Math.PI / 2).multiply(qAx(ZAX, -Math.PI / 2 - 0.575)), new V(1, 1, 1.6));
    // blanket and a little straw tick
    const pb = toW(s, t + 0.42, gy + 0.004);
    put(B.cloth, new THREE.BoxGeometry(1, 1, 1, 6, 1, 6), pb, qYaw(alongYaw + 0.4), new V(0.46, 0.012, 0.36), { raw: new V(0.42, 0.39, 0.33), sd: 0.2, oc });
    put(B.cloth, new THREE.SphereGeometry(1, 16, 8), toW(s + 0.12, t + 0.2, gy + 0.03), qYaw(alongYaw - 0.3), new V(0.22, 0.04, 0.16), { raw: new V(0.36, 0.33, 0.27), sd: 0.6, oc });
    for (let i = 0; i < 40; i++) { const a = toW(s + wrr(-0.3, 0.3), t + wrr(0.0, 0.55), gy + 0.004), d = new V(wrr(-1, 1), wrr(0, 0.15), wrr(-1, 1)).normalize(); strand(B, a, a.clone().addScaledVector(d, wrr(0.05, 0.13)), wr(), gy); }
    setFromBuckets(B, 1);
    const tg0 = toW(s + 0.05, t + 0.15, gy + 0.16), tg1 = toW(s, t + 0.1, gy + 0.17);
    SH[1] = { p0: toW(s - 1.55, t + 1.35, gy + 0.38), p1: toW(s - 0.9, t + 0.9, gy + 0.3), t0: tg0, t1: tg1 };
  }

  // shot 03: the sow seen through a stake palisade (her custody)
  {
    const B = bucketSet();
    const P0 = new V(1.9, 0.42, -1.25), TG = new V(0.42, 0.44, 0.0);
    const dir = TG.clone().sub(P0).setY(0).normalize(), perp = new V(-dir.z, 0, dir.x);
    const F = P0.clone().addScaledVector(dir, 0.62);
    for (let k = -7; k <= 7; k++) {
      const c = F.clone().addScaledVector(perp, k * 0.125 + wrr(-0.015, 0.015)), gy = wAt(c.x, c.z), hgt = wrr(1.15, 1.45), r = wrr(0.03, 0.042);
      const q = qAx(perp, wrr(-0.04, 0.04)).multiply(qAx(dir, wrr(-0.03, 0.03)));
      put(B.bark, new THREE.CylinderGeometry(r * 0.8, r, hgt, 9, 3), c.clone().setY(gy + hgt / 2 - 0.05), q, ONE, { sd: wr(), oc: [1e4, gy], ax: YAX });
    }
    for (const h of [0.32, 0.92]) {
      const c = F.clone().addScaledVector(dir, 0.06), gy = wAt(c.x, c.z);
      put(B.bark, new THREE.CylinderGeometry(0.028, 0.03, 1.9, 9, 3), c.setY(gy + h), new THREE.Quaternion().setFromUnitVectors(YAX, perp).multiply(qAx(YAX, wr() * 6)), ONE, { sd: wr(), oc: [1e4, gy], ax: YAX });
    }
    setFromBuckets(B, 2);
    SH[2] = { p0: P0, p1: P0.clone().addScaledVector(perp, 0.32).add(new V(0, -0.02, 0)), t0: TG, t1: TG.clone().add(new V(0.02, 0.01, 0)) };
  }

  // shot 04: the written sentence on a table, by candlelight
  {
    const s = 1.0, t = cen(s) + hwid(s) - 0.95, gy = gAt(s, t), B = bucketSet(), oc = [1e4, gy];
    const q = qYaw(alongYaw), top = gy + 0.76, C = toW(s, t, 0);
    const L = (u, h, v) => toW(s + u, t + v, h);
    put(B.plank, UB, L(0, top - 0.025, 0), q, new V(1.1, 0.05, 0.62), { sd: 0.3, oc });
    for (const [u, v] of [[-0.48, -0.25], [0.48, -0.25], [-0.48, 0.25], [0.48, 0.25]]) put(B.timber, UB, L(u, gy + (top - 0.05 - gy) / 2, v), q, new V(0.06, top - 0.05 - gy, 0.06), { sd: wr(), oc });
    put(B.timber, UB, L(0, gy + 0.18, -0.25), q, new V(0.96, 0.05, 0.04), { sd: wr(), oc }); put(B.timber, UB, L(0, gy + 0.18, 0.25), q, new V(0.96, 0.05, 0.04), { sd: wr(), oc });
    put(B.dark, new THREE.CylinderGeometry(0.028, 0.034, 0.05, 16), L(0.27, top + 0.025, 0.12), null, ONE, { sd: 0.1, oc: [1e4, top] });
    put(B.dark, new THREE.CylinderGeometry(0.012, 0.012, 0.012, 12), L(0.27, top + 0.054, 0.12), null, ONE, { sd: 0.1, oc: [1e4, top] });
    put(B.iron, new THREE.CylinderGeometry(0.05, 0.055, 0.012, 18), L(-0.32, top + 0.006, 0.16), null, ONE, { sd: 0.2, oc: [1e4, top] });
    const fl = candle(B, L(-0.32, top + 0.012, 0.16), 0.13, top);
    // quill: shaft + vane
    const qa = L(0.18, top + 0.06, 0.05), qb = L(0.33, top + 0.13, 0.15), qd = qb.clone().sub(qa); const ql = qd.length(); qd.normalize();
    put(B.plaster, new THREE.CylinderGeometry(0.0022, 0.0028, ql, 6), qa.clone().addScaledVector(qd, ql / 2), new THREE.Quaternion().setFromUnitVectors(YAX, qd), ONE, { sd: 0.5, oc: [1e4, top] });
    put(B.cloth, new THREE.SphereGeometry(1, 12, 8), qa.clone().addScaledVector(qd, ql * 0.72), new THREE.Quaternion().setFromUnitVectors(YAX, qd).multiply(qAx(YAX, 0.6)), new V(0.016, ql * 0.36, 0.0015), { raw: new V(0.55, 0.53, 0.48), sd: 0.4, oc: [1e4, top] });
    const g = setFromBuckets(B, 3);
    g.add(fl);
    const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.394, 12, 12), new THREE.MeshStandardMaterial({ map: parchmentTex(), roughness: 0.82, envMapIntensity: 0.4 }));
    { const pa = pm.geometry.attributes.position; for (let i = 0; i < pa.count; i++) { const x = pa.getX(i), y = pa.getY(i); pa.setZ(i, 0.012 * ((Math.abs(x) / 0.15) ** 4 + 0.6 * (Math.abs(y) / 0.197) ** 6)); } pm.geometry.computeVertexNormals(); }
    pm.rotation.order = 'YXZ'; pm.rotation.set(-Math.PI / 2, -PHI + 0.12, 0); pm.position.copy(L(-0.02, top + 0.002, 0.02)); pm.receiveShadow = true; g.add(pm);
    const lamp = new THREE.PointLight(0xffa451, 0.16, 4, 2); lamp.position.copy(fl.position).add(new V(0, 0.01, 0)); g.add(lamp);
    const sd = SLT.clone().multiplyScalar(-1);
    SH[3] = { p0: L(0.05, top + 0.52, -0.62), p1: L(0.02, top + 0.4, -0.42), t0: L(0.0, top + 0.01, 0.02), t1: L(-0.02, top, 0.03), flame: fl, lamp, sun: 0.55 };
  }

  // shot 05: the sow in a man's clothes
  JACKET = buildJacket();
  SH[4] = { p0: new V(2.55, 0.46, 1.05), p1: new V(2.2, 0.5, -0.1), t0: new V(0.15, 0.44, 0.02), t1: new V(0.12, 0.45, 0) };

  // shot 06: the gallows in the square, a crowd before it
  {
    const s = 16.5, t = cen(s), gy = gAt(s, t), B = bucketSet(), oc = [1e4, gy];
    const q = qYaw(alongYaw);
    const L = (u, h, v) => toW(s + u, t + v, gy + h);
    for (const v of [-1.15, 1.15]) put(B.timber, UB, L(0, 1.62, v), q, new V(0.2, 3.4, 0.2), { sd: wr(), oc });
    put(B.timber, UB, L(0, 3.25, 0), q, new V(0.2, 0.22, 2.75), { sd: wr(), oc });
    for (const sg of [-1, 1]) put(B.timber, UB, L(0, 2.9, sg * 0.86), q.clone().multiply(qAx(XAX, sg * 0.78)), new V(0.13, 0.75, 0.13), { sd: wr(), oc });
    for (const v of [-1.15, 1.15]) put(B.stone, UB, L(0, 0.08, v), q, new V(0.5, 0.2, 0.5), { sd: wr(), oc });
    // ladder against the beam
    const la = L(0.95, 0.0, -0.4), lb = L(0.12, 3.1, -0.4), ld = lb.clone().sub(la), ll = ld.length(); ld.normalize();
    for (const dv of [-0.22, 0.22]) { const o = SLT.clone().multiplyScalar(dv); put(B.timber, new THREE.CylinderGeometry(0.035, 0.04, ll, 8), la.clone().add(o).addScaledVector(ld, ll / 2), new THREE.Quaternion().setFromUnitVectors(YAX, ld), ONE, { sd: wr(), oc, ax: YAX }); }
    for (let k = 1; k < 10; k++) put(B.timber, new THREE.CylinderGeometry(0.018, 0.018, 0.44, 6), la.clone().addScaledVector(ld, k * ll / 10), new THREE.Quaternion().setFromUnitVectors(YAX, SLT), ONE, { sd: wr(), oc, ax: YAX });
    // crowd, still, all facing the gallows
    const who = [['m', COL.russet, COL.brown, COL.green], ['f', COL.blue], ['m', COL.grey, COL.dark, COL.russet], ['m', COL.brown, COL.grey, COL.ochre || COL.brown], ['f', COL.madder], ['m', COL.green, COL.brown, COL.grey], ['f', COL.brown], ['m', COL.dark, COL.grey, COL.madder], ['m', COL.grey, COL.brown, COL.blue], ['f', COL.grey]];
    const spots = [[13.4, -0.9], [13.6, 0.35], [13.9, 1.4], [14.3, -1.6], [14.5, -0.2], [14.8, 0.9], [15.1, -1.1], [15.0, 2.0], [15.4, 0.4], [13.8, 2.5]];
    spots.forEach(([ss, dt], i) => { const w = who[i]; person(B, ss, cen(ss) + dt, alongYaw + wrr(-0.25, 0.25), w[0] === 'm' ? { sex: 'm', body: w[1], hose: w[2], hood: w[3] } : { sex: 'f', body: w[1] }); });
    const g = setFromBuckets(B, 5);
    // the empty noose, swaying slightly from the beam
    const rope = new THREE.Group(); rope.position.copy(L(0, 3.13, 0.25)); g.add(rope);
    const rb = bucketSet();
    put(rb.cloth, new THREE.CylinderGeometry(0.011, 0.011, 1.05, 6, 6), new V(0, -0.52, 0), null, ONE, { raw: new V(0.21, 0.17, 0.11), sd: 0.3, oc: [1e4, -100] });
    put(rb.cloth, new THREE.TorusGeometry(0.12, 0.013, 6, 20), new V(0, -1.17, 0), qYaw(alongYaw + 0.4), ONE, { raw: new V(0.21, 0.17, 0.11), sd: 0.5, oc: [1e4, -100] });
    put(rb.cloth, new THREE.CylinderGeometry(0.02, 0.02, 0.1, 8), new V(0, -1.03, 0), null, ONE, { raw: new V(0.19, 0.15, 0.1), sd: 0.6, oc: [1e4, -100] });
    for (const k of Object.keys(rb)) { const m = rb[k].mesh(smat(k)); m.castShadow = true; rope.add(m); }
    const gs = 7.0, gt = cen(gs) + 0.35, g0 = gAt(gs, gt);
    SH[5] = { p0: toW(gs, gt, g0 + 1.45), p1: toW(gs + 1.2, gt - 0.1, g0 + 1.9), t0: L(0, 2.2, 0.15), t1: L(0, 2.55, 0.1), rope, sun: 2.8 };
  }

  // shot 07: the wall painting in Holy Trinity, by candlelight (a set built well away from the street)
  {
    const O = new V(40, 120, 40), B = bucketSet(), oc = [1e4, O.y];
    const q = qYaw(0);
    put(B.stone, UB, O.clone().add(new V(0, 2.0, -0.2)), q, new V(6, 4.6, 0.4), { sd: 0.2, oc });
    put(B.plaster, UB, O.clone().add(new V(0, 2.05, 0.004)), q, new V(3.7, 2.55, 0.01), { sd: 0.4, oc });
    put(B.stone, UB, O.clone().add(new V(0, -0.1, 1.5)), q, new V(6, 0.2, 3.4), { sd: 0.5, oc });
    put(B.stone, new THREE.CylinderGeometry(0.32, 0.34, 4.4, 24, 6), O.clone().add(new V(-2.35, 2.1, 0.75)), null, ONE, { sd: 0.6, oc, ax: YAX });
    put(B.iron, new THREE.CylinderGeometry(0.02, 0.03, 1.05, 8), O.clone().add(new V(-1.25, 0.52, 0.85)), null, ONE, { sd: 0.3, oc });
    put(B.iron, new THREE.CylinderGeometry(0.22, 0.2, 0.025, 20), O.clone().add(new V(-1.25, 1.05, 0.85)), null, ONE, { sd: 0.3, oc });
    const fl = [];
    for (const [dx, dz, hh] of [[-0.12, 0.0, 0.2], [0.06, 0.1, 0.15], [0.1, -0.08, 0.24]]) fl.push(candle(B, O.clone().add(new V(-1.25 + dx, 1.063, 0.85 + dz)), hh, O.y + 1.06));
    const g = setFromBuckets(B, 6, false);
    fl.forEach(f => g.add(f));
    const fresco = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 2.25), new THREE.MeshStandardMaterial({ map: frescoTex(), roughness: 0.92, envMapIntensity: 0.25 }));
    fresco.position.copy(O).add(new V(0, 2.05, 0.012)); g.add(fresco);
    const lamp = new THREE.PointLight(0xffc58a, 1.9, 9, 2); lamp.position.copy(O).add(new V(-1.2, 1.35, 0.95)); g.add(lamp);
    const fill = new THREE.PointLight(0x8fa3c0, 0.7, 12, 2); fill.position.copy(O).add(new V(2.2, 3.4, 3.2)); g.add(fill);
    SH[6] = { p0: O.clone().add(new V(1.2, 1.8, 3.3)), p1: O.clone().add(new V(0.4, 1.95, 2.35)), t0: O.clone().add(new V(0.6, 2.0, 0)), t1: O.clone().add(new V(0.25, 2.12, 0)), flames: fl, lamp, sun: 0.0 };
  }
  SH[7] = {};
}

/* ---------- per-shot state and camera ---------- */
const PIG_SHOTS = [0, 2, 4, 7];
function applyShot(i, tau, gt, cam) {
  pig.visible = PIG_SHOTS.includes(i);
  for (const g of SETS) g.visible = g.userData.shot === i;
  if (JACKET) JACKET.visible = i === 4; U.uJacket.value = i === 4 ? 1 : 0;
  const d = SH[i] || {};
  sun.intensity = d.sun ?? 2.8;
  if (i === 0) applyPose(tau);
  else if (i === 2) applyPose(tau + 1.0);
  else if (i === 4) applyPose(tau + 8.5);
  else if (i === 7) applyPose(tau + 9.0);
  DRIFT_FOG.near = gt; if (SKY_U) SKY_U.uTime.value = gt;
  const flick = (k) => 1 + 0.08 * Math.sin(gt * 17.3 + k) + 0.05 * Math.sin(gt * 29.1 + 2 * k) + 0.04 * Math.sin(gt * 7.7 + 3 * k);
  if (d.flame) { const f = flick(0); d.flame.scale.set(0.0055, 0.017 * f, 0.0055); d.lamp.intensity = 0.16 * (0.85 + 0.15 * f); }
  if (d.flames) { d.flames.forEach((fl, k) => fl.scale.set(0.0055, 0.017 * flick(k * 1.7), 0.0055)); d.lamp.intensity = 1.9 * (0.88 + 0.12 * flick(0.4)); }
  if (d.rope) d.rope.rotation.set(0.025 * Math.sin(gt * 0.9), 0, 0.018 * Math.sin(gt * 0.7 + 1));
  if (!cam) return;
  if (i === 0) { applyCine(tau); FOCUS.d = camera.position.distanceTo(camTgt); return; }
  if (i === 7) {
    const e = eyeWorld(), u = ease(clamp(tau / shotLen(i), 0, 1));
    const dir = new V(0.78, 0.06, 0.62).normalize(), dist = lerp(0.56, 0.42, u);
    camTgt.copy(e).add(new V(0.05, -0.012, 0.0));
    camera.position.copy(e).addScaledVector(dir, dist);
    camera.position.y += 0.0015 * hand(tau, 1.1, 2.1, 0.4);
    camera.lookAt(camTgt); camera.rotateY(0.0009 * hand(tau, 0.83, 1.2, 2.6)); camera.rotateX(0.0008 * hand(tau, 1.07, 0.5, 1.1));
    FOCUS.d = camera.position.distanceTo(e);
    return;
  }
  camMove(i, tau, d, i === 3 || i === 6 ? 0.6 : 1);
}

/* ---------- sound: music, ambience and effects (cues on the shot clock) ---------- */
async function renderAudioBed() {
  const K = audioKit(TOTAL + 0.6, 1386), st = i => SHOTS[i].start;
  // music: low string-like pad in D minor, one chord per shot, crossfading; a sub drone under all of it
  const music = K.bus(0.55, 0.45);
  const chords = [[38, 50, 53, 57], [46, 50, 53, 58], [43, 50, 55, 58], [45, 52, 57, 61], [41, 50, 53, 57], [46, 50, 53, 58], [43, 50, 55, 58], [38, 50, 53, 57]];
  chords.forEach((ch, i) => K.pad(music, Math.max(0, st(i) - 0.8), i < 7 ? st(i + 1) + 0.8 : TOTAL + 0.4, ch, i >= 3 && i <= 5 ? 900 : 650));
  K.drone(music, 26, 0.16, 0, TOTAL);
  // low hits; a slow heartbeat that quickens from the sentence to the gallows, and under the eye
  const fx = K.bus(0.9, 0.35);
  K.boom(fx, 0.05, 1); K.boom(fx, st(5), 1.1); K.boom(fx, TOTAL - 1.3, 1.2);
  for (let t = st(3) + 0.4; t < st(6) - 0.3; t += 1.15 - 0.15 * (t - st(3)) / (st(6) - st(3))) K.beat(fx, t, 0.35 + 0.5 * (t - st(3)) / (st(6) - st(3)));
  for (const t of [st(7) + 0.6, st(7) + 2.1, st(7) + 3.9]) K.beat(fx, t, 0.45);
  // church bell tolling over the execution, once inside the church
  const bells = K.bus(0.8, 0.9);
  K.bell(bells, st(5) + 0.3, 196, 1); K.bell(bells, st(5) + 4.3, 196, 0.85); K.bell(bells, st(5) + 8.3, 196, 0.7); K.bell(bells, st(6) + 0.2, 196, 0.45);
  // wind, quieter in the two interiors
  const amb = K.bus(1.0, 0.1);
  K.wind(amb, TOTAL, t => (t > st(3) - 0.2 && t < st(4) - 0.3) || (t > st(6) - 0.2 && t < st(7) - 0.3));
  // the sow
  for (const t of [1.3, 6.4]) K.grunt(fx, t, 0.8); for (const t of [2.55, 2.85, 3.3, 3.55, 4.1]) K.sniff(fx, t);
  K.grunt(fx, st(2) + 1.6, 0.7); K.grunt(fx, st(2) + 4.1, 0.55, 0.45); K.grunt(fx, st(4) + 2.4, 0.6); K.sniff(fx, st(7) + 1.2, 0.6); K.grunt(fx, st(7) + 2.8, 0.4, 0.5);
  // creaks (cradle, palisade, rope), the quill, a knock as the sentence is read, cloth, the crowd
  K.creak(fx, st(1) + 1.0, 26, 0.9, 0.8); K.creak(fx, st(1) + 4.6, 22, 0.7, 0.5); K.creak(fx, st(2) + 0.5, 30, 0.6, 0.6);
  for (let t = st(5) + 1.6; t < st(6) - 0.5; t += 2.3) K.creak(fx, t, 18 + K.rnd() * 6, 0.8, 0.45);
  K.quill(fx, st(3) + 1.2, st(3) + 5.0);
  K.knock(fx, st(3) + 2.25); K.knock(fx, st(3) + 2.55);
  K.rustle(fx, st(4) + 0.15); K.rustle(fx, st(4) + 0.9);
  const crowd = K.bus(0.9, 0.3); K.crowd(crowd, st(5) - 0.5, st(6) + 0.6);
  return K.render();
}
