import fs from 'fs';import * as acorn from 'acorn';import * as walk from 'acorn-walk';import {parse} from 'parse5';
const src=fs.readFileSync(process.argv[2],'utf8');
const HU=/[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]/;
const HUW=/\b(és|vagy|nincs|Nincs|kód|Kód|telefon|Telefon|Kamera|kamera|dal|Dal|tánc|pont|Pont|Mentés|Vissza|Tovább|Indít|Belépés|Kilépés|Igen|Nem|Szia|Kész|Hiba|Ment|Bezár|Mégse|Újra|Profil|Szint|Csapat|Játék|Játékos)\b/;
const out=new Map();const add=(s,ctx,fn)=>{s=s.replace(/\s+/g,' ').trim();if(!s||s.length<2)return;if(!(HU.test(s)||HUW.test(s)))return;if(/^[\w.#\-\[\]=:>,\s()*'"]+$/.test(s)&&!/\s/.test(s)&&!HU.test(s))return;const k=s;const o=out.get(k)||{s:k,n:0,ctx:new Set(),fn:new Set()};o.n++;o.ctx.add(ctx);if(fn)o.fn.add(fn);out.set(k,o)};
const doc=parse(src);
const scripts=[];
function visit(n,inScript){if(n.nodeName==='script'){const t=(n.childNodes||[]).map(c=>c.value||'').join('');scripts.push(t);return}
 if(n.nodeName==='style')return;
 if(n.nodeName==='#text'){add(n.value,'html');return}
 if(n.attrs)for(const a of n.attrs){if(['title','placeholder','aria-label','alt','value','data-tip','content'].includes(a.name))add(a.value,'attr:'+a.name);if(a.name.startsWith('on'))scripts.push(a.value)}
 (n.childNodes||[]).forEach(c=>visit(c));if(n.content)visit(n.content)}
visit(doc);
let perr=0;
for(const s of scripts){let ast;try{ast=acorn.parse(s,{ecmaVersion:'latest',sourceType:'script',allowReturnOutsideFunction:true,locations:false})}catch(e){perr++;continue}
 const anc=[];
 walk.fullAncestor(ast,(node,st,ancestors)=>{
  const fnNode=[...ancestors].reverse().find(a=>a.type==='FunctionDeclaration'||((a.type==='VariableDeclarator')&&a.id&&a.id.name));
  const fn=fnNode?(fnNode.id&&fnNode.id.name):'';
  if(node.type==='Literal'&&typeof node.value==='string'){
    if(/[<][a-z]/i.test(node.value)){ // html snippet: extract text
      node.value.replace(/>([^<>]+)</g,(m,g)=>add(g,'jshtml',fn)); const pre=node.value.split('<')[0];add(pre,'jshtml',fn);const post=node.value.split('>').pop();add(post,'jshtml',fn);
      node.value.replace(/(?:title|placeholder|aria-label)="([^"]+)"/g,(m,g)=>add(g,'jsattr',fn));
    } else add(node.value,'js',fn)}
  if(node.type==='TemplateLiteral'){const parts=node.quasis.map(q=>q.value.cooked||'');
    const joined=parts.join('{x}');
    if(/[<][a-z]/i.test(joined)){joined.replace(/>([^<>]+)</g,(m,g)=>add(g,'tplhtml',fn));add(joined.split('<')[0],'tplhtml',fn);add(joined.split('>').pop(),'tplhtml',fn);joined.replace(/(?:title|placeholder|aria-label)="([^"]+)"/g,(m,g)=>add(g,'jsattr',fn))}
    else add(joined,'tpl',fn)}
 });
}
const arr=[...out.values()].map(o=>({s:o.s,n:o.n,ctx:[...o.ctx].join(','),fn:[...o.fn].slice(0,4).join(',')}));
fs.writeFileSync(process.argv[3],JSON.stringify(arr,null,1));
console.error('strings',arr.length,'script parse errors',perr,'scripts',scripts.length);
