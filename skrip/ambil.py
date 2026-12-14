import json,os,sys,time,urllib.request as U,urllib.parse as P
O=sys.argv[1] if len(sys.argv)>1 else 'mentah'
os.makedirs(O+'/bps',exist_ok=True);os.makedirs(O+'/pos',exist_ok=True)
CARI={'1277':'SIDIMPUAN','7309':'PANGKAJENE','7372':'KOTA PARE PARE','7503':'PAHUWATO'};B='https://sig.bps.go.id/api/v1/kode-relasi/';Q='?periode_bps=2025_1&periode_pum=2025'
def get(u,d=None):
    for n in range(5):
        try:
            r=U.Request(u,data=d,headers={'User-Agent':'Mozilla/5.0','Accept':'*/*'})
            with U.urlopen(r,timeout=90) as x: b=x.read()
            time.sleep(1.5);return b
        except Exception as e:
            print('ulang',u,e,flush=True);time.sleep(20*(n+1))
    print('GAGAL',u,flush=True);return None
def save(p,f):
    if os.path.exists(p) and os.path.getsize(p): return open(p,'rb').read()
    b=f()
    if b: open(p,'wb').write(b)
    return b
prov=json.loads(save(O+'/prov.json',lambda:get(B+'provinces'+Q)))
kab=[]
for p in prov: kab+=json.loads(save(f"{O}/kab_{p['kode_bps']}.json",lambda:get(B+'regencies/'+p['kode_bps']+Q)))
print('prov',len(prov),'kab',len(kab),flush=True)
for i,k in enumerate(kab):
    c=k['kode_bps']
    save(f'{O}/bps/{c}.xlsx',lambda:get(B+'download/xlsx?'+P.urlencode({'periode_bps':'2025_1','periode_pum':'2025','view_mode':'regency_full','code':c})))
    save(f'{O}/pos/{c}.html',lambda:get('https://kodepos.posindonesia.co.id/CariKodepos',P.urlencode({'kodepos':CARI.get(c,k['nama_bps'])}).encode()))
    if i%50==0: print(i,k['nama_bps'],flush=True)
print('SELESAI',flush=True)
