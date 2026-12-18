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
await env.withSecurityRulesDisabled(async c => { await c.database().ref('invites/ed@x,hu').set({ n: 'Ed' }) });
const ed = env.authenticatedContext('ed1', { email: 'ed@x.hu', email_verified: true }).database();   // meghívott koreográfus (nem admin)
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
// --- mocap (P0-02, 2026-12-11): a tanulási videódarabok csak adminnak / a felhős tanítónak (admin-fiók)
await t('mocap: névtelen nem olvas', assertFails(anon.ref('mocap/c_abc_0').get()));
await t('mocap: belépett nem-admin nem ír', assertFails(u1.ref('mocap/c_abc_0').set('QUJD')));
await t('mocap: belépett nem-admin nem olvas', assertFails(u1.ref('mocap/c_abc_0').get()));
await t('mocap: szerkesztő nem ír', assertFails(ed.ref('mocap/c_abc_0').set('QUJD')));
await t('mocap: admin ír + olvas', assertSucceeds(adm.ref('mocap/c_abc_0').set('QUJD').then(() => adm.ref('mocap/c_abc_0').get())));
await t('mocap: szerepkörös admin ír', assertSucceeds(adm2.ref('mocap/c_abc_1').set('QUJD')));
await t('mocap: nem-admin nem töröl', assertFails(u1.ref('mocap/c_abc_0').remove()));
await t('mocap: admin töröl (feldolgozás után)', assertSucceeds(adm.ref('mocap/c_abc_1').remove()));
await t('mocap: névtelen nem ír', assertFails(anon.ref('mocap/c_abc_1').set('QUJD')));
await t('mocap: gyökér listázás tiltva', assertFails(adm.ref('mocap').get()));
// --- mocap_idx: a tanulási sor – olvasás nyilvános (állapotjelző), írás csak adminnak
const JOB = { title: 't', style: 'pop', n: 0, bpm: -1, ts: 1 };
await t('mocap_idx: belépett nem-admin nem ír', assertFails(u1.ref('mocap_idx/q_abc').set(JOB)));
await t('mocap_idx: névtelen nem ír', assertFails(anon.ref('mocap_idx/q_abc').set(JOB)));
await t('mocap_idx: nem-admin nem töröl', assertFails(u1.ref('mocap_idx/q_abc').remove()));
await t('mocap_idx: admin ír', assertSucceeds(adm.ref('mocap_idx/q_abc').set(JOB)));
await t('mocap_idx: admin részleges frissítés', assertSucceeds(adm.ref('mocap_idx/q_abc').update({ n: 3, ts: 2 })));
await t('mocap_idx: idegen mező tiltva', assertFails(adm.ref('mocap_idx/q_abd').set({ ...JOB, x: 1 })));
await t('mocap_idx: olvasható', assertSucceeds(anon.ref('mocap_idx').get()));
// --- relay: 4 karakteres szobán csak a „tv” jelző, a 21 karakteresen az üzenetek
await t('relay: 4 karakteres szoba – tv jelző mehet', assertSucceeds(anon.ref('relay/ABCD/tv').set({ at: 1 })));
await t('relay: 4 karakteres szoba – üzenet tiltva', assertFails(anon.ref('relay/ABCD/toTV/m1').set({ m: 'x' })));
await t('relay: 21 karakteres szoba – üzenet mehet', assertSucceeds(anon.ref('relay/' + ROOM21 + '/toTV/m1').set({ m: 'x' })));
await t('relay: más hosszúságú szoba tiltva', assertFails(anon.ref('relay/ABCDE/tv').set({ at: 1 })));
await t('relay: idegen mező tiltva', assertFails(anon.ref('relay/' + ROOM21 + '/x').set(1)));
await t('relay: óriás üzenet tiltva', assertFails(anon.ref('relay/' + ROOM21 + '/toTV/m2').set({ m: 'x'.repeat(1500001) })));
await t('relay: gyökér listázás tiltva', assertFails(anon.ref('relay').get()));
// --- mozdulatkönyvtár (P0-02): új bejegyzés és felülírás csak adminnak / felhős tanítónak; törölni senki nem tud
await t('moves: belépett nem-admin nem hozhat létre', assertFails(u1.ref('moves/' + MID).set(MV('x'))));
await t('moves: szerkesztő nem hozhat létre', assertFails(ed.ref('moves/' + MID).set(MV('x'))));
await t('moves: névtelen nem ír', assertFails(anon.ref('moves/vzzzzzzzzzzz').set(MV('x'))));
await t('moves: fő admin létrehoz', assertSucceeds(adm.ref('moves/' + MID).set(MV('z'))));
await t('moves: más nem írhatja felül', assertFails(u2.ref('moves/' + MID).set(MV('y'))));
await t('moves: nem-admin részleges frissítés tiltva', assertFails(u1.ref('moves/' + MID).update({ n: 'q' })));
await t('moves: a fő tárból senki nem törölhet (admin sem)', assertFails(adm.ref('moves/' + MID).remove()));
await t('moves: nem-admin sem törölhet', assertFails(u1.ref('moves/' + MID).remove()));
await t('moves: szerepkörös admin felülírhat', assertSucceeds(adm2.ref('moves/' + MID).set(MV('w'))));
await t('moves: érvénytelen mező tiltva (admin is)', assertFails(adm.ref('moves/' + MID).set({ ...MV('w'), x: 1 })));
await t('moves: gyökérszintű tömeges írás tiltva', assertFails(adm.ref('moves').set({ [MID]: MV('v') })));
// --- mozdulat-metaadat: csak admin
await t('movemeta: belépett nem-admin nem hozhat létre', assertFails(u1.ref('movemeta/' + MID).set({ n: 'x' })));
await t('movemeta: névtelen nem ír', assertFails(anon.ref('movemeta/' + MID).set({ n: 'x' })));
await t('movemeta: admin ír', assertSucceeds(adm.ref('movemeta/' + MID).set({ n: 'x', q: 4, st: 'pop' })));
await t('movemeta: nem-admin nem írja felül', assertFails(u2.ref('movemeta/' + MID).set({ n: 'y' })));
await t('movemeta: érvénytelen osztályzat tiltva', assertFails(adm.ref('movemeta/' + MID).set({ n: 'x', q: 9 })));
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

