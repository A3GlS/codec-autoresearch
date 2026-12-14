"""Additional exact-output checks. No timing data from this test is scored."""
import subprocess
from pathlib import Path

from bench import dump, sha, tool, load
from speed import encode

SCENES = {
    'flat': 'color=gray:s=320x192:r=25',
    'edges': 'testsrc2=s=320x192:r=25,drawgrid=w=20:h=16:t=1:c=white',
    'cuts': 'testsrc2=s=320x192:r=25,negate=enable=between(n\\,9\\,19)',
    'noise': 'testsrc2=s=320x192:r=25,noise=alls=7:allf=t+u:all_seed=456',
}
MODES = {
    'default': [],
    'hierarchical': ['--hme'],
    'p-only': ['--bframes','0','--no-weightp'],
    'sliced': ['--slices','2'],
    'fast': ['--preset','fast','--crf','28'],
    'slow': ['--preset','slow','--crf','18'],
    'low-delay': ['--tune','zerolatency'],
    'no-asm': ['--no-asm'],
}


def main():
    root = Path('runs/intra-stress')
    root.mkdir(parents=True)
    ff = tool('ffmpeg')
    exe = {k:Path('worktrees')/k/'out/x265' for k in ('ref','intra')}
    results = dict(ffmpeg=sha(ff), script=sha(__file__), binaries={}, cases=[], status='running')
    for k,p in exe.items():
        results['binaries'][k] = sha(p)
        if sha(p) != load(p.parents[1]/'build.json')['binary']:
            raise ValueError('binary changed')
    for scene,graph in SCENES.items():
        src = root/(scene+'.yuv')
        subprocess.run([ff,'-v','error','-nostdin','-f','lavfi','-i',graph+',format=yuv420p10le',
                        '-frames:v','32','-f','rawvideo',src],check=True,timeout=20)
        if src.stat().st_size != 320*192*3*32:
            raise ValueError('bad source')
        for setting,extra in MODES.items():
            args = ['--input',str(src),'--input-depth','10','--input-res','320x192',
                    '--fps','25','--frames','32','--pools','3','--frame-threads','1',
                    '--no-info','--no-progress','--keyint','16',*extra]
            row = dict(scene=scene, mode=setting, input_sha256=sha(src), args=args)
            results['cases'].append(row)
            try:
                for k,p in exe.items():
                    dest = root/f'{scene}-{setting}-{k}.hevc'
                    encode([str(p),*args,'-o',str(dest)],dest.with_suffix('.log'),20)
                    row[k] = sha(dest)
                    if not dest.stat().st_size or row[k] != row['ref']:
                        raise ValueError('bitstream mismatch')
                decoded = subprocess.check_output([ff,'-v','error','-xerror','-threads','2','-i',dest,
                                                   '-f','framehash','-'],timeout=20)
                if sum(x.startswith(b'0,') for x in decoded.splitlines()) != 32:
                    raise ValueError('decode')
                row['status'] = 'identical'
            except BaseException:
                row['status'] = results['status'] = 'failed'
                raise
            finally:
                dump(root/'results.json',results)
    results['status'] = 'identical'
    dump(root/'results.json',results)
    print(len(results['cases']),'paired consistency checks passed')


if __name__ == '__main__':
    main()
