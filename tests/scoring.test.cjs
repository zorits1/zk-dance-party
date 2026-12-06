/* Pontozási regresszió (audit 2026-12-05): hiányos / null / NaN ízületi minta NEM adhat NaN pontszámot; a meglévő helyes viselkedés marad.
   Az index.html scoreBeat / stillGuard / rangeOf / scoreFree függvényeit tölti be – külső csomag nélkül:  node tests/scoring.test.cjs */
const fs = require('fs'), assert = require('assert');
const src = fs.readFileSync(__dirname + '/../index.html', 'utf8');
const cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); assert(i >= 0 && j > i, 'nem található: ' + a); return src.slice(i, j) };
const code = [
  cut('const angDiff=', '\n'), cut('const W8=', '\n'), cut('function scoreBeat(', '/* PONTOZÁS VÉGE */')].join('\n') + '\nreturn{scoreBeat,scoreFree,stillGuard,W8,freeRate}';
const K = ['lean', 'rU', 'rF', 'lU', 'lF', 'rT', 'lT', 'rS', 'lS'];
const pose = t => Object.fromEntries(K.map((k, i) => [k, 30 * Math.sin(t * 3 + i)]));
const env = new Function('poseAt', 'mirrorPose', code)((ch, t) => pose(t), p => ({ ...p }));
const ch = { bd: .5, t0: 0, segs: [] };
const mk = (f, T = 6, dt = .0625) => { const a = []; for (let t = 0; t <= T; t += dt) a.push({ t, f: f(t) }); return a };
const j = { t: 4, span: 2, si: 0, free: false };
const ok = (name, fn) => { try { fn(); console.log('✔', name) } catch (e) { console.error('✘', name, '-', e.message); process.exitCode = 1 } };
const fin = b => b == null || Number.isFinite(b.E);
ok('referenciamozgás követése: kis hiba', () => { const b = env.scoreBeat(ch, j, mk(pose)); assert(b && b.E < 16, 'E=' + (b && b.E)) });
ok('rossz mozgás rosszabb', () => { const g = env.scoreBeat(ch, j, mk(pose)), b = env.scoreBeat(ch, j, mk(t => pose(t + 1.7))); assert(b && b.E > g.E) });
ok('240 ms késés felismerése', () => { const b = env.scoreBeat(ch, j, mk(t => pose(t - .24))); assert(b && Math.abs(b.L - .24) <= .09, 'L=' + (b && b.L)) });
ok('mozdulatlan játékos kiszűrve (99)', () => { const b = env.scoreBeat(ch, { ...j, t: 5 }, mk(() => pose(0))); assert(!b || b.E >= 26) });
ok('üres mozgásadat', () => { assert.strictEqual(env.scoreBeat(ch, j, []), null) });
ok('hiányos ízületi adat (undefined)', () => { assert(fin(env.scoreBeat(ch, j, mk(t => ({ ...pose(t), rU: undefined, lF: undefined }))))) });
ok('null ízület', () => { assert(fin(env.scoreBeat(ch, j, mk(t => ({ ...pose(t), rU: null }))))) });
ok('NaN ízület mindenütt', () => { assert(fin(env.scoreBeat(ch, j, mk(t => Object.fromEntries(K.map(k => [k, NaN])))))) });
ok('NaN csak az egyik mintában', () => { let n = 0; assert(fin(env.scoreBeat(ch, j, mk(t => (++n % 7 ? pose(t) : { ...pose(t), rF: NaN, lean: NaN }))))) });
ok('Infinity ízület', () => { assert(fin(env.scoreBeat(ch, j, mk(t => ({ ...pose(t), lU: Infinity }))))) });
ok('scoreFree NaN-nal nem NaN', () => { const r = env.scoreFree({ bd: .5, t0: 0 }, { t: 3 }, mk(t => ({ ...pose(t), rU: NaN }))); assert(r == null || Number.isFinite(r.per)) });