// --- fiókok: csak nem névtelen (e-mail / Google) belépés; saját adat; egyedi becenév
const ga = env.authenticatedContext('g1', { firebase: { sign_in_provider: 'google.com' }, email_verified: true }).database();
const gb = env.authenticatedContext('g2', { firebase: { sign_in_provider: 'password' }, email_verified: true }).database();
const an = env.authenticatedContext('an1', { firebase: { sign_in_provider: 'anonymous' } }).database();
const ACC = n => ({ nick: n, svc: 1, nl: false, nlAt: 0, name: 'Teszt Elek', cc: 'HU', by: 1990, em: 'a@b.hu', ts: 1, v: 1 });
await t('nicks: névtelen belépéssel nem foglalható', assertFails(an.ref('nicks/zori').set('an1')));
await t('nicks: Google-belépéssel foglalható', assertSucceeds(ga.ref('nicks/zori').set('g1')));
await t('nicks: más nem veheti el', assertFails(gb.ref('nicks/zori').set('g2')));
await t('nicks: más uid-ra nem foglalható', assertFails(gb.ref('nicks/masik').set('g1')));
await t('nicks: rossz formátum tiltva', assertFails(gb.ref('nicks/Z!').set('g2')));
await t('nicks: bárki olvashatja', assertSucceeds(anon.ref('nicks/zori').get()));
await t('accounts: becenév nélkül (nem foglalt) nem írható', assertFails(gb.ref('accounts/g2').set(ACC('Masik'))));
await t('accounts: saját fiók létrehozható', assertSucceeds(ga.ref('accounts/g1').set(ACC('Zori'))));
await t('accounts: más becenevével nem írható', assertFails(gb.ref('accounts/g2').set(ACC('Zori'))));
await t('accounts: más fiókját nem olvashatja', assertFails(gb.ref('accounts/g1').get()));
await t('accounts: névtelen nem olvas', assertFails(anon.ref('accounts/g1').get()));
await t('accounts: saját fiókját olvashatja', assertSucceeds(ga.ref('accounts/g1').get()));
await t('accounts: admin olvashatja (hírlevélhez)', assertSucceeds(adm.ref('accounts/g1').get()));
await t('accounts: más nem írhatja át', assertFails(gb.ref('accounts/g1').set(ACC('Zori'))));
await t('accounts: idegen mező tiltva', assertFails(ga.ref('accounts/g1').set({ ...ACC('Zori'), admin: true })));
await t('accounts: teljes név és ország nélkül nem írható', assertFails(ga.ref('accounts/g1').set({ nick: 'Zori', svc: 1, nl: false, v: 1 })));
await t('accounts: gyökér listázás csak adminnak (az admin fiók-lista oldalhoz)', assertFails(gb.ref('accounts').get()).then(() => assertSucceeds(adm.ref('accounts').get())));
await t('accounts: saját fiók törölhető', assertSucceeds(ga.ref('accounts/g1').remove()));
await t('nicks: a tulajdonos felszabadíthatja', assertSucceeds(ga.ref('nicks/zori').remove()));
console.log(fail ? `\n${fail} teszt BUKOTT` : '\nminden szabályteszt rendben');
// --- stats (használati statisztika, 2026-12-06): névtelenül csak a saját (titkos kulcsú) rekord írható, olvasni / törölni csak admin
{const D='2026-12-06',SID='abcdefghijk2',REC={k:'k'.repeat(16),st:1765000000000,r:'tv',c:'HU',l:'hu-HU',lg:'hu',d:'asztali',h:21,wd:6,du:120,f:{dal_betoltes:2,t_kereses:1},sg:1,sf:1,sc:900,pl:1,src:'qr',t:0};
await t('stats: névtelen új rekordot ír', assertSucceeds(anon.ref(`stats/s/${D}/${SID}`).set(REC)));
await t('stats: ugyanazzal a kulccsal frissít', assertSucceeds(anon.ref(`stats/s/${D}/${SID}`).set({...REC,du:180})));
await t('stats: más kulccsal nem írja felül', assertFails(anon.ref(`stats/s/${D}/${SID}`).set({...REC,k:'x'.repeat(16)})));
await t('stats: névtelen nem töröl', assertFails(anon.ref(`stats/s/${D}/${SID}`).remove()));
await t('stats: idegen mező tiltva', assertFails(anon.ref(`stats/s/${D}/bbbbbbbbbbb2`).set({...REC,ip:'1.2.3.4'})));
await t('stats: rossz szerep tiltva', assertFails(anon.ref(`stats/s/${D}/cccccccccccc`).set({...REC,r:'x'})));
await t('stats: túl hosszú funkciónév tiltva', assertFails(anon.ref(`stats/s/${D}/dddddddddddd`).set({...REC,f:{['a'.repeat(45)]:1}})));
await t('stats: rossz napkulcs tiltva', assertFails(anon.ref(`stats/s/2026-1-6/${SID}`).set(REC)));
await t('stats: rossz azonosító-hossz tiltva', assertFails(anon.ref(`stats/s/${D}/rovid`).set(REC)));
await t('stats: névtelen nem olvas', assertFails(anon.ref('stats/s').get()));
await t('stats: belépett (nem admin) nem olvas', assertFails(u1.ref(`stats/s/${D}`).get()));
await t('stats: visszatérő látogató mezői (hozzájárulással)', assertSucceeds(anon.ref(`stats/s/${D}/eeeeeeeeeeee`).set({...REC,v:'abcdefghijk2',n:3,fs:'2026-11-30',dl:2,ok:1,cs:'ip',f:{ui_psheet__p_backd__1:1}})));
await t('stats: rossz látogató-azonosító tiltva', assertFails(anon.ref(`stats/s/${D}/ffffffffffff`).set({...REC,v:'rovid'})));
await t('stats: 40 karakternél hosszabb funkciónév tiltva', assertFails(anon.ref(`stats/s/${D}/gggggggggggg`).set({...REC,f:{['u'.repeat(41)]:1}})));
await t('stats: a beépített admin-azonosító is olvas', assertSucceeds(adm.ref(`stats/s/${D}`).get()));
await t('stats: admin olvas', assertSucceeds(adm2.ref(`stats/s/${D}`).get()));
await t('stats: admin törli a régi napot', assertSucceeds(adm2.ref(`stats/s/${D}`).remove()));}

