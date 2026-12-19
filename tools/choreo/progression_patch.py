"""Generate a reviewable patch for Claude's #155 host. Never write the host file."""
import difflib
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]


def render(html):
    module = (ROOT / 'tools/choreo/progression.js').read_text(encoding='utf8').strip()
    old_key = "useProgression9({level})?'df9'"
    new_key = "useProgression9({level})?(['junior','senior'].includes(level)?'df9js':'df9')"
    if 'function clipTime9(' in html:
        # Only upgrade the exact #156 module. Preserve unrelated host changes.
        start = html.index('// ASTRA-009. Companion')
        end = html.index('function useProgression9(', start)
        previous = html[start:end].strip()
        if (hashlib.sha256(previous.encode()).hexdigest() == 'e6b0dcb239a245a802314e70cbfecb33c644665bab625645d4b6b7546e3dd9e5'
                and html.count(old_key) == 1 and html.count(previous) == 1):
            html = html.replace(previous, module).replace(old_key, new_key)
        if html.count(new_key) != 1:
            raise ValueError('Unexpected progression plan key')
        if module not in html or 'function progressionHost9(' not in html:
            raise ValueError('Different ASTRA-009 integration already present')
        return html

    def change(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise ValueError('Expected exactly one #155 anchor: ' + old[:75])
        html = html.replace(old, new)

    entry = 'function buildChoreo1(a){'
    change(entry, module + '\n' + BRIDGE + '\n' + entry +
           'if(useProgression9(a))return progressionHost9(a);')
    change('function buildChoreo0({vid,bpm,t0,duration,energy,level,style,chz,map})',
           'function buildChoreo0({vid,bpm,t0,duration,energy,level,style,chz,map,alt})')
    change('return buildPro({vid,bpm,t0,duration,energy,level,style,chz})',
           'return buildPro({vid,bpm,t0,duration,energy,level,style,chz,alt})')
    change('function segCyc3(ch,s,t){const lb=(t-s.start)/s.bd;',
           'function segCyc3(ch,s,t){const lb=clipTime9(s,(t-s.start)/s.bd);')
    change('function segRot(ch,s,t){let m=s.m,l=(t-s.start)/s.bd+',
           'function segRot(ch,s,t){let m=s.m,l=clipTime9(s,(t-s.start)/s.bd)+')
    change("(diffOn({level})?'df1':'')", "(useProgression9({level})?'df9':diffOn({level})?'df1':'')")
    change('örökliif(!learnApproved(m))','örökli\n        if(!learnApproved(m))')
    # Never replace verified raw / designed / simplified tracks with ambiguous ID lookups.
    change('const R=pl.s.map(a=>{const m=moveById(a[1],code,tag);', '''const verified9=!!ch.progression9;
      const R=pl.s.map((a,i)=>{
        const fresh=verified9&&ch.segs[i];
        if(verified9&&(!Array.isArray(a)||pl.s.length!==ch.segs.length||!fresh||
          a[1]!==fresh.m.id||a[0]!==+fresh.start.toFixed(3)||a[3]!==+fresh.bd.toFixed(4)||
          !!a[2]!==!!fresh.mir||!!a[7]!==!!fresh.free||a[4]!==(fresh.sec||'')||a[5]!==(fresh.off||0))){
          bad++;return null
        }
        const m=verified9?fresh.m:moveById(a[1],code,tag);''')
    change("return{start:a[0],m,mir:!!a[2],bd:a[3],sec:a[4]||'',off:a[5]||0,nm:a[6]||undefined,free:!!a[7]}",
           "return verified9?{...fresh}:{start:a[0],m,mir:!!a[2],bd:a[3],sec:a[4]||'',off:a[5]||0,nm:a[6]||undefined,free:!!a[7]}")
    change('if(VARI&&ch&&!ch.custom&&!ch.torna&&a&&a.level', 'if(VARI&&ch&&!ch.diffFail&&!ch.custom&&!ch.torna&&a&&a.level')
    return html.replace(old_key, new_key)


BRIDGE = r"""
function useProgression9(a){
  return diffOn(a)&&!!Difficulty.targets[a.level]&&qs.get('progression')!=='0'&&
    (CMODE!=='dc'||a.level==='kid')&&CMODE!=='oct23'&&!qs.has('oldchoreo')&&!qs.has('designed')&&PRO2.length>20;
}
function progressionHost9(a){
  const force=window.__zkDiffForce;
  let ch=null;
  try{ch=buildChoreo9(a)}catch(e){console.warn('ASTRA-009',e)}
  if(ch&&(ch.custom||ch.torna||ch.segs.some(s=>s.own)))return ch;
  if(ch&&!force){ch.progression9=true;return ch}
  // Preserve the host's ordered fallback chain. Never hand off an unchecked plan.
  if(!ch){ch=buildChoreo0(a);if(!ch)return null;trimQuiet(ch,a)}
  ch.noLive=true;
  const code=ch.code||STY2[normStyle(a.style)]||'pop';
  const banned=id=>adminBanned(id,code)||MOVEBAN[id]?.all||MOVEBAN[id]?.codes?.[code];
  for(const mode of ['simple','basic']){
    if(force==='fail'||(force==='basic'&&mode==='simple'))continue;
    const trial={...ch,segs:ch.segs.map(s=>({...s}))};
    DIFF_POOL.set(trial,DIFF_POOL.get(ch)||[]);
    try{
      const out=diffFallback(trial,a,mode);
      if(!out)continue;
      const audit=Difficulty.audit(out.segs,a.level);
      if(!audit.beats||audit.above||audit.unknown||audit.longest>(a.level==='profi'?48:24))continue;
      if(out.segs.some(s=>banned(s.m.id)||banned(moveBase(s.m))||!learnApproved(s.m)))continue;
      out.progression9=true;
      return out;
    }catch(e){console.warn('ASTRA-009 fallback',mode,e)}
  }
  const rejected=Difficulty.audit(ch.segs,a.level);
  ch.diffFail={above:rejected.above,unknown:rejected.unknown,unresolved:1};
  ch.diffBlocked=ch.diffFail;
  return ch;
}
"""


if __name__ == '__main__':
    source = (ROOT / 'index.html').read_bytes().decode('utf8')
    result = render(source)
    if sys.argv[1:] == ['--preview']:
        sys.stdout.write(result)
    elif not sys.argv[1:]:
        sys.stdout.writelines(difflib.unified_diff(source.splitlines(True), result.splitlines(True),
                                                  fromfile='a/index.html', tofile='b/index.html'))
    else:
        raise SystemExit('Usage: python tools/choreo/progression_patch.py [--preview]')
