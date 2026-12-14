import sys,difflib;sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.')
from baca import *
kab,kec,desa,pos,ks=load()
W={'i':'1','ii':'2','iii':'3','iv':'4','v':'5','vi':'6','vii':'7','viii':'8','ix':'9','x':'10','satu':'1','dua':'2','tiga':'3','empat':'4','lima':'5','enam':'6','tujuh':'7','delapan':'8','sembilan':'9','sepuluh':'10'}
k=lambda s:''.join(W.get(w,w) for w in re.findall('[a-z0-9]+',re.sub(r'\(.*?\)','',s.lower()).replace("'",'')))
def kk(s):
    s=s.upper();c=s.startswith('KOTA')
    return (c,k(re.sub(r'^(KABUPATEN|KAB\.?|KOTA)\s+(ADMINISTRASI\s+|ADM\.?\s+)?','',s)).replace('kepulauan','kep'))
PK=C.defaultdict(lambda:C.defaultdict(lambda:C.defaultdict(set)))
for p,d,kc,kb,pr in pos: PK[kk(kb)][k(kc)][k(d)].add(p)
bk={};no=[]
for c,v in kab.items():
    a=kk(v['nama_bps']);b=kk(v['nama_pum'])
    m=a if a in PK else b if b in PK else None
    if m: bk[c]=m
    else: no.append((c,v['nama_bps'],v['nama_pum'],[x[1] for x in difflib.get_close_matches(a[1],[y[1] for y in PK],3,.6) and [(0,z) for z in difflib.get_close_matches(a[1],[y[1] for y in PK],3,.6)]]))

for c,v in (('7503',(False,'pahuwato')),('7309',(False,'pangkajenekep'))):
    if v in PK: bk[c]=v
print('kab tanpa pos',[kab[c]['nama_bps'] for c in kab if c not in bk],'sisa',[x for x in PK if x not in bk.values()])
ROM={'i':'1','ii':'2','iii':'3','iv':'4','v':'5','vi':'6','vii':'7','viii':'8','ix':'9','x':'10'}
def kr(s): return ''.join(ROM.get(w,w) for w in re.sub(r'[^a-z0-9 ]',' ',re.sub(r'\(.*?\)','',s.lower())).split())
hasil=[];st=C.Counter();contoh=C.defaultdict(list)
PR={}
for a in PK:
    PR[a]={'kec':C.defaultdict(set),'semua':C.defaultdict(set)}
    for c in PK[a]:
        for d in PK[a][c]:
            PR[a]['semua'][d].add((c,tuple(sorted(PK[a][c][d]))))
seen={}
for d in desa:
    if d[0] in seen: continue
    seen[d[0]]=1
    b=bk.get(d[0][:4]);r=None;how='tidak ada'
    if b:
        P=PK[b];kn=[kec[d[0][:7]][1],kec[d[0][:7]][3]] if d[0][:7] in kec else [];kc=None
        for n in kn:
            if k(n) in P: kc=k(n);break
        if not kc and kn:
            g=difflib.get_close_matches(k(kn[0]),[x for x in P],2,.85)
            if len(g)==1: kc=g[0]
        nd=[k(d[1]),k(d[3])]
        if kc:
            for n in nd:
                if n in P[kc]: r=P[kc][n];how='persis';break
            if not r:
                for n in nd:
                    g=difflib.get_close_matches(n,list(P[kc]),2,.85)
                    if g and re.findall(r'\d+',n)==re.findall(r'\d+',g[0]) and (len(g)==1 or difflib.SequenceMatcher(None,n,g[0]).ratio()-difflib.SequenceMatcher(None,n,g[1]).ratio()>.05):
                        r=P[kc][g[0]];how='mirip';contoh['mirip'].append((d[1],g[0]));break
        if not r:
            for n in nd:
                o=PR[b]['semua'].get(n)
                if o and len(o)==1 and not kc: r=set(next(iter(o))[1]);how='beda kecamatan';break
        if r and len(r)>1: how='ganda';contoh['ganda'].append((d[1],r));r=None
        if not r and how=='tidak ada': contoh['no'].append((d[0],d[1],kn and kn[0],b[1],kc,kc and len({x for y in P[kc].values() for x in y})))
    st[how]+=1;hasil.append((d,next(iter(r)) if r else '',how))

import csv,os
os.makedirs('data',exist_ok=True)
def tulis(nama,kolom,baris):
    with open(f'data/{nama}.csv','w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(kolom);w.writerows(baris)
    with open(f'data/{nama}.json','w',encoding='utf8') as f:
        f.write('[\n'+',\n'.join(json.dumps({a:b or None for a,b in zip(kolom,r)},ensure_ascii=False) for r in baris)+'\n]\n')
pum=lambda x:'' if x=='0' else x+'0' if re.fullmatch(r'\d\d\.\d',x) else x
prov=json.load(open('mentah/prov.json'))
tulis('provinsi',['kode_bps','kode_kemendagri','nama'],sorted((p['kode_bps'],pum(p['kode_pum']),p['nama_bps']) for p in prov))
tulis('kabupaten',['kode_bps','kode_kemendagri','provinsi_bps','nama'],sorted((c,pum(v['kode_pum']),c[:2],v['nama_bps']) for c,v in kab.items()))
tulis('kecamatan',['kode_bps','kode_kemendagri','kabupaten_bps','nama'],sorted((c,pum(v[2]),c[:4],v[1]) for c,v in kec.items()))
D=sorted((d[0],pum(d[2]),d[0][:7],d[1].strip(),p,how) for d,p,how in hasil)
tulis('desa',['kode_bps','kode_kemendagri','kecamatan_bps','nama','kode_pos'],[r[:5] for r in D])
tulis('desa_tanpa_kode_pos',['kode_bps','kode_kemendagri','kecamatan_bps','nama'],[r[:4] for r in D if not r[4]])
tulis('desa_cocok_mirip',['kode_bps','kode_kemendagri','kecamatan_bps','nama','kode_pos','cara_cocok'],[r for r in D if r[5] in('mirip','beda kecamatan')])
print('provinsi',len(prov),'kabupaten',len(kab),'kecamatan',len(kec),'desa',len(D),'berkode pos',sum(bool(r[4]) for r in D),dict(st))