// --- koreográfia-stúdió (2026-12-08): szintenkénti koreó, változatok, kedvenc-listák
{const V = 'c'.repeat(11), C = { v: 2, seq: 'a,b,,c~m', bpm: 120, t0: 1.5, lock: true, ts: 1, vars: { v1abc: { seq: 'a,b', off: false, ts: 1 } } };
await t('choreo: bárki olvas', assertSucceeds(anon.ref('choreo/' + V).get()));
await t('choreo: belépett nem-admin nem ír', assertFails(u1.ref(`choreo/${V}/halado`).set(C)));
await t('choreo: admin ír szintet változattal', assertSucceeds(adm.ref(`choreo/${V}/halado`).set(C)));
await t('choreo: szerepkörös admin ír', assertSucceeds(adm2.ref(`choreo/${V}/kids`).set({ v: 2, seq: 'a' })));
await t('choreo: seq nélkül tiltva', assertFails(adm.ref(`choreo/${V}/pro`).set({ v: 2 })));
await t('choreo: idegen mező tiltva', assertFails(adm.ref(`choreo/${V}/pro`).set({ seq: 'a', x: 1 })));
await t('choreo: rossz videóazonosító tiltva', assertFails(adm.ref('choreo/rovid/halado').set(C)));
await t('ratings: cvar mező engedett', assertSucceeds(u1.ref('ratings/k9').set({ id: 'r9', vid: V, code: 'ABCD', stars: 4, ts: 1, cvar: 'halado:v1abc' })));
await t('adminlib: admin a saját listáját írja', assertSucceeds(adm.ref(`adminlib/${ADMIN}/lists/Latin/m1`).set(true)));
await t('adminlib: admin a saját listáját olvassa', assertSucceeds(adm.ref(`adminlib/${ADMIN}/lists`).get()));
await t('adminlib: admin a törölt listát (listTrash) írja', assertSucceeds(adm.ref(`adminlib/${ADMIN}/listTrash/Latin/m1`).set(true)));
await t('adminlib: nem-admin nem ír', assertFails(u1.ref('adminlib/u1/lists/Latin/m1').set(true)));
await t('adminlib: másik admin fiókjába nem ír', assertFails(adm2.ref(`adminlib/${ADMIN}/lists/Latin/m2`).set(true)));}

