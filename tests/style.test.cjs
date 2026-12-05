// Stílus-felismerés benchmark: cím + zenei adatbázis műfaj-címkék (+ BPM) → várt stílus
const fs=require('fs'),vm=require('vm');const src=fs.readFileSync(__dirname+'/../index.html','utf8');
const grab=re=>{const m=src.match(re);if(!m)throw new Error('nincs: '+re);return m[0]};
const code=[grab(/const normBpm=.*\n/),grab(/const KW_STYLE=\[[\s\S]*?\]\];\n/),grab(/function kwStyle[^\n]*\n/),grab(/function genreStyle[\s\S]*?return best}\n/),grab(/function refineEDM[\s\S]*?return'Techno'}\n/),grab(/function fineStyle[\s\S]*?return fin\('Pop','alap',\.2\)}\n/)].join('\n');
const ctx={};vm.createContext(ctx);vm.runInContext(code+';this.fineStyle=fineStyle;',ctx);
const C=[ // [cím, műfajok, bpm, várt]
['Michael Jackson – Thriller',['Pop','Dance'],118,'Pop'],['Calvin Harris – Summer',['Dance','Electronic'],128,'House'],['Dua Lipa – Levitating',['Pop','Dance'],103,'Pop'],
['Imagine Dragons – Believer',['Alternative','Rock'],125,'Rock'],['Coldplay – Higher Power',['Alternative','Pop'],118,'Pop'],['Tame Impala – Lost In Yesterday',['Alternative','Indie Pop'],90,'Pop'],
['Glass Animals – Heat Waves',['Alternative','Indie Pop'],81,'Pop'],['Pendulum – Witchcraft',['Drum & Bass','Electronic'],174,'Drum & Bass'],['Fisher – Losing It',['Dance','House'],125,'House'],
['Eminem – Lose Yourself',['Hip-Hop/Rap'],171,'Hip-hop / Rap'],['Travis Scott – Sicko Mode',['Hip-Hop/Rap','Trap'],155,'Trap'],['Bad Bunny – Titi Me Preguntó',['Latin','Reggaeton'],107,'Latin / Reggaeton'],
['AC/DC – Highway to Hell',['Rock','Hard Rock'],116,'Rock'],['Metallica – Enter Sandman',['Metal'],123,'Metal'],['ABBA – Dancing Queen',['Pop','Disco'],101,'Disco / Funk'],
['Mark Ronson – Uptown Funk',['Pop','Funk'],115,'Pop'],['Daft Punk – One More Time',['Dance','Electronic'],123,'House'],['The Weeknd – Blinding Lights',['Pop','Synth-pop'],171,'Pop'],
['Avicii – Levels',['Dance','Electronic'],126,'House'],['Kygo – Firestone',['Dance','Electronic','Pop'],113,'Deep House'],['David Guetta – Titanium',['Dance','Pop'],126,'Pop'],
['Ed Sheeran – Shape of You',['Pop','Singer/Songwriter'],96,'Pop'],['Lady Gaga – Bad Romance',['Pop','Dance'],119,'Pop'],['Arctic Monkeys – Do I Wanna Know',['Alternative','Indie Rock'],85,'Rock'],
['Kesha – Tik Tok',['Pop','Dance-Pop'],120,'Pop'],['Little Mix – Shout Out to My Ex',['Pop'],126,'Pop'],['Baby Shark Dance',['Children\'s Music'],115,'Gyerekdal'],
['Rammstein – Du Hast',['Metal','Industrial'],92,'Metal'],['Chubby Checker – The Twist',['Rock & Roll','Oldies'],160,'Retro'],['Tiësto – The Business',['Dance','Electronic'],120,'House'],
['Lizzo – About Damn Time',['Pop','R&B/Soul'],110,'Pop'],['Doja Cat – Say So',['Pop','Disco'],111,'Pop'],['Beyoncé – Crazy in Love',['R&B/Soul','Pop'],99,'R&B'],
['Kerri – Pop Dance Hit',['Dance Pop','Electropop'],122,'Pop'],['Fall Out Boy – Sugar We\'re Goin Down',['Alternative','Pop Punk'],130,'Rock'],['Bomba Estéreo – Fuego',['Alternative','Latin Alternative'],100,'Latin / Reggaeton']];
let bad=0;for(const[t,g,b,want]of C){const r=ctx.fineStyle({title:t,meta:{genres:g,bpm:b,year:2015}});const ok=r.style===want;if(!ok){bad++;console.log('✘',t,'→',r.style,'(várt:',want+')')}}
console.log((C.length-bad)+'/'+C.length+' helyes');if(bad>2)process.exit(1);
