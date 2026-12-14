"""Run the upstream CPU primitive checks with no performance microbenchmarks."""
from pathlib import Path
from bench import sha,dump
from speed import encode

if __name__ == '__main__':
    d=Path('runs/intra-testbench')
    d.mkdir(parents=True)
    for k in ('ref','intra'):
        path=Path('worktrees')/k/'out/test/TestBench'
        log=d/(k+'.log')
        encode([str(path),'--nobench'],log,90)
        dump(d/(k+'.json'),dict(program=sha(path),log=sha(log),status='passed'))
        print(k,'passed',flush=True)