// --- Google-belépés a stúdióba: csak a zorits1@gmail.com igazolt e-mailje
{const V = 'd'.repeat(11), gm = env.authenticatedContext('goog1', { email: 'zorits1@gmail.com', email_verified: true }).database(),
  gx = env.authenticatedContext('goog2', { email: 'masvalaki@gmail.com', email_verified: true }).database(),
  gu = env.authenticatedContext('goog3', { email: 'zorits1@gmail.com', email_verified: false }).database();
await t('google-admin: a zorits1 fiók ír choreo-t', assertSucceeds(gm.ref(`choreo/${V}/halado`).set({ v: 2, seq: 'a' })));
await t('google-admin: a zorits1 fiók ír moveban-t', assertSucceeds(gm.ref('moveban/' + MID).set({ all: true })));
await t('google-admin: a zorits1 fiók a saját adminlib-jét írja', assertSucceeds(gm.ref('adminlib/goog1/lists/X/m1').set(true)));
await t('google-admin: más Google-fiók nem ír choreo-t', assertFails(gx.ref(`choreo/${V}/halado`).set({ v: 2, seq: 'a' })));
await t('google-admin: más Google-fiók nem ír moveban-t', assertFails(gx.ref('moveban/' + MID).set({ all: true })));
await t('google-admin: igazolatlan e-mail nem ír choreo-t', assertFails(gu.ref(`choreo/${V}/halado`).set({ v: 2, seq: 'a' })));
await t('google-admin: igazolatlan e-mail nem ír adminlib-et', assertFails(gu.ref('adminlib/goog3/lists/X/m1').set(true)));}

// --- piszkozatok és verziók (2026-12-08)
await t('adminlib: admin piszkozatot ment', assertSucceeds(adm.ref(`adminlib/${ADMIN}/drafts/${'e'.repeat(11)}_halado`).set('{"seq":"a"}')));
await t('adminlib: admin verziót ment', assertSucceeds(adm.ref(`adminlib/${ADMIN}/hist/${'e'.repeat(11)}_halado/1765200000000`).set('{"seq":"a"}')));
await t('adminlib: nem-admin nem ment piszkozatot', assertFails(u1.ref(`adminlib/u1/drafts/${'e'.repeat(11)}_halado`).set('{}')));

