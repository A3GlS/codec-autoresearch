"""Bounded local x265 Main10 development screen. Trusted executables only."""
import argparse
import hashlib
import json
import subprocess
import tempfile
import time
from pathlib import Path

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def screen(stock, candidates, source, dest):
    if not 1 <= len(candidates) <= 3 or source.stat().st_size != 320*192*3*18:
        raise ValueError('need 1-3 binaries and 18 frames of 320x192 yuv420p10le')
    bins = [stock, *candidates]
    ids = list(map(sha, bins))
    if len(set(ids)) != len(ids):
        raise ValueError('duplicate binary')
    opts = ('--input-res 320x192 --input-depth 10 --fps 25 --frames 18 --preset medium '
            '--crf 22 --no-info --no-progress --frame-threads 1 --pools none --no-wpp').split()
    with dest.open('x') as log, tempfile.TemporaryDirectory() as work:
        def record(**data):
            print(json.dumps(data), file=log, flush=True)
        raw = Path(work)/'source.yuv'
        raw.write_bytes(source.read_bytes())
        ref = None
        record(binaries=ids, source=sha(raw), options=opts, runner=sha(Path(__file__)))
        for idx, exe in enumerate(bins):
            for order in ('AB','BA'):
                for label in order:
                    which = 0 if label=='A' else idx
                    out = Path(work)/f'{idx}-{order}-{label}.hevc'
                    t = time.monotonic()
                    p = subprocess.run([bins[which].resolve(), *opts, '-o', out, raw],
                                       capture_output=True, timeout=30, check=True)
                    elapsed = time.monotonic()-t
                    if b'encoded 18 frames' not in p.stderr or not out.stat().st_size:
                        raise ValueError('incomplete encode')
                    digest = sha(out)
                    if ref is None:
                        decoded = subprocess.check_output(['ffmpeg','-v','error','-xerror',
                            '-i',out,'-pix_fmt','yuv420p10le','-f','rawvideo','-'],timeout=30)
                        if len(decoded) != raw.stat().st_size:
                            raise ValueError('frame count')
                        record(decoded=hashlib.sha256(decoded).hexdigest())
                        ref = digest
                    record(candidate=idx,order=order,label=label,seconds=elapsed,hevc=digest)
                    if digest != ref:
                        record(stop='stock drift' if which==0 else 'candidate mismatch')
                        raise ValueError('bitstream mismatch')
            record(index=idx,decision='parity only')
        if list(map(sha,bins)) != ids or sha(raw)!=sha(source):
            raise ValueError('inputs changed')
        record(complete=True)
        print('Parity screen complete. No speed score.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('stock','source','dest'):
        p.add_argument(key,type=Path)
    p.add_argument('candidates',nargs='+',type=Path)
    a=p.parse_args()
    screen(a.stock,a.candidates,a.source,a.dest)
