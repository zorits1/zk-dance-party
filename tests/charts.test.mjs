// Slágerlista-építő tesztjei: node tests/charts.test.mjs
import assert from 'assert';
import { secs, usable, pick, globalList, COUNTRIES, TOP_N } from '../tools/charts_build.mjs';
const V = (id, dur, o = {}) => ({ id, snippet: { title: 'T ' + id, channelTitle: 'A' }, contentDetails: { duration: dur, ...(o.cd || {}) }, status: { embeddable: true, privacyStatus: 'public', ...(o.st || {}) } });
assert.equal(secs('PT3M45S'), 225); assert.equal(secs('PT1H2M'), 3720); assert.equal(secs('PT45S'), 45); assert.equal(secs('bad'), 0);
assert(usable(V('aaaaaaaaaaa', 'PT3M30S'), 'HU'));
assert(!usable(V('aaaaaaaaaaa', 'PT30S'), 'HU'), 'túl rövid');
assert(!usable(V('aaaaaaaaaaa', 'PT45M'), 'HU'), 'túl hosszú');
assert(!usable(V('aaaaaaaaaaa', 'PT3M', { st: { embeddable: false } }), 'HU'), 'nem beágyazható');
assert(!usable(V('aaaaaaaaaaa', 'PT3M', { st: { privacyStatus: 'unlisted' } }), 'HU'), 'nem nyilvános');
assert(!usable(V('aaaaaaaaaaa', 'PT3M', { cd: { contentRating: { ytRating: 'ytAgeRestricted' } } }), 'HU'), 'korhatáros');
assert(!usable(V('aaaaaaaaaaa', 'PT3M', { cd: { regionRestriction: { blocked: ['HU'] } } }), 'HU'), 'blokkolt régió');
assert(usable(V('aaaaaaaaaaa', 'PT3M', { cd: { regionRestriction: { blocked: ['US'] } } }), 'HU'));
assert(!usable(V('aaaaaaaaaaa', 'PT3M', { cd: { regionRestriction: { allowed: ['US'] } } }), 'HU'), 'csak más régióban engedett');
const ids = n => Array.from({ length: n }, (_, i) => 'v' + String(i).padStart(10, '0'));
const L = pick([...ids(40).map(i => V(i, 'PT3M')), V('v0000000000', 'PT3M')], 'HU');   // ismétlődő azonosító kiesik
assert.equal(L.length, TOP_N); assert.equal(new Set(L.map(x => x.id)).size, TOP_N);
assert.equal(pick([V('rövid', 'PT3M')], 'HU').length, 0, 'érvénytelen azonosító kiesik');
const G = globalList({ HU: [{ id: 'a' }, { id: 'b' }, { id: 'c' }], AT: [{ id: 'b' }, { id: 'a' }, { id: 'd' }], DE: [{ id: 'b' }, { id: 'e' }] }, 3);
assert.deepEqual(G.map(x => x.id), ['b', 'a', 'e']);   // b: 3 országban; a: 2 országban
assert(COUNTRIES.length >= 50 && new Set(COUNTRIES).size === COUNTRIES.length && COUNTRIES.every(c => /^[A-Z]{2}$/.test(c)));
console.log('charts.test: rendben');
