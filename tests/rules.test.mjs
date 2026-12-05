/* Firebase Realtime Database szabálytesztek (audit 2026-12-05, P0). Emulátorban fut:
   npx firebase-tools emulators:exec --only database --project demo-cutrug "node tests/rules.test.mjs"
   (a GitHub Action: .github/workflows/rules-test.yml) – a firebase-rules.json-t tölti be, a kliens tényleges útvonalaival. */
import { initializeTestEnvironment, assertFails, assertSucceeds } from '@firebase/rules-unit-testing';
import { readFileSync } from 'node:fs';
const ADMIN = 'diZBXcJ5H7htVsQCuQY6b3xty572';
const env = await initializeTestEnvironment({ projectId: 'demo-cutrug', database: { rules: readFileSync(new URL('../firebase-rules.json', import.meta.url), 'utf8'), host: '127.0.0.1', port: 9000 } });
await env.withSecurityRulesDisabled(async c => { await c.database().ref('admins/adm2').set(true) });
const anon = env.unauthenticatedContext().database();
const u1 = env.authenticatedContext('u1').database();
const u2 = env.authenticatedContext('u2').database();
const adm = env.authenticatedContext(ADMIN).database();
const adm2 = env.authenticatedContext('adm2').database();
let fail = 0;
const t = async (name, p) => { try { await p; console.log('✔', name) } catch (e) { fail++; console.error('✘', name, '-', String(e.message || e).split('\n')[0]) } };
const MV = n => ({ n, lv: 'hsp', st: 'pop', e: 2, k: { a: 1 } });
const UID = 'A'.repeat(22), ROOM21 = 'R'.repeat(21), MID = 'v' + 'x'.repeat(11);

// --- users: csak belépve (anonim token) olvasható / írható, 22 karakteres kulcs
await t('users: névtelen nem olvas', assertFails(anon.ref('users/' + UID).get()));
await t('users: névtelen nem ír', assertFails(anon.ref('users/' + UID).set('{}')));
await t('users: belépett ír + olvas', assertSucceeds(u1.ref('users/' + UID).set('{"a":1}').then(() => u1.ref('users/' + UID).get())));
await t('users: rossz hosszúságú kulcs tiltva', assertFails(u1.ref('users/short').set('{}')));
await t('users: gyökér listázás tiltva', assertFails(u1.ref('users').get()));
// --- mocap
await t('mocap: névtelen nem olvas', assertFails(anon.ref('mocap/c_abc_0').get()));
await t('mocap: belépett ír + olvas', assertSucceeds(u1.ref('mocap/c_abc_0').set('QUJD').then(() => u1.ref('mocap/c_abc_0').get())));
await t('mocap: névtelen nem ír', assertFails(anon.ref('mocap/c_abc_1').set('QUJD')));
await t('mocap: gyökér listázás tiltva', assertFails(u1.ref('mocap').get()));
// --- relay: 4 karakteres szobán csak a „tv” jelző, a 21 karakteresen az üzenetek
await t('relay: 4 karakteres szoba – tv jelző mehet', assertSucceeds(anon.ref('relay/ABCD/tv').set({ at: 1 })));
await t('relay: 4 karakteres szoba – üzenet tiltva', assertFails(anon.ref('relay/ABCD/toTV/m1').set({ m: 'x' })));
await t('relay: 21 karakteres szoba – üzenet mehet', assertSucceeds(anon.ref('relay/' + ROOM21 + '/toTV/m1').set({ m: 'x' })));
await t('relay: más hosszúságú szoba tiltva', assertFails(anon.ref('relay/ABCDE/tv').set({ at: 1 })));
await t('relay: idegen mező tiltva', assertFails(anon.ref('relay/' + ROOM21 + '/x').set(1)));
await t('relay: óriás üzenet tiltva', assertFails(anon.ref('relay/' + ROOM21 + '/toTV/m2').set({ m: 'x'.repeat(1500001) })));
await t('relay: gyökér listázás tiltva', assertFails(anon.ref('relay').get()));
// --- mozdulatkönyvtár: új bejegyzés bárkinek (belépve), meglévő felülírása csak adminnak
await t('moves: belépett új lépést hozhat létre', assertSucceeds(u1.ref('moves/' + MID).set(MV('x'))));
await t('moves: más nem írhatja felül', assertFails(u2.ref('moves/' + MID).set(MV('y'))));
await t('moves: névtelen nem ír', assertFails(anon.ref('moves/vzzzzzzzzzzz').set(MV('x'))));
await t('moves: fő admin felülírhat', assertSucceeds(adm.ref('moves/' + MID).set(MV('z'))));
await t('moves: szerepkörös admin felülírhat', assertSucceeds(adm2.ref('moves/' + MID).set(MV('w'))));
// --- admin-only ágak
for (const p of ['moveban/' + MID, 'learnmix/pop', 'custom/' + 'a'.repeat(11)]) {
  await t(p.split('/')[0] + ': belépett nem-admin nem ír', assertFails(u1.ref(p).set({ all: true })));
  await t(p.split('/')[0] + ': admin ír', assertSucceeds(adm.ref(p).set(p.startsWith('learnmix') ? 35 : p.startsWith('custom') ? { seq: 'a' } : { all: true })));
}
await t('admins: más uid-ját nem olvashatja', assertFails(u1.ref('admins/adm2').get()));
await t('admins: gyökér írás tiltva', assertFails(adm.ref('admins/u1').set(true)));
// --- értékelések: csak új sor, érvényes csillag
const rate = { id: 'r1', vid: 'a'.repeat(11), code: 'ABCD', stars: 2, ts: 1 };
await t('ratings: belépett új értékelést küldhet', assertSucceeds(u1.ref('ratings/k1').set(rate)));
await t('ratings: nem írható felül', assertFails(u2.ref('ratings/k1').set({ ...rate, stars: 5 })));
await t('ratings: érvénytelen csillag tiltva', assertFails(u1.ref('ratings/k2').set({ ...rate, stars: 9 })));
await t('ratings: névtelen nem küldhet', assertFails(anon.ref('ratings/k3').set(rate)));
// --- dalok
await t('songs: névtelen nem ír', assertFails(anon.ref('songs/' + 'b'.repeat(11)).set({ title: 'x', plays: 1, dancers: 1 })));
await t('songs: belépett új dalt hoz létre', assertSucceeds(u1.ref('songs/' + 'b'.repeat(11)).set({ title: 'x', plays: 1, dancers: 1 })));
await t('songs: a lejátszásszám nem ugorhat', assertFails(u1.ref('songs/' + 'b'.repeat(11) + '/plays').set(99)));
await t('songs: tiltott mező', assertFails(u1.ref('songs/' + 'b'.repeat(11) + '/hack').set('x')));
await t('songs: terv (plans) érvényes alakkal', assertSucceeds(u1.ref('songs/' + 'b'.repeat(11) + '/plans/halado_Pop_120_3_240_m1_p1').set({ v: 1, k: 'k', at: 1, s: [[0, 'MXabc', 0, .5, '', 0, '', 0]] })));
await t('songs: terv idegen mezővel tiltva', assertFails(u1.ref('songs/' + 'b'.repeat(11) + '/plans/q').set({ v: 1, s: [[0, 'x']], evil: 1 })));
console.log(fail ? `\n${fail} teszt BUKOTT` : '\nminden szabályteszt rendben');
await env.cleanup(); process.exit(fail ? 1 : 0);
