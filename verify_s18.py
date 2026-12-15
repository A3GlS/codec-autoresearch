"""Audit recorded S18 data without running any code from the ZIP."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from statistics import median
import json,csv
def check(v):
    if not v: raise ValueError('S18 evidence mismatch')
def verify():
    root=Path(__file__).resolve().parent
    p=root/'S18-evidence.zip'
    check(sha256(p.read_bytes()).hexdigest()=='8a1ab4b04e87689c4af777b9bd8422b106fd9129b16a3fb7f76b9f9942056a7e')
    with ZipFile(p) as z:
        manifest=z.read('SHA256SUMS').decode().splitlines()
        check(len(manifest)==209 and len(z.namelist())==210)
        for line in manifest:
            h,n=line.split('  ',1)
            check(sha256(z.read(n)).hexdigest()==h)
        for f in ('arm-half.patch','weighted-rows-v2.patch','q16.patch','S11-taps.patch'):
            prefix='04-Mac/' if f.startswith(('arm','weighted')) else '03-small-gains/Q16-benchmark/kit/'
            check(z.read(prefix+f)==(root/f).read_bytes())
        get=lambda n:z.read('04-Mac/'+n).decode()
        check(get('status').splitlines()==[d+' '+s for d in ['8','12','multi','10'] for s in ['start','ok']])
        check('12416 comparisons passed' in get('rowrun.txt'))
        check('14400 cases passed' in get('direct.txt'))
        proof=json.loads(z.read('01-S17/arm/portable_proof.json'))
        check(proof['states']==67012639 and proof['errors']==0)
        for k in ('river','stream'):
            r=json.loads(get('live.json'))[k]
            check(r['frames']==150 and len(r['counts'])==6 and min(r['counts'])>0)
            check(r['output']==json.loads(get(k+'.json'))['builds']['stock']['stream'])
        smoke=json.loads(get('smoke.json'))
        check({(r['depth'],r['preset']) for r in smoke}=={(d,m) for d in ['8','10','12'] for m in ['veryfast','ultrafast']})
        check(all(len(set(r['hashes']))==1 and len(r['hashes'])==2+(r['depth']=='10') for r in smoke))
        for name,ids in [('rect',[15,7,13,19,23]),('square',[8,16,32,64])]:
            rows=list(csv.reader(get(name+'.csv').splitlines()))
            check(len(rows)==130*len(ids))
            groups={}
            for i,row in enumerate(rows):
                t,w,o,j,b,x,y=map(int,row)
                check((t,w,o,j)==(i//(65*len(ids)),ids[(i//65)%len(ids)],(i//13)%5,i%13-1))
                check(b in (0,1) and min(x,y)>0)
                if j>=0:groups.setdefault((w,o,t),[]).append((b,100*(1-y/x)))
            counts=[0,0,0]
            for w in ids:
                for op in range(5):
                    aa,ab=[groups[w,op,t] for t in (0,1)]
                    check(all(sum(b for b,v in g)==6 for g in [aa,ab]))
                    a,b=[[v for _,v in g] for g in (aa,ab)]
                    noisy=abs(median(a))>2 or median(map(abs,a))>4
                    wins=sum(v>0 for v in b)
                    counts[1 if noisy else 0 if median(b)>=5 and wins>=10 else 2]+=1
                    if w==15 and op==1: print('16x4 Vpp',round(median(b),3),'%',wins,'wins')
            check(counts==([24,1,0] if name=='rect' else [20,0,0]))
            print(name,'signal/noisy/other',counts)
    print('Recorded results checked. No native code or new encodes.')
if __name__=='__main__':verify()
