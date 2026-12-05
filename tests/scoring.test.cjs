/* Pontozási regresszió (audit 2026-12-05): hiányos / null / NaN ízületi minta NEM adhat NaN pontszámot; a meglévő helyes viselkedés marad.
   Az index.html scoreBeat / stillGuard / rangeOf / scoreFree függvényeit tölti be – külső csomag nélkül:  node tests/scoring.test.cjs */
const fs = require('fs'), assert = require('assert');
const src = fs.readFileSync(__dirname + '/../index.html', 'utf8');
const cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); assert(i >= 0 && j > i, 'nem található: ' + a); return src.slice(i, j) };
const code = [
  cut('const angDiff=', '\n'), cut('const W8=', '\n'), cut('function scoreBeat(', '/* RITMUS (HitReg-minta)')].join('\n') + '\nreturn{scoreBeat,scoreFree,stillGuard,W8}';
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
