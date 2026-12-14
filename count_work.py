"""Untimed mechanism check. Run after experiment.py, from the same directory."""
import re
import sys
from pathlib import Path
from compile_speed import compile_one
from bench import dump, load, sha
from experiment import PLAN
from speed import encode


def instrument(path):
    text = path.read_text()
    start = text.index('void LookaheadTLD::lowresIntraEstimate(')
    end = text.index('\n}',start)
    body = text[start:end]
    if body.count('cost = satd(') != 5:
        raise ValueError('unexpected call sites')
    body = body.replace('{','{\n    unsigned long long calls = 0;',1)
    body = body.replace('cost = satd(', '++calls; cost = satd(')
    body += '\n    fprintf(stderr, "WORK %d %llu\\n", widthInCU * heightInCU, calls);'
    path.write_text('#include <stdio.h>\n' + text[:start] + body + text[end:])


def main(archive):
    out = Path('runs/count')
    out.mkdir()
    counts = {}
    for key in ('ref','intra'):
        compile_one(archive,key,instrument)
        exe = Path('worktrees/count-'+key+'/out/x265')
        for scene,preset,n,q,_ in PLAN:
            rec = load(Path('runs/speed/intra-'+scene+'/results.json'))
            src = Path('fixtures/'+scene+'.yuv')
            if sha(src) != rec['suite']:
                raise ValueError(scene)
            stream = out/(key+'.hevc')
            log = out/(key+'-'+scene+'.log')
            encode([str(exe),'--input',str(src),'--frames',str(n),*rec['flags'],
                    '--crf',str(q),'-o',str(stream)],log,60)
            digest = sha(stream)
            if digest != rec['observations'][0]['sha256']:
                raise ValueError('changed output')
            rows = re.findall(r'WORK (\d+) (\d+)',log.read_text())
            blocks = sum(int(a) for a,b in rows)
            calls = sum(int(b) for a,b in rows)
            if len(rows)!=n or not blocks or not blocks<=calls<=12*blocks:
                raise ValueError((scene,len(rows),n,blocks,calls))
            if key=='ref':
                if calls!=12*blocks:
                    raise ValueError('stock path')
                counts[scene]=dict(blocks=blocks,sha256=digest)
            if counts[scene]['blocks']!=blocks:
                raise ValueError('different block counts')
            counts[scene][key]=calls
            print(key,scene,blocks,calls,flush=True)
            dump(out/'work.json',counts)


if __name__=='__main__':
    main(Path(sys.argv[1]))
