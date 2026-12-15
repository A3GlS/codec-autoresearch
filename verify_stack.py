"""Check saved S16 records without extracting or running any archive code."""
from pathlib import Path
import hashlib,json,random,statistics,zipfile
def check(condition):
    if not condition: raise ValueError("Inconsistent evidence")
def digest(data): return hashlib.sha256(data).hexdigest()
def main():
    root=Path(__file__).resolve().parent
    blob=(root/'research-16.zip').read_bytes()
    check(digest(blob)==(root/'research-16.sha256').read_text().split()[0])
    with zipfile.ZipFile(root/'research-16.zip') as z:
        check(len(z.namelist())==len(set(z.namelist())))
        for line in z.read('MANIFEST.sha256').decode().splitlines():
            h,name=line.split('  ',1)
            check(h==digest(z.read(name)))
        def get(p):return json.loads(z.read('evidence/'+p))
        rows=get('matches.json')
        check(len({r['name'] for r in rows})==len(rows)==13 and sum(r['frames'] for r in rows)==381)
        binaries=None
        for k in ['river','stream']:
            ref=next(r for r in rows if r['name']==k+'1080')
            for t in [False,True]:
                a=get('runs/'+k+('/AB.json' if t else '/AA.json'))
                check(a['script']==digest(z.read('evidence/screen_stack.py')))
                check(a['expected']==ref['sha256'] and a['args'][2:]==ref['args'][2:])
                if binaries is None:binaries=a['binary']
                check(a['binary']==binaries and len(set(binaries))==2)
                pairs=['AB','BA']*(4 if t else 3)
                random.Random('M3-stack-'+k+str(t)).shuffle(pairs)
                rr=a['rows']
                check(len(rr)==2*(len(pairs)+1))
                for i,r in enumerate(rr):
                    label=(['BA']+pairs)[i//2][i%2]
                    check((r['label'],r['mode'],r['pair'],r['sha'])==(label,label if t else 'A',i//2,ref['sha256']))
                    check(0<r['wall']<70 and 0<r['cpu']<110)
                ok=True
                med=statistics.median
                for metric in ('wall','cpu'):
                    v=[]
                    for i in range(2,len(rr),2):
                        p={r['label']:r[metric] for r in rr[i:i+2]}
                        v.append(100*(1-p['B']/p['A']))
                    g=[med(x for x,o in zip(v,pairs) if o==s) for s in ('AB','BA')]
                    wins=sum(x>0 for x in v)
                    check(dict(median=med(v),wins=wins,order=g,max_abs=max(map(abs,v)),med_abs=med(map(abs,v)))==a['summary'][metric])
                    ok &= (med(v)>=3 and wins>=7 and min(g)>0) if t else (abs(med(v))<=2 and med(map(abs,v))<=4 and max(map(abs,v))<=8)
                    loo=[med(v[:i]+v[i+1:]) for i in range(len(v))]
                    print(k,'AB' if t else 'AA',metric,round(med(v),3),wins,len(v),
                          'order medians',*[round(x,4) for x in g],
                          'leave-one-out range',round(min(loo),4),round(max(loo),4))
                check(ok==a['passed'])
                if not t:check(ok)
if __name__=='__main__':main()
