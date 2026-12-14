"""Read the retained streams independently. Do not invoke x265 or use its log metrics."""
import re
import sys
import hashlib
import statistics
from pathlib import Path

from bench import tool, command, load, dump, sha
from inspect_video import inspect
from search import FLAGS


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(record):
    """Recompute paired reductions, including validation of unscored warmups."""
    r = record
    require(r['status'] == 'identical' and r['ranking_eligible'] is False, 'status')
    require(1 <= r['reps'] <= 12, 'trial size')
    v = r['variant']
    require(v in ('zero', 'reuse', 'zero+reuse', 'intra'), 'variant')
    flags = FLAGS.copy()
    flags[flags.index('medium')] = r['preset']
    require(flags == r['flags'], 'flags')
    rows = r['observations']
    require(len(rows) == 2*(1 + r['reps']), 'missing pair')
    digest = rows[0]['sha256']
    require(re.fullmatch('[a-f0-9]{64}', digest) and rows[0]['bytes'] > 0, 'payload')
    for i, x in enumerate(rows):
        require(all(0 < x[m] < 300 for m in ('cpu','wall')), 'invalid duration')
        pair = i // 2
        expected = v if (pair+i)%2 == 0 else 'ref'
        require(x['pair'] == pair and x['name'] == expected and x['warmup'] == (pair == 0), 'order')
        require(x['sha256'] == digest and x['bytes'] == rows[0]['bytes'], 'bytes')
    result = {}
    for metric in ('wall', 'cpu'):
        a, b = [[x[metric] for x in rows[2:] if x['name'] == key] for key in ('ref', v)]
        require(all(0 < t < 300 for t in a+b), 'invalid duration')
        changes = [100*(1-y/x) for x,y in zip(a,b)]
        require(r[metric]['paired_reduction_pct'] == changes, 'pair values')
        require(r[metric]['median'] == statistics.median(changes), 'median')
        require([r[metric][k] for k in ('stock','patched')] ==
                [statistics.median(a),statistics.median(b)], 'raw times')
        result[metric] = {
            'median': statistics.median(changes),
            'wins': sum(x>0 for x in changes),
            'range': [min(changes),max(changes)]
        }
    return result


def decode(ff, path, frames):
    base = [ff,'-nostdin','-hide_banner','-xerror','-err_detect','explode','-threads','2','-i',path]
    _, trace = command(base+['-c','copy','-bsf:v','trace_headers','-f','null','-'],30)
    for key, expected in {'general_profile_idc':2,'general_tier_flag':0,'general_level_idc':123,
                          'vui_num_units_in_tick':1000,'vui_time_scale':50000}.items():
        values = re.findall(r'\b'+key+r'\s+[01]+ = (\d+)',trace)
        require(set(values)=={str(expected)}, key)
    data,log = command(base+['-vf','showinfo','-threads','1','-f','framehash','-'],30)
    meta = inspect(log,sps_fps='50')
    require((meta['width'],meta['height'],meta['frames'],meta['profile'],meta['pix_fmt'],
             meta['color_range'],meta['color_space'],meta['color_primaries'],meta['color_transfer']) ==
            (1920,1080,frames,'Main 10','yuv420p10le','tv','bt709','bt709','bt709'), 'stream properties')
    lines = [x.split(',') for x in data.splitlines() if x and not x.startswith('#')]
    require(len(lines)==frames and all(int(x[4])==6220800 for x in lines),'readback')
    return hashlib.sha256(b''.join(bytes.fromhex(x[5].strip()) for x in lines)).hexdigest()


def validate(folder):
    r = load(folder/'results.json')
    summary = audit(r)
    ff = tool('ffmpeg')
    decoded = []
    for name in ('ref',r['variant']):
        stream = folder/(name+'.hevc')
        require(sha(stream) == r['observations'][0]['sha256'], 'modified stream')
        decoded.append(decode(ff,stream,r['count']))
    require(decoded[0]==decoded[1], 'sample mismatch')
    report = dict(results_sha256=sha(folder/'results.json'),ffmpeg=sha(ff),
                  frame_digest=decoded[0],frames=r['count'],summary=summary,reader=sha(__file__))
    dump(folder/'validation.json',report)
    print(folder.name, r['count'], summary, flush=True)


if __name__ == '__main__':
    for item in sys.argv[1:]:
        validate(Path(item))