// --- koreográfusok (2026-12-09): meghívás, saját listák, beküldés, jóváhagyás – a szerző nem publikus
{const V = 'f'.repeat(11), EK = 'tanar,anna@gmail,com',
  gm = env.authenticatedContext('goog1', { email: 'zorits1@gmail.com', email_verified: true }).database(),
  ta = env.authenticatedContext('ta1', { email: 'Tanar.Anna@gmail.com', email_verified: true }).database(),
  tb = env.authenticatedContext('tb1', { email: 'nincs.meghivva@gmail.com', email_verified: true }).database(),
  tu = env.authenticatedContext('tu1', { email: 'tanar.anna@gmail.com', email_verified: false }).database();
const SUB = { vid: V, lv: 'halado', title: 'Dal', d: '{"seq":"a"}', ts: 1, st: 'wait', nm: 'Anna', em: 'tanar.anna@gmail.com' };
await t('invites: koreográfus nem hívhat meg', assertFails(tb.ref('invites/' + 'x,y@gmail,com').set({ em: 'x.y@gmail.com', ts: 1 })));
await t('invites: admin meghív', assertSucceeds(gm.ref('invites/' + EK).set({ em: 'tanar.anna@gmail.com', nm: 'Anna', ts: 1 })));
await t('invites: rossz kulcs (nem az e-mail) tiltva', assertFails(gm.ref('invites/' + 'mas,kulcs').set({ em: 'tanar.anna@gmail.com', ts: 1 })));
await t('invites: a meghívott a sajátját olvassa', assertSucceeds(ta.ref('invites/' + EK).get()));
await t('invites: más nem olvassa', assertFails(tb.ref('invites/' + EK).get()));
await t('invites: igazolatlan e-mail nem olvassa', assertFails(tu.ref('invites/' + EK).get()));
await t('invites: listázni csak admin', assertFails(ta.ref('invites').get()));
await t('editors: meghívott profilt hoz létre', assertSucceeds(ta.ref('editors/ta1').set({ em: 'tanar.anna@gmail.com', nm: 'Anna', ts: 1 })));
await t('editors: nem meghívott nem', assertFails(tb.ref('editors/tb1').set({ em: 'nincs.meghivva@gmail.com', ts: 1 })));
await t('editors: más e-mail-címmel nem', assertFails(ta.ref('editors/ta1').set({ em: 'hamis@gmail.com', ts: 1 })));
await t('editors: listázni csak admin', assertFails(ta.ref('editors').get()));
await t('editors: admin listáz', assertSucceeds(gm.ref('editors').get()));
await t('adminlib: koreográfus a saját listáját írja', assertSucceeds(ta.ref('adminlib/ta1/lists/Salsa/m1').set(true)));
await t('adminlib: koreográfus piszkozatot ment', assertSucceeds(ta.ref(`adminlib/ta1/drafts/${V}_halado`).set('{"seq":"a"}')));
await t('adminlib: koreográfus más listáját nem írja', assertFails(ta.ref('adminlib/goog1/lists/X/m9').set(true)));
await t('adminlib: koreográfus más listáját nem olvassa', assertFails(ta.ref('adminlib/goog1/lists').get()));
await t('adminlib: fő admin a koreográfus listáját olvassa', assertSucceeds(gm.ref('adminlib/ta1/lists').get()));
await t('adminlib: nem meghívott nem ír', assertFails(tb.ref('adminlib/tb1/lists/X/m1').set(true)));
await t('choreo: koreográfus NEM élesíthet', assertFails(ta.ref(`choreo/${V}/halado`).set({ v: 2, seq: 'a' })));
await t('moveban: koreográfus nem tilthat', assertFails(ta.ref('moveban/' + MID).set({ all: true })));
await t('subs: koreográfus beküld', assertSucceeds(ta.ref('subs/ta1/s1').set(SUB)));
await t('subs: nem várakozó állapottal nem küldhet', assertFails(ta.ref('subs/ta1/s2').set({ ...SUB, st: 'ok' })));
await t('subs: más nevében nem küldhet', assertFails(ta.ref('subs/tb1/s1').set(SUB)));
await t('subs: nem meghívott nem küldhet', assertFails(tb.ref('subs/tb1/s1').set(SUB)));
await t('subs: koreográfus a sajátját olvassa', assertSucceeds(ta.ref('subs/ta1').get()));
await t('subs: koreográfus másét nem olvassa', assertFails(tb.ref('subs/ta1').get()));
await t('subs: összes beküldést csak admin listáz', assertFails(ta.ref('subs').get()));
await t('subs: koreográfus nem írhat megjegyzést', assertFails(ta.ref('subs/ta1/s1').set({ ...SUB, note: 'jó' })));
await t('subs: admin elutasít megjegyzéssel', assertSucceeds(gm.ref('subs/ta1/s1').update({ st: 'no', note: 'A refrén gyors', rts: 2 })));
await t('subs: koreográfus újraküldi (a megjegyzés marad)', assertSucceeds(ta.ref('subs/ta1/s1').set({ ...SUB, ts: 3, note: 'A refrén gyors', rts: 2 })));
await t('subs: admin jóváhagy', assertSucceeds(gm.ref('subs/ta1/s1').update({ st: 'ok', rts: 4, ed: true })));
await t('subs: jóváhagyott beküldés már nem írható át', assertFails(ta.ref('subs/ta1/s1').set({ ...SUB, ts: 5 })));
await t('subs: jóváhagyott nem vonható vissza', assertFails(ta.ref('subs/ta1/s1').remove()));
await t('credits: admin rögzíti a szerzőt', assertSucceeds(gm.ref(`credits/${V}/halado`).set({ by: 'ta1', nm: 'Anna', em: 'tanar.anna@gmail.com', sid: 's1', ts: 4, sts: 3, ed: true })));
await t('credits: nem publikus (névtelen)', assertFails(anon.ref(`credits/${V}/halado`).get()));
await t('credits: nem publikus (koreográfus)', assertFails(ta.ref(`credits/${V}/halado`).get()));
await t('credits: koreográfus nem írja', assertFails(ta.ref(`credits/${V}/pro`).set({ by: 'ta1', ts: 1 })));
await t('invites: visszavonás után a koreográfus nem küldhet', assertSucceeds(gm.ref('invites/' + EK).remove()).then(() => assertFails(ta.ref('subs/ta1/s9').set(SUB))));}

