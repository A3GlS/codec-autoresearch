"""Exercise hierarchical ME at full resolution. Small inputs disable it."""
from pathlib import Path
from bench import dump,sha,tool
from search import FLAGS
from speed import encode
from validate import decode,require


def main():
    d=Path('runs/intra-hierarchical')
    d.mkdir(parents=True)
    r={}
    for scene in ['editor','moving']:
        src=Path('fixtures')/(scene+'.yuv')
        data={}
        for key in ['ref','intra']:
            exe=Path('worktrees')/key/'out/x265'
            dest=d/f'{scene}-{key}.hevc'
            log=dest.with_suffix('.log')
            encode([str(exe),'--input',str(src),'--frames','32',*FLAGS,'--crf','22','--hme','-o',str(dest)],log,30)
            require('disabling hme' not in log.read_text().lower(),'inactive HME')
            data[key]=sha(dest)
        require(data['ref']==data['intra'],'different HME streams')
        data['decoded']=decode(tool('ffmpeg'),dest,32)
        r[scene]=data
        dump(d/'results.json',r)
        print(scene,'passed',flush=True)


if __name__=='__main__': main()
