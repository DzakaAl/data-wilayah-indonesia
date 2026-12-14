import sys,glob,zipfile,re,html,json,collections as C
import xml.etree.ElementTree as T
N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def xlsx(f):
    z=zipfile.ZipFile(f);s=[''.join(t.text or '' for t in i.iter(N+'t')) for i in T.fromstring(z.read('xl/sharedStrings.xml'))]
    for n in sorted(x for x in z.namelist() if x.startswith('xl/worksheets/sheet')):
        for r in T.fromstring(z.read(n)).iter(N+'row'):
            o={}
            for c in r.iter(N+'c'):
                v=c.find(N+'v')
                if v is not None:o[c.get('r')[0]]=s[int(v.text)] if c.get('t')=='s' else v.text
            if o.get('B','').isdigit(): yield [o.get(x,'') for x in 'BCDE']
def load():
    kab={}
    for f in glob.glob('mentah/kab_*.json'):
        for k in json.load(open(f)): kab[k['kode_bps']]=k
    kec={};desa=[]
    for f in sorted(glob.glob('mentah/bps/*.xlsx')):
        for r in xlsx(f):
            if len(r[0])==7: kec[r[0]]=r
            elif len(r[0])==10: desa.append(r)
    pos=set();kosong=[]
    for f in sorted(glob.glob('mentah/pos/*.html')):
        s=open(f,errors='replace').read();n=0
        for x in re.findall(r'<tr[\s\S]*?</tr>',s):
            t=[re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',y))).strip() for y in re.findall(r'<td[^>]*>([\s\S]*?)</td>',x)]
            if len(t)>=6: pos.add(tuple(t[1:6]));n+=1
        if not n: kosong.append(f[-9:-5])
    return kab,kec,desa,pos,kosong
