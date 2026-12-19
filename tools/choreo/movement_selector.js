// Pure selection layer. Use on plan construction, never on a render tick.
const MovementSelector = (() => {
  const sources = ['PRO2','PRO','MOVES2','DANCE','LEARNED'];
  const own = (o,k) => Object.prototype.hasOwnProperty.call(o,k);
  function catalog(libraries, profiles) {
    if (profiles.meta.schema !== 'movement_profiles' || profiles.meta.version !== 1)
      throw Error('Unsupported motion profiles');
    const rows = [], keys = new Set(), aliases = new Map();
    for (const source of sources) for (const m of libraries[source] || []) {
      const key = source + '/' + m.id;
      if (!m.id || keys.has(key)) throw Error('Invalid or duplicate key '+key);
      keys.add(key);
      const measured = source === 'PRO2' || source === 'PRO';
      const profile = measured && own(profiles.moves,m.id) ? profiles.moves[m.id] : null;
      const base = profile ? 'capture/'+profile.base : key;
      if (!aliases.has(base)) aliases.set(base,new Set());
      aliases.get(base).add(m.id);
      if (profile) aliases.get(base).add(profile.base);
      const styles = Object.create(null);
      if (profile) Object.assign(styles,profile.styles);
      else for (const tag of String(m.st || '').split(',')) {
        const [code,value] = tag.trim().split(':');
        if (code) styles[code] = Math.min(100,20*Number(value || 3));
      }
      const role = m.story ? 'story' : m.fin ? 'outro' :
        source === 'PRO2' && m.role ? m.role :
        m.kind === 'f' || m.kind === 'r' ? 'free' : 'main';
      rows.push({source,m,key,base,role,styles,aliases:aliases.get(base)});
    }
    return rows;
  }

  // Explicit host gates are mandatory. Never relax them on a short list.
  function candidates(rows, q) {
    const best = new Map();
    if (!['j','h','p','s'].includes(q.tag) || !q.style || !(q.bpm>0)) return [];
    for (const row of rows) {
      const {source,m,role,styles,base} = row;
      if (role !== (q.role || 'main') || (m.len || 8) !== q.length ||
          !String(m.lv || '').includes(q.tag)) continue;
      if (source === 'LEARNED' && q.approved(m) !== true) continue;
      if ([...row.aliases].some(id => q.banned(id,q.style)) || q.allowed(row,q) !== true) continue;
      if (m.g === 'gJB' || (q.genreBan[q.style] || []).includes(m.g)) continue;
      let fit = styles[q.style] || 0;
      for (const [k,v] of Object.entries(q.related[q.style] || {}))
        fit = Math.max(fit,(styles[k] || 0)*v);
      if (!(fit >= 30)) continue;
      const bpm = m.bpm || m.srcBpm;
      const delta = bpm ? Math.abs(Math.log(bpm/q.bpm)) : 0;
      if (!(delta <= Math.log(1.35))) continue;
      const tempo = bpm ? Math.exp(-.5*(delta/.14)**2) : .65;
      const energy = 1/(1+Math.abs((m.e || 2)-q.energy));
      const count = q.recent ? q.recent.get(base) || 0 : 0;
      if (m.g === 'gFN' && q.novelty !== true) continue;
      const direct = (styles[q.style] || 0) >= 30 && String(m.st || '').split(',').some(t => t.split(':')[0] === q.style);
      const weight = (direct ? 1 : .05) * (fit/100)**2 * tempo * energy * .45**Math.min(3,count);
      if (weight>0 && (!best.has(base) || best.get(base).weight < weight))
        best.set(base,{row,fit,weight});
    }
    return [...best.values()];
  }

  // Sample without replacement; transition scores do not override exclusions.
  function pick(pool, random, used, previous, transition) {
    let total = 0;
    const runners = [];
    for (const x of pool) {
      if (used.has(x.row.base)) continue;
      const w = x.weight * (previous && transition ? transition(previous,x.row) : 1);
      if (!(w>0 && Number.isFinite(w))) continue;
      total += w;
      runners.push([total,x.row]);
    }
    const cut = random()*total;
    for (const [end,row] of runners) if (cut < end) {
      used.add(row.base);
      return row;
    }
    return null;
  }
  // Same hard gates as main selection, plus the caller's section constraints.
  function replacement(rows, query, energyOK, random, used, previous, transition) {
    const pool = candidates(rows,query).filter(x=>energyOK(x.row.m) === true);
    return pick(pool,random,used,previous,transition);
  }
  // Build once when loading data. Unknown or invalid pairs have neutral weight.
  function graph(data, profiles) {
    const neutral = () => 1;
    if (!data || !data.meta || data.meta.schema !== 'catalog_graph' ||
        data.meta.version !== 1 || !data.meta.sourceHash ||
        data.meta.sourceHash !== profiles.meta.sourceHash || !Array.isArray(data.ids) ||
        typeof data.scores !== 'string') return neutral;
    const n = data.ids.length, ix = new Map(), expected = new Set();
    for (const p of Object.values(profiles.moves)) expected.add(p.base);
    if (!n || n !== expected.size || data.scores.length !== 4*Math.ceil(n*n/3)) return neutral;
    for (const id of data.ids) {
      if (!expected.delete(id)) return neutral;
      ix.set('capture/'+id,ix.size);
    }
    let bytes;
    try { bytes = atob(data.scores); } catch (_) { return neutral; }
    if (bytes.length !== n*n) return neutral;
    const weights = Array.from({length:16},(_,i)=>Math.max(.35,Math.min(1.8,Math.exp((i-7)*.22))));
    return (a,b,mirrorA=false,mirrorB=false) => {
      if (!a || !b || a.base === b.base) return 1;
      const i=ix.get(a.base), j=ix.get(b.base);
      if (i===undefined || j===undefined) return 1;
      const packed=bytes.charCodeAt(i*n+j);
      return weights[(packed >> (!!mirrorA === !!mirrorB ? 0 : 4)) & 15];
    };
  }
  return {catalog,candidates,pick,replacement,graph};
})();
if (typeof module !== 'undefined') module.exports = MovementSelector;
