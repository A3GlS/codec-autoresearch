"""Read both frozen releases as data. No dependencies or network access."""
import hashlib
import json
from pathlib import Path
from statistics import median
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent

def need(ok, message):
    if not ok:
        raise ValueError(message)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def blocks(data, directional):
    groups = {}
    for line in data.decode().splitlines():
        row = list(map(int,line.split(',')))
        axis = row.pop(0) if directional else -1
        w,h,reps,ab,i,first,a,b = row
        need(first in (0,1) and min(a,b)>0 and reps==12000000//(w*h),'invalid batch')
        groups.setdefault((w,h,axis,ab),[]).append((i,first,100*(1-b/a)))
    widths = [8,16,32,63,13]+([31,62] if directional else [])
    need(len(groups)==len(widths)*(8 if directional else 2),'group count')
    for w in widths:
        h=5 if w==13 else w
        for axis in (range(4) if directional else [-1]):
            aa,ab=[groups[w,h,axis,k] for k in (0,1)]
            for g in (aa,ab):
                need([x[0] for x in g]==list(range(-1,12)) and sum(x[1] for x in g[1:])==6,'schedule')
            a,b=[[x[2] for x in g[1:]] for g in (aa,ab)]
            valid=abs(median(a))<=2 and median(map(abs,a))<=4
            wins=sum(x>0 for x in b)
            state='noisy' if not valid else ('signal' if median(b)>=5 and wins>=10 else 'miss')
            print(f'{w}x{h} {"all" if axis<0 else axis}  {median(b):+.2f}%  {wins}/12  {state}')

def x86(z,phase):
    def read(name):
        return json.loads(z.read(f'x265-S09-x86/runs/{phase}/{name}.json'))
    c,r,d=map(read,['commit','reveal','rows'])
    need(c['pairs']==8 and c['frames']==96 and not c['ranking_eligible'],'scope')
    key=r['key']
    H=lambda s:digest(s.encode())
    need(H(key)==c['key_digest'],'unblinding')
    a,b=('K','Q') if int(H('arm:'+key),16)%2 else ('Q','K')
    need(r['arms']=={a:'ref',b:'ref' if phase=='calibration' else 's08'},'labels')
    flip=sorted(range(1,9),key=lambda i:H('order:'+key+':'+str(i)))[:4]+[0]
    rows=d['rows']
    need(len(rows)==18 and len(set(d['readback'].values()))==1,'readback')
    for j,x in enumerate(rows):
        i=j//2
        label=(a,b)[(j%2) ^ int(i in flip)]
        need((x['label'],x['pair'],x['warmup'],x['exit'])==(label,i,i==0,0),'order')
        need(x['sha256']==rows[0]['sha256'] and x['size']==rows[0]['size']>0,'stream')
    for metric in ['wall','cpu']:
        base,test=[[x[metric] for x in rows[2:] if x['label']==label] for label in (a,b)]
        dif=[100*(1-y/x) for x,y in zip(base,test)]
        print(f'x86 {phase} {metric} {median(dif):+.2f}% {sum(v>0 for v in dif)}/8')
    return rows[0]['sha256']

def main():
    for row in (ROOT/'S09-SHA256SUMS').read_text().splitlines():
        h,name=row.split('  ',1)
        need(Path(name).name==name and digest((ROOT/name).read_bytes())==h,name)
    with ZipFile(ROOT/'S09-ARM.zip') as z:
        need(z.read('s09/kit/s09-arm.patch')==(ROOT/'S09-ARM.patch').read_bytes(),'arm patch')
        for name,src,axis in [('blocks','micro',False),('directions','directions',True)]:
            data=(ROOT/f'S09-{name}.csv').read_bytes()
            need(data==z.read(f's09/{src}.csv'),name)
            blocks(data,axis)
        for test in ['default-AA','diagnostic-AA','default-river','default-editor','default-stream','default-off']:
            rec=json.loads(z.read(f's09/trials/{test}/record.json'))
            rows=rec['rows']
            need(len(set(x['stream'] for x in rows))==1,'arm stream')
            need(len(rows)==(10 if test.endswith(('AA','off')) else 14),'arm count')
            for m in ['wall','cpu']:
                a,b=[[x[m] for x in rows[2:] if x['label']==k] for k in 'AB']
                v=median(100*(1-y/x) for x,y in zip(a,b))
                need(v==rec['summary'][m][0],'arm median')
                print(f'{test} {m} {v:+.2f}%')
    with ZipFile(ROOT/'S09-x86.zip') as z:
        need(z.read('x265-S09-x86/sao.patch')==(ROOT/'S08-AVX2.patch').read_bytes(),'x86 patch')
        need(x86(z,'calibration')==x86(z,'treatment'),'different x86 payload')

if __name__=='__main__':
    main()
