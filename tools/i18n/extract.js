// A játékos-oldali magyar szövegek kigyűjtése az index.html fő szkriptjéből (acorn AST): literálok, sablonok, összefűzések
const fs = require('fs'), path = require('path');
const NM = path.join(__dirname, '../lb/node_modules');
const acorn = require(NM + '/acorn'), walk = require(NM + '/acorn-walk');
const src = fs.readFileSync('/home/claude/zk-dance-party/index.html', 'utf8');
const lines = src.split('\n'), lineStart = []; { let o = 0; for (const l of lines) { lineStart.push(o); o += l.length + 1 } }
const sOpen = src.indexOf('<script>\n\'use strict\''), code0 = sOpen + '<script>'.length, sClose = src.indexOf('</script>', code0);
const code = src.slice(code0, sClose);
const lineOf = off => { let lo = 0, hi = lineStart.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (lineStart[m] <= off) lo = m; else hi = m - 1 } return lo + 1 };
const L = n => lineOf(code0 + n);
const ADMIN_LINE = +(process.env.ADMIN_LINE || 5921), PHONE_LINE = +(process.env.PHONE_LINE || 5185), TV_LINE = +(process.env.TV_LINE || 2552);
const region = ln => ln >= ADMIN_LINE ? 'admin' : ln >= PHONE_LINE ? 'phone' : ln >= TV_LINE ? 'tv' : 'common';
const HU = /[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]/;
const ast = acorn.parse(code, { ecmaVersion: 'latest', sourceType: 'script', allowReturnOutsideFunction: true });
const out = new Map(), consumed = new Set();
const add = (k, node, kind) => { k = k.replace(/\s+$/,'').replace(/^\s+/,''); if (!k || !/[A-Za-zÀ-ž]{2}/.test(k.replace(/\{\d+\}/g, ''))) return;
  const ln = L(node.start), r = region(ln); const e = out.get(k) || { k, kind, n: 0, reg: new Set(), lines: [], ctx: code.slice(Math.max(0, node.start - 60), node.start).replace(/\s+/g, ' ') }; e.n++; e.reg.add(r); if (e.lines.length < 4) e.lines.push(ln); out.set(k, e) };
const isStr = n => n.type === 'Literal' && typeof n.value === 'string';
const flatPlus = n => n.type === 'BinaryExpression' && n.operator === '+' ? [...flatPlus(n.left), ...flatPlus(n.right)] : [n];
const tplText = (n, ph) => { let s = ''; n.quasis.forEach((q, i) => { s += q.value.cooked; if (i < n.expressions.length) { const e = n.expressions[i]; if (isStr(e)) s += e.value; else s += '{' + (ph.i++) + '}' } }); return s };
const skipCtx = (anc) => { for (let i = anc.length - 2; i >= 0; i--) { const a = anc[i], c = anc[i + 1];
    if (a.type === 'CallExpression' && a.callee.type === 'MemberExpression' && a.callee.object.name === 'console') return true;
    if (a.type === 'BinaryExpression' && /^(===|!==|==|!=|in)$/.test(a.operator)) return true;
    if (a.type === 'SwitchCase' && a.test === c) return true;
    if (a.type === 'Property' && a.key === c && !a.computed) return true;
    if (a.type === 'MemberExpression' && a.property === c) return true;
    if (a.type === 'ImportExpression') return true;
    if (a.type === 'CallExpression' && a.callee.type === 'MemberExpression' && /^(get|set|getItem|setItem|removeItem|querySelector|querySelectorAll|getElementById|includes|startsWith|endsWith|indexOf|split|replace|test|match)$/.test(a.callee.property.name || '') && a.arguments.includes(c) && !(a.callee.property.name === 'replace' && a.arguments[1] === c)) return true;
  } return false };
walk.fullAncestor(ast, (node, st, anc) => {
  if (consumed.has(node)) return;
  if (node.type === 'BinaryExpression' && node.operator === '+') { const p = anc[anc.length - 2]; if (p && p.type === 'BinaryExpression' && p.operator === '+') return;
    const ops = flatPlus(node); if (!ops.some(o => (isStr(o) && HU.test(o.value)) || (o.type === 'TemplateLiteral' && o.quasis.some(q => HU.test(q.value.cooked))))) return;
    if (skipCtx(anc)) { ops.forEach(o => consumed.add(o)); return }
    const ph = { i: 0 }; let s = ''; for (const o of ops) { if (isStr(o)) { s += o.value; consumed.add(o) } else if (o.type === 'TemplateLiteral') { s += tplText(o, ph); consumed.add(o) } else s += '{' + (ph.i++) + '}' }
    add(s, node, 'concat'); return }
  if (node.type === 'TemplateLiteral') { if (!node.quasis.some(q => HU.test(q.value.cooked))) return; const p = anc[anc.length - 2]; if (p && p.type === 'TaggedTemplateExpression') return; if (skipCtx(anc)) return; add(tplText(node, { i: 0 }), node, 'tpl'); return }
  if (isStr(node)) { if (!HU.test(node.value) && !process.env.ALL) return; if (skipCtx(anc)) return; add(node.value, node, 'lit') }
});
const arr = [...out.values()].map(e => ({ ...e, reg: [...e.reg] }));
fs.writeFileSync(process.argv[2] || 'js_strings.json', JSON.stringify(arr, null, 0));
const by = {}; for (const e of arr) for (const r of e.reg) by[r] = (by[r] || 0) + 1;
console.log('összes:', arr.length, by, 'karakter (nem admin):', arr.filter(e => !(e.reg.length === 1 && e.reg[0] === 'admin')).reduce((a, e) => a + e.k.length, 0));
