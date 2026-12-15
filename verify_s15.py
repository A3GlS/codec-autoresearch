"""Check the published S15 observations offline, without running archived code."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
LOCK = '2f9aa871adb123906efc8e828544e6be1abbba0b292156d4d3f1b2dcd2062420'

def require(ok, why):
    if not ok:
        raise ValueError(why)

def read():
    path = ROOT / 'S15-upstream-regression.zip'
    require(hashlib.sha256(path.read_bytes()).hexdigest() == LOCK, 'archive changed')
    with ZipFile(path) as z:
        def rows(name):
            return list(map(json.loads, z.read(name).splitlines()))
        return rows('mac.jsonl'), rows('diagnostic.jsonl')

def verify(raw, diag):
    cases = {'fade-64-1-pb', 'fade-64-1-off', 'fade-64-1-p', 'fade-64-1-b',
             'fade-128-1-pb', 'fade-192-2-pb', 'fade-312-3-pb',
             'color-64-1-pb', 'stream-64-1-pb'}
    roles = ('parent', 'weight', 'head')
    require(len(raw) == 108 and len(diag) == 24, 'incomplete evidence')
    for case in sorted(cases):
        cell = [x for x in raw if x['case'] == case]
        require(len({(x['src'], tuple(x['args'])) for x in cell}) == 1, 'different inputs')
        require(all(x['decoded'] == x['recon'] for x in cell), 'decode mismatch')
        for role in roles:
            group = [x for x in cell if x['role'] == role]
            require(sorted(x['i'] for x in group) == [0,1,2,3], 'repetitions')
        fixed = [x for x in cell if x['role'] != 'parent']
        require(len({(x['hevc'],x['decoded']) for x in fixed}) == 1, 'fixed divergence')
        if case in {'fade-64-1-off','fade-128-1-pb'}:
            require(len({x['hevc'] for x in cell}) == 1, 'control divergence')
        print(case, 'distinct parent decodes', len({x['decoded'] for x in cell if x['role']=='parent'}))
    for role in roles:
        for data in (raw,diag):
            require(len({x['exe'] for x in data if x['role']==role})==1, 'build drift')
        for active in (False,True):
            group = [x for x in diag if x['role']==role and x['weighted']==active]
            require(''.join(x['fill'] for x in group)=='0110', 'missing fills')
            require(all(x['writes']==(26 if active else 0) for x in group), 'coverage')
            for key in ('hevc','decoded'):
                for f in '01':
                    require(len({x[key] for x in group if x['fill']==f})==1,'unstable fill')
                changed = len({x[key] for x in group}) > 1
                require(changed == (active and role=='parent'), 'diagnostic outcome')
    print('Verified 108 production and 24 diagnostic records. No new encodes.')

if __name__=='__main__':
    verify(*read())