// --- kihívás, csoportok, ranglista, előfizetés-kapcsoló (2026-12-09)
{const G = p => env.authenticatedContext(p, { firebase: { sign_in_provider: 'google.com' }, email_verified: true }).database();
  const k1 = G('k1'), k2 = G('k2'), k3 = G('k3'), an1 = env.authenticatedContext('an9', { firebase: { sign_in_provider: 'anonymous' } }).database();
  await env.withSecurityRulesDisabled(async c => { await c.database().ref('nicks/kanna').set('k1'); await c.database().ref('accounts/k1').set({ ...ACC('kAnna') }); await c.database().ref('nicks/kbela').set('k2'); await c.database().ref('accounts/k2').set({ ...ACC('kBela') }) });
  const V = 'g'.repeat(11), now = Date.now(), CH = { by: 'k1', nk: 'kAnna', vid: V, t: 'Dal', lv: 'halado', sc: 9100, ts: now };
  await t('chal: regisztrált fiók létrehoz', assertSucceeds(k1.ref('chal/abcdefgh12').set(CH)));
  await t('chal: névtelen nem hoz létre', assertFails(an1.ref('chal/abcdefgh13').set({ ...CH, by: 'an9' })));
  await t('chal: más nevében nem', assertFails(k2.ref('chal/abcdefgh14').set(CH)));
  await t('chal: nem írható felül', assertFails(k1.ref('chal/abcdefgh12').set({ ...CH, sc: 99999 })));
  await t('chal: link alapján bárki olvassa', assertSucceeds(anon.ref('chal/abcdefgh12').get()));
  await t('chal: nem listázható', assertFails(anon.ref('chal').get()));
  await t('chal: a kihívott beírja az eredményét', assertSucceeds(k2.ref('chal/abcdefgh12/r/k2').set({ nk: 'kBela', sc: 8200, pct: 71, ts: now })));
  await t('chal: más eredményét nem írhatja', assertFails(k2.ref('chal/abcdefgh12/r/k3').set({ nk: 'kBela', sc: 1, ts: now })));
  await t('chal: a kihívás adatai nem írhatók át eredménnyel együtt', assertFails(k2.ref('chal/abcdefgh12/sc').set(1)));
  await t('inbox: saját bejegyzés', assertSucceeds(k2.ref('inbox/k2/abcdefgh12').set({ ts: now, o: false })));
  await t('inbox: másé nem', assertFails(k1.ref('inbox/k2/abcdefgh12').set({ ts: now })));
  await t('inbox: másé nem olvasható', assertFails(k1.ref('inbox/k2').get()));
  const GR = { nm: 'Tánciskola', by: 'k1', ts: now, m: { k1: 'kAnna' } };
  await t('grp: létrehozás', assertSucceeds(k1.ref('grp/grpabcd12').set(GR)));
  await t('grp: más nem írja felül', assertFails(k2.ref('grp/grpabcd12').set({ ...GR, by: 'k2' })));
  await t('grp: csatlakozás (saját magát)', assertSucceeds(k2.ref('grp/grpabcd12/m/k2').set('kBela')));
  await t('grp: mást nem vehet fel', assertFails(k2.ref('grp/grpabcd12/m/k3').set('kCili')));
  await t('grp: nem létező csoportba nem lehet belépni', assertFails(k2.ref('grp/nincsilyen1/m/k2').set('kBela')));
  await t('grp: csoportos kihívás (tag)', assertSucceeds(k2.ref('chal/abcdefgh20').set({ ...CH, by: 'k2', nk: 'kBela', g: 'grpabcd12' }).then(() => k2.ref('grp/grpabcd12/ch/abcdefgh20').set(now))));
  await t('grp: nem tag nem küld a csoportnak', assertFails(k3.ref('chal/abcdefgh21').set({ ...CH, by: 'k3', nk: 'kCili', g: 'grpabcd12' })));
  await t('grp: nem tag nem tesz kihívást a csoportba', assertFails(k3.ref('grp/grpabcd12/ch/abcdefgh21').set(now)));
  await t('grp: a tulajdonos tagot töröl', assertSucceeds(k1.ref('grp/grpabcd12/m/k2').remove()));
  /* csoport a csoport ellen (párbaj): a kihívást egy csoport indítja (d: true), a másik csoport VEZETŐJE fogadja el (g2) */
  await t('grp: a másik csoport létrehozása', assertSucceeds(k3.ref('grp/grpbcde34').set({ nm: 'Salsa klub', by: 'k3', ts: now, m: { k3: 'kCili' } })));
  await t('párbaj: a csoport tagja indítja', assertSucceeds(k1.ref('chal/duelabcd12').set({ ...CH, g: 'grpabcd12', d: true })));
  await t('párbaj: csoport nélkül nincs párbaj-jelző', assertFails(k1.ref('chal/duelabcd13').set({ ...CH, d: true })));
  await t('párbaj: nem vezető nem fogadhatja el a csoportjával', assertFails(k2.ref('chal/duelabcd12/g2').set('grpbcde34')));
  await t('párbaj: a vezető elfogadja a csoportjával', assertSucceeds(k3.ref('chal/duelabcd12/g2').set('grpbcde34')));
  await t('párbaj: az ellenfél csoportja nem írható át', assertFails(k3.ref('chal/duelabcd12/g2').set('grpabcd12')));
  await t('párbaj: a saját csoport nem lehet saját ellenfele', assertFails(k1.ref('chal/duelabcd14').set({ ...CH, g: 'grpabcd12', d: true, g2: 'grpabcd12' })));
  await t('párbaj: nem párbaj-kihívásra nem tehető g2', assertFails(k3.ref('chal/abcdefgh12/g2').set('grpbcde34')));
  await t('párbaj: az ellenfél tagja beírja az eredményét', assertSucceeds(k3.ref('chal/duelabcd12/r/k3').set({ nk: 'kCili', sc: 7000, ts: now })));
  await t('párbaj: az ellenfél csoportjának listájába felkerül', assertSucceeds(k3.ref('grp/grpbcde34/ch/duelabcd12').set(now)));
  await t('mygrp: saját', assertSucceeds(k2.ref('mygrp/k2/grpabcd12').set(now)));
  const LB = { nk: 'kAnna', cc: 'HU', pts: 9100, n: 1, ts: now, wk: '2026-50', wp: 9100 };
  await t('lb: saját sor létrehozása', assertSucceeds(k1.ref('lb/k1').set(LB)));
  await t('lb: dalonként legfeljebb 200 000 pont', assertFails(k1.ref('lb/k1').set({ ...LB, pts: 9100 + 250000, n: 2, wp: 9100 + 250000 })));
  await t('lb: a dalszám pontosan eggyel nő', assertFails(k1.ref('lb/k1').set({ ...LB, pts: 12000, n: 5, wp: 12000 })));
  await t('lb: a pont nem csökkenhet', assertFails(k1.ref('lb/k1').set({ ...LB, pts: 100, n: 2, wp: 100 })));
  await t('lb: érvényes frissítés', assertSucceeds(k1.ref('lb/k1').set({ ...LB, pts: 17300, n: 2, wp: 17300 })));
  await t('lb: új hét – a heti pont újraindul', assertSucceeds(k1.ref('lb/k1').set({ ...LB, pts: 20000, n: 3, wk: '2026-51', wp: 2700 })));
  await t('lb: más becenévvel nem', assertFails(k2.ref('lb/k2').set({ ...LB, nk: 'kAnna' })));
  await t('lb: másét nem írhatja', assertFails(k2.ref('lb/k1').set({ ...LB, pts: 1, n: 4 })));
  await t('lb: névtelen nem kerül fel', assertFails(an1.ref('lb/an9').set({ ...LB, nk: 'anon1' })));
  await t('lb: bárki olvashatja', assertSucceeds(anon.ref('lb').orderByChild('pts').limitToLast(10).get()));
  await t('cfg: előfizetés-kapcsolót csak admin', assertFails(k1.ref('cfg/pay/on').set(true)));
  await t('cfg: admin kapcsol', assertSucceeds(adm.ref('cfg/pay/on').set(false)));
  await t('accounts: összes fiók listázása csak adminnak', assertFails(k1.ref('accounts').get()).then(() => assertSucceeds(adm.ref('accounts').get())));
  await t('plans: összes csomag listázása csak adminnak', assertFails(k1.ref('plans').get()).then(() => assertSucceeds(adm.ref('plans').get())));
  await t('plans: csomagot csak admin ad', assertFails(k1.ref('plans/k1').set({ until: now + 1e9 })));
  await t('plans: admin ad, a tulajdonos olvassa', assertSucceeds(adm.ref('plans/k1').set({ until: now + 1e9, p: 'plus' }).then(() => k1.ref('plans/k1').get())));
  await t('choreo: pro jelző engedett', assertSucceeds(adm.ref(`choreo/${V}/halado`).set({ v: 2, seq: 'a', pro: true })));}

