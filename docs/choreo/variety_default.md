# Változatosság alapból bekapcsolva

Zori döntése, 2026-12-19. Claude az alábbi diffet alkalmazza az index.html fájlra. A TV első indításkor és elérhetetlen tárhely esetén is változatos koreót kér. Csak a kifejezetten mentett KI marad kikapcsolva. A telefon a TV állapotát kapja meg. Ne küldjön induláskor saját alapértéket. A normál játékhoz semmilyen gombnyomás nem kell.

## Alkalmazás

A repó gyökeréből futtatható a specifikációt tartalmazó ágon.

```sh
sed -n '/^```diff$/,/^```$/p' docs/choreo/variety_default.md | sed '1d;$d' | git apply -
```

```diff
--- a/index.html
+++ b/index.html
@@ -3340,3 +3340,3 @@
 const MG={ok:false,off:false,ix:null,S:null,n:0,p:null,v:0};
-/* VÁLTOZATOSSÁG (2026-12-17, kapcsoló, alapból KI): Zori észrevétele – minden dalba szinte ugyanaz a 10–30 lépés kerül. Ok: a választási súly
+/* VÁLTOZATOSSÁG (alapból BE, csak a mentett KI kapcsolja ki): Zori észrevétele – minden dalba szinte ugyanaz a 10–30 lépés kerül. Ok: a választási súly
    (stílus² × tempó-Gauss σ=.07 × sűrűség-Gauss × energia …) olyan éles, hogy egy adott stílus + tempó mellett mindig ugyanaz a néhány mozdulat nyer.
@@ -3349,3 +3349,3 @@
 function jlimSet(on){JLIM=!!on;try{localStorage.setItem('zk_jlim2',JLIM?'1':'0')}catch(e){}}
-let VARI=(()=>{try{return localStorage.getItem('zk_var')==='1'}catch(e){return false}})();
+let VARI=(()=>{try{return localStorage.getItem('zk_var')!=='0'}catch(e){return true}})();
 function variSet(on){VARI=!!on;try{localStorage.setItem('zk_var',VARI?'1':'0')}catch(e){}}
```

## Ellenőrzés

Node alatt az alkalmazás után futtatandó. A kivágott eredeti kódrészleten a javítás után 5/5 eset sikeres.

```js
const assert = require('node:assert/strict');
const src = require('node:fs').readFileSync('index.html','utf8');
const init = src.match(/^let VARI=.*$/m)[0];
const read = new Function('localStorage', init+'\nreturn VARI');
for (const [saved, expected] of [[null,true],['1',true],['0',false],['?',true]]) {
  assert.equal(read({getItem(k){assert.equal(k,'zk_var');return saved}}),expected);
}
assert.equal(read({getItem(){throw Error('disabled')}}), true);
console.log('5/5');
```

Claude ellenőrizze TV és telefon párosításakor a vari=1 állapotot, a tervkulcs v2 utótagját, a mentett kikapcsolást és az újraindítást. A gyerek és a DC mód korábbi kivétele maradjon. A dalonkénti ismétlések méréséhez azonos dalokon, szinten és sorrendben hasonlítsuk össze a két beállítást. Mérjük az egyedi lépések számát és az előző nyolc dal lépéseivel való átfedést.

## Külön következő feladatok

- Astra készíti a közös katalógus sémáját, az azonosítók és források egyeztetését, a mozgásjellemzők alapján számolt stílusillesztést és a lefedettségi mérést. A címkéket ellenőrzött táncpéldákkal kell validálni.
- Claude köti be a közös katalógust a TV és a stúdió választóiba. Az adminisztrátori tiltás, jóváhagyás, korosztály és lejátszhatóság minden útvonalon kötelező.
- Az energyFit 6/12-es cserelistája külön kérdés. A teljes készletre bővítés előtt a stílust és a szintet lazító tartalékágakat is rendezni kell. Az i*7 maradékos választás 7-tel osztható listaméretnél átugrik jelölteket. A frázismodell 12-es keresési szélessége ettől független.