/* 2026-12-06: zajtűrés – mozdulatlan (ülő) játékos a kamera remegésével se kapjon pontot; a mintasűrűség (telefon 30/mp, TV 16/mp) ne számítson */
let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, gau = () => { let u = 0; for (let i = 0; i < 6; i++) u += rnd(); return u - 3 };
const idle = { lean: 0, rU: 15, rF: 20, lU: 15, lF: 20, rT: 3, lT: 3, rS: 0, lS: 0 };
const noisy = (fn, hz, sig) => { const a = []; for (let t = 0; t <= 8; t += 1 / hz) { const f = fn(t), o = {}; for (const k of K) o[k] = Math.round(f[k] + gau() * sig); a.push({ t, f: o }) } return a };
const sway = A => t => ({ lean: 3 * Math.sin(t * 2 * Math.PI), rU: 15 + A * Math.sin(t * 4 * Math.PI), rF: 20 + A * .8 * Math.sin(t * 4 * Math.PI + 1), lU: 15 + A * Math.sin(t * 4 * Math.PI + .5), lF: 20 + A * .8 * Math.sin(t * 4 * Math.PI + 2), rT: 3, lT: 3, rS: 0, lS: 0 });
const chF = { bd: .5, t0: 0 };
for (const hz of [16, 30]) for (const sig of [3, 6, 9]) ok(`freestyle: mozdulatlan, ${sig}° zaj, ${hz}/mp → HOPPÁ`, () => { const S = noisy(() => idle, hz, sig); for (let tt = 2; tt < 7; tt += .5) { const r = env.scoreFree(chF, { t: tt }, S); assert(r && env.freeRate(r.per, 1) === 3, 'per=' + (r && r.per)) } });
for (const hz of [16, 30]) ok(`freestyle: lendületes tánc (${hz}/mp) → PERFECT`, () => { const S = noisy(sway(60), hz, 4); let p = 0; for (let tt = 2; tt < 7; tt += .5) { const r = env.scoreFree(chF, { t: tt }, S); if (env.freeRate(r.per, 1) === 0) p++ } assert(p >= 8, 'perfect ütemek: ' + p) });
ok('freestyle: mérsékelt tánc → legalább OK', () => { const S = noisy(sway(30), 30, 4); for (let tt = 2; tt < 7; tt += .5) { const r = env.scoreFree(chF, { t: tt }, S); assert(env.freeRate(r.per, 1) <= 2, 'per=' + r.per) } });
ok('stillGuard: mozdulatlan játékos (9° zaj, 30/mp), mozgó edző → igen', () => { assert(env.stillGuard(ch, 5, noisy(() => idle, 30, 9))) });
ok('stillGuard: az edzőt követő játékos → nem', () => { assert(!env.stillGuard(ch, 5, noisy(t => pose(t - .15), 30, 3))) });

/* 2026-12-06: szigorúbb értékelés – a helyes mozgás (akár 8° kamerazajjal) PERFECT, a találomra kalimpálás és a félamplitúdós mozgás nem */
{
  const coach = t => Object.fromEntries(K.map((k, i) => [k, 45 * Math.sin(2 * Math.PI * t / 2 + i * 1.3) + 10 * Math.sin(2 * Math.PI * t * 1.5 + i)]));
  const e2 = new Function('poseAt', 'mirrorPose', code)((c, t) => coach(t), p => ({ ...p, rU: p.lU, lU: p.rU, rF: p.lF, lF: p.rF, rT: p.lT, lT: p.rT, rS: p.lS, lS: p.rS, lean: -p.lean }));
  const S = fn => noisy(fn, 30, 4), jj = tt => ({ t: tt, span: 2, si: 0, free: false });
  const E = (fn, tt) => e2.scoreBeat({ bd: .5, t0: 0, segs: [] }, jj(tt), noisy(fn, 30, 4)).E;
  ok('helyes mozgás (zajjal) → PERFECT (E<14)', () => { for (const tt of [4, 5.5, 7]) assert(E(t => coach(t - .2), tt) < 14) });
  for (const w of [.35, .7, 1.1, 1.8]) ok(`kalimpálás f=${w} → HOPPÁ (E>=35)`, () => { for (const tt of [4, 5.5, 7]) assert(E(t => Object.fromEntries(K.map((k, i) => [k, 50 * Math.sin(2 * Math.PI * t * w + i * 1.7)])), tt) >= 35) });
  ok('félamplitúdós mozgás nem PERFECT', () => { assert(E(t => { const c = coach(t - .2); return Object.fromEntries(K.map(k => [k, c[k] * .5])) }, 5) >= 14) });
}