// --- privateChoreo (INT-002, 2026-12-18): a videós idővonal – csak admin; revízió egyszer írható; a játék kliense nem olvassa
{ const R = 'a'.repeat(64), R2 = 'b'.repeat(64), B = 'privateChoreo/v1/src_1';
  const PL = (sid, rev) => ({ meta: { schema: 'choreo_timeline_spec', version: 1 }, sourceId: sid, sourceRevision: rev, beatMs: [0, 500], rights: 'pending', tracker: 'sam3d', selected: ['s0_b0'] });
  await t('privateChoreo: névtelen nem olvas', assertFails(anon.ref(B).get()));
  await t('privateChoreo: belépett nem-admin nem olvas', assertFails(u1.ref(B).get()));
  await t('privateChoreo: szerkesztő nem olvas', assertFails(ed.ref(B).get()));
  await t('privateChoreo: nem-admin nem ír', assertFails(u1.ref(`${B}/revisions/${R}/payload`).set(PL('src_1', R))));
  await t('privateChoreo: admin ír + olvas', assertSucceeds(adm.ref(`${B}/revisions/${R}/payload`).set(PL('src_1', R)).then(() => adm.ref(B).get())));
  await t('privateChoreo: revízió nem írható felül', assertFails(adm.ref(`${B}/revisions/${R}/payload`).set(PL('src_1', R))));
  await t('privateChoreo: rossz sourceId tiltva', assertFails(adm.ref(`${B}/revisions/${R2}/payload`).set(PL('masik', R2))));
  await t('privateChoreo: rossz revízió-kulcs tiltva', assertFails(adm.ref(`${B}/revisions/${R2}/payload`).set(PL('src_1', R))));
  await t('privateChoreo: aktív mutató csak létező revízióra', assertFails(adm.ref(`${B}/activeRevision`).set(R2)));
  await t('privateChoreo: aktív mutató vált', assertSucceeds(adm.ref(`${B}/activeRevision`).set(R)));
  await t('privateChoreo: nem-admin nem vált mutatót', assertFails(u1.ref(`${B}/activeRevision`).set(R)));
  await t('privateChoreo: döntés mentése', assertSucceeds(adm.ref(`${B}/reviews/${R}/s0_b0`).set({ state: 'approved', ts: 1 })));
  await t('privateChoreo: ismeretlen döntés tiltva', assertFails(adm.ref(`${B}/reviews/${R}/s0_b0`).set({ state: 'maybe', ts: 1 })));
  await t('privateChoreo: ismeretlen mező tiltva', assertFails(adm.ref(`${B}/egyeb`).set(1)));
  await t('privateChoreo: gyökér listázás tiltva', assertFails(adm.ref('privateChoreo').get()));
}

