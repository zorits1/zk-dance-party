// teljes képsor + képkockánkénti mérés egy szekvenciához, mindkét módban (A: mai 17 pontos út, B: forgásadat)
const { open } = require('./harness'); const fs = require('fs');
const seq = process.argv[2], av = process.argv[3], out = process.argv[4], port = +(process.argv[5] || 8770);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const h = await open({ q: `?lab=${seq}&nogate&force3d&av=${av}`, viewport: { width: 640, height: 720 }, port }), p = h.page;
  let st; for (let i = 0; i < 80; i++) { await p.waitForTimeout(500); st = await p.evaluate(() => window.__zkLab && window.__zkLab.st()); if (st && (st.ready || st.err)) break }
  if (!st || !st.ready) { console.log('nem indult', st); process.exit(1) }
  await p.evaluate(() => window.__zkLab.hold(true)); await p.waitForTimeout(1500);
  const probes = {};
  for (const m of ['A', 'B']) {
    await p.evaluate(() => window.__zkLab.reset()); probes[m] = [];
    for (let i = 0; i < st.n - 1; i++) {
      const pr = await p.evaluate(([t, m, ms]) => window.__zkLab.render(t, m, ms), [i / 30, m, 100000 + i * 1000 / 30]);
      probes[m].push(pr); await p.screenshot({ path: `${out}/${m}_${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 88 });
      if (i % 200 === 0) console.log(seq, m, i, '/', st.n);
    }
  }
  fs.writeFileSync(`${out}/probes.json`, JSON.stringify({ st, probes }));
  console.log('kész', seq); await h.close();
})();
