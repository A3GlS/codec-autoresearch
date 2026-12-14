"""Run the complete, fixed x265 4.4 experiment in a clean checkout."""
import subprocess
import sys
from pathlib import Path

from bench import dump, load, sha
from speed import trial
from validate import validate

# Each tuple holds the scene, preset, number of frames, CRF and timed pairs.
PLAN = [
    ('panel', 'medium', 100, 22, 8),
    ('editor', 'medium', 100, 22, 8),
    ('slides', 'medium', 100, 22, 6),
    ('moving', 'medium', 60, 22, 4),
    ('river', 'medium', 60, 22, 4),
    ('tiles', 'slow', 40, 18, 2),
    ('scroll', 'fast', 40, 28, 2),
]


def collect(root, out):
    def read(name):
        return load(root/name)

    results = {
        'builds': {k: read(f'worktrees/{k}/build.json') for k in ('ref','intra')},
        'patch': sha('intra.patch'),
        'testbench': {k: read(f'runs/intra-testbench/{k}.json') for k in ('ref','intra')},
        'stress': read('runs/intra-stress/results.json'),
        'hierarchical': read('runs/intra-hierarchical/results.json'),
        'trials': {},
    }
    for scene,*_ in PLAN:
        directory = f'runs/speed/intra-{scene}'
        results['trials'][scene] = {
            'input': read(f'fixtures/{scene}.json'),
            'record': read(f'{directory}/results.json'),
            'check': read(f'{directory}/validation.json'),
        }
    dump(out,results)


def main(archive, river):
    if any(Path(k).exists() for k in ('runs','worktrees','fixtures')):
        raise SystemExit('Use a fresh checkout to preserve previous records.')
    for args in (['make_speed.py'], ['prepare.py',river], ['editor.py'], ['slide.py'],
                 ['compile_speed.py',archive,'ref'], ['compile_speed.py',archive,'intra'],
                 ['intra_stress.py'], ['intra_primitives.py'], ['intra_hme.py']):
        subprocess.run([sys.executable,*args],check=True,timeout=330)
    for scene,preset,frames,q,reps in PLAN:
        trial('intra',scene,preset,frames,q,reps,'intra-'+scene)
    for scene,*_ in PLAN:
        validate(Path('runs/speed')/('intra-'+scene))
    collect(Path('.'),Path('runs/local.json'))


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('Usage: python3 experiment.py x265-source.zip Misty_river.webm')
    main(*sys.argv[1:])
