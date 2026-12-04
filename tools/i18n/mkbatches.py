import json,re,os
src=json.load(open('src.json'))
items=[]
for i,(k,c) in enumerate(src['s'].items()):items.append(('s%04d'%i,k,c))
for i,(k,c) in enumerate(src['p'].items()):items.append(('p%03d'%i,k,c))
def hint(k,c):
    if c in('mozdulatnév','mozdulat-tipp','HTML','sablon','NAGYBETŰS felirat'):return {'mozdulatnév':'dance move name','mozdulat-tipp':'dance move tip','HTML':'HTML – keep tags','sablon':'template','NAGYBETŰS felirat':'UPPERCASE on-screen label'}[c]
    if len(k.split())<=3:return 'code: '+re.sub(r'\s+',' ',c)[-60:]
    return ''
B=[];cur=[];n=0
for id,k,c in items:
    cur.append({'id':id,'hu':k,'hint':hint(k,c)});n+=len(k)
    if n>5200 or len(cur)>=170:B.append(cur);cur=[];n=0
if cur:B.append(cur)
for i,b in enumerate(B):json.dump(b,open('batches/b%02d.json'%(i+1),'w'),ensure_ascii=False,indent=0)
json.dump({it[0]:it[1] for it in items},open('ids.json','w'),ensure_ascii=False)
print(len(items),'tétel',len(B),'csomag',[len(b) for b in B])
