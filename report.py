"""Recompute the reported measurements from a complete JSON record, offline."""
import hashlib
import json
import sys

from bench import load, sha
from compile_speed import FLAGS, HASH, LOCK, REV
from experiment import PLAN
from validate import audit, require


def verify(doc):
    require(doc['patch']==LOCK['intra']==sha('intra.patch'),'changed patch')
    for key in ('ref','intra'):
        build=doc['builds'][key]
        require(build['archive']==HASH and build['revision']==REV and build['flags']==FLAGS,'source pin')
        require(build['patches']==([] if key=='ref' else [doc['patch']]),'patch sequence')
        require(doc['testbench'][key]['status']=='passed' and build['status']=='built','self test')
    require(len(doc['stress']['cases'])==32 and doc['stress']['status']=='identical','stress run')
    for row in doc['stress']['cases']:
        require(row['ref']==row['intra'] and row['status']=='identical','stress difference')
    for name in ('editor','moving'):
        row=doc['hierarchical'][name]
        require(row['ref']==row['intra'],'hierarchical ME difference')
    for scene,preset,n,q,pairs in PLAN:
        item=doc['trials'][scene]
        rec=item['record']
        require((rec['variant'],rec['clip'],rec['preset'],rec['count'],rec['crf'],rec['reps'])==
                ('intra',scene,preset,n,q,pairs),'trial plan')
        require(sha('speed.py')==rec['script'],'timing script')
        require(rec['binaries']=={k:b['binary'] for k,b in doc['builds'].items()},'binary')
        src=item['input']
        require(rec['suite']==src.get('canonical_sha256',src.get('sha256')),'input')
        result=audit(rec)
        check=item['check']
        raw=(json.dumps(rec,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
        require(hashlib.sha256(raw).hexdigest()==check['results_sha256'],'payload record')
        require(check['summary']==result and check['frames']==n,'readback')
        require(check['reader']==sha('validate.py') and len(check['frame_digest'])==64,'reader')
        require(check['ffmpeg']==src['ffmpeg'],'ffmpeg')
        yield scene,rec,result


def render(doc):
    lines=['| Workload | Stock s | Patched s | Elapsed reduction | CPU reduction | Faster pairs |',
           '|---|---:|---:|---:|---:|---:|']
    for name,r,s in verify(doc):
        lines.append(f"| {name} | {r['wall']['stock']:.3f} | {r['wall']['patched']:.3f} | "
                     f"{s['wall']['median']:+.2f}% | {s['cpu']['median']:+.2f}% | "
                     f"{s['wall']['wins']}/{r['reps']} |")
    return '\n'.join(lines)


def work_table(doc,counts):
    lines=['| Workload | Stock calls | Patched calls | Calls avoided |',
           '|---|---:|---:|---:|']
    for scene,rec,_ in verify(doc):
        row=counts[scene]
        require(row['sha256']==rec['observations'][0]['sha256'],'count output')
        require(row['blocks']==120*68*rec['count'],'block count')
        require(row['ref']==12*row['blocks'] and
                row['blocks']<=row['intra']<=row['ref'],'call count')
        lines.append(f"| {scene} | {row['ref']:,} | {row['intra']:,} | "
                     f"{100*(1-row['intra']/row['ref']):.2f}% |")
    return '\n'.join(lines)


if __name__=='__main__':
    doc=load(sys.argv[1] if len(sys.argv)>1 else 'results.json')
    print(render(doc))
    if len(sys.argv)!=2:
        print()
        print(work_table(doc,load(sys.argv[2] if len(sys.argv)>2 else 'work.json')))
