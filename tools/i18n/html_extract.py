import json,re
from html.parser import HTMLParser
s=open('/home/claude/zk-dance-party/index.html',encoding='utf-8').read()
# a fő szkript előtti rész (fej + markup) és utána
i=s.index("<script>\n'use strict'");j=s.index('</script>',i)
html=s[:i]+s[j+9:]
class P(HTMLParser):
    def __init__(s):super().__init__();s.skip=0;s.out=[];s.stack=[]
    def handle_starttag(s,t,a):
        if t in('script','style'):s.skip+=1
        s.stack.append((t,dict(a)))
        for k,v in a:
            if k in('title','placeholder','aria-label','alt','data-tip','content') and v and re.search(r'[A-Za-zÀ-ž]{2}',v) and not v.startswith(('http','width=','#')):
                if k=='content' and dict(a).get('name') not in('description','apple-mobile-web-app-title','application-name'):continue
                s.out.append(('attr:'+k,v.strip(),s.getpos()[0],dict(a).get('id','')))
    def handle_startendtag(s,t,a):s.handle_starttag(t,a);s.stack.pop();
    def handle_endtag(s,t):
        if t in('script','style'):s.skip-=1
        if s.stack:s.stack.pop()
    def handle_data(s,d):
        if s.skip:return
        t=d.strip()
        if t and re.search(r'[A-Za-zÀ-ž]{2}',t):
            par=s.stack[-1] if s.stack else ('','')
            s.out.append(('text',re.sub(r'\s+',' ',t),s.getpos()[0],(par[0]+'#'+par[1].get('id','')) if par[0] else ''))
p=P();p.feed(html)
seen={};
for k,v,ln,ctx in p.out:
    e=seen.setdefault(v,{'k':v,'kind':'html','n':0,'reg':['html'],'lines':[],'ctx':k+' '+ctx});e['n']+=1;e['lines'].append(ln)
arr=list(seen.values());json.dump(arr,open('html_strings.json','w'),ensure_ascii=False)
print(len(arr),sum(len(e['k']) for e in arr))
for e in arr[:400]:print(e['lines'][0],e['ctx'][:30],'|',e['k'][:90])