// --- privateChoreo: engedély, javaslatkérés, javaslat (videós koreó-javaslat, 2026-12-18)
{ const R = 'a'.repeat(64), B = 'privateChoreo/v1/src_1';
  await t('privateChoreo/perm: admin engedélyez', assertSucceeds(adm.ref(`${B}/perm`).set({ revision: R, rights: 'allowed', firstOne: 0, ts: 1 })));
  await t('privateChoreo/perm: ismeretlen jog tiltva', assertFails(adm.ref(`${B}/perm`).set({ revision: R, rights: 'maybe', ts: 1 })));
  await t('privateChoreo/perm: nem-admin nem engedélyez', assertFails(u1.ref(`${B}/perm`).set({ revision: R, rights: 'allowed', ts: 1 })));
  await t('privateChoreo/v1: admin listázhat (shallow)', assertSucceeds(adm.ref('privateChoreo/v1').get()));
  await t('privateChoreo/v1: nem-admin nem listáz', assertFails(u1.ref('privateChoreo/v1').get()));
  await t('privateChoreo/req: admin kér', assertSucceeds(adm.ref('privateChoreo/req/r1').set({ vid: 'x', sids: ['src_1'], beatMs: [0, 500], ts: 1 })));
  await t('privateChoreo/req: nem-admin nem kér', assertFails(u1.ref('privateChoreo/req/r2').set({ vid: 'x', sids: ['src_1'], beatMs: [0, 500], ts: 1 })));
  await t('privateChoreo/draft: nem-admin nem olvas', assertFails(u1.ref('privateChoreo/draft/r1').get()));
  await t('privateChoreo/draft: admin ír + olvas', assertSucceeds(adm.ref('privateChoreo/draft/r1').set({ vid: 'x', draft: [] , ts: 1}).then(() => adm.ref('privateChoreo/draft/r1').get())));
  await t('mocap_idx: koreó-javaslat jelző', assertSucceeds(adm.ref('mocap_idx/r_r1').set({ title: 'Koreó-javaslat', n: 0, bpm: -5, ts: 1 })));
}

// --- cfg/learn/v2: a videófeldolgozás V1/V2 kapcsolója (csak admin, csak logikai érték)
await t('cfg/learn: admin kapcsol', assertSucceeds(adm.ref('cfg/learn/v2').set(false)));
await t('cfg/learn: nem logikai érték tiltva', assertFails(adm.ref('cfg/learn/v2').set('ki')));
await t('cfg/learn: nem-admin nem kapcsol', assertFails(u1.ref('cfg/learn/v2').set(true)));

await env.cleanup(); process.exit(fail ? 1 : 0);
