// gyors mérő-futás képernyőkép nélkül: minden képkockán mindkét mód, gazdag mérés
const { open } = require('./harness'); const fs = require('fs');
const seq = process.argv[2], av = process.argv[3], out = process.argv[4], port = +(process.argv[5] || 8780);
(async () => {
  const h = await open({ q: `?lab=${seq}&nogate&force3d&av=${av}`, viewport: { width: 320, height: 360 }, port }), p = h.page;
  let st; for (let i = 0; i < 80; i++) { await p.waitForTimeout(500); st = await p.evaluate(() => window.__zkLab && window.__zkLab.st()); if (st && (st.ready || st.err)) break }
  await p.evaluate(() => window.__zkLab.hold(true)); await p.waitForTimeout(1000);
  const probes = {};
  for (const m of ['A', 'B']) { await p.evaluate(() => window.__zkLab.reset());
    probes[m] = await p.evaluate(([n, m]) => { const o = []; for (let i = 0; i < n - 1; i++)o.push(window.__zkLab.render(i / 30, m, 100000 + i * 1000 / 30)); return o }, [st.n, m]) }
  fs.writeFileSync(out, JSON.stringify({ st, probes })); console.log('kész', seq, probes.A.length); await h.close();
})();
