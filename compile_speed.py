"""Build only locked, reviewed patches against a fresh release tree."""
import os,sys,subprocess,zipfile
from pathlib import Path
REV='8a37c0476b0399002f45c371bfafaea1c3176838'
HASH='7b02bde57ba05102dc2a1a77da66cfeb2500018b1494e39e986ac286596e03a0'
FLAGS='-DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_BUILD_TYPE=Release -DHIGH_BIT_DEPTH=ON -DMAIN12=OFF -DENABLE_SHARED=OFF -DENABLE_CLI=ON -DENABLE_TESTS=ON'.split()
from buildenv import clean
from bench import sha,utc,dump
def compile_one(z,name,instrument=None):
    if name not in ('ref','intra'): raise ValueError('build name')
    if sha(z)!=HASH:raise ValueError('source archive')
    d=Path('worktrees')/(name if instrument is None else 'count-'+name)
    d.mkdir(parents=True)
    with zipfile.ZipFile(z) as f:f.extractall(d)
    src=d/('x265-'+REV)
    env=clean()
    info=dict(revision=REV,archive=HASH,flags=FLAGS,patches=[],start=utc(),status='building')
    try:
        with (d/'build.log').open('w') as log:
            def execute(cmd,wd=None):
                subprocess.run(cmd,cwd=wd,env=env,check=True,stdout=log,stderr=subprocess.STDOUT,timeout=150)
            if name!='ref':
                for key in name.split('+'):
                    patch=Path(key+'.patch')
                    if sha(patch)!=LOCK[key]:raise ValueError('patch hash')
                    info['patches'].append(LOCK[key])
                    execute(['git','apply','--no-index',str(patch.resolve())],src)
            expected = ('91f1160c65d3501463830fbbfc7eefdd8f48cb647b0630f8351a81acb2a2c0dc'
                        if name=='ref' else 'b7770489d711613e3dde2f7a3c1ec068a5b834ca7aa57760995e80bcef43e59b')
            if sha(src/'source/encoder/slicetype.cpp')!=expected:
                raise ValueError('unexpected source after patch')
            if instrument is not None:
                instrument(src/'source/encoder/slicetype.cpp')
            execute(['cmake','-S',str(src/'source'),'-B',str(d/'out'),*FLAGS])
            execute(['cmake','--build',str(d/'out'),'-j4'])
        exe=d/'out/x265'
        version=subprocess.check_output([str(exe),'--version'],env=env,stderr=subprocess.STDOUT,text=True,timeout=10)
        if 'version 4.4' not in version or '10bit' not in version: raise ValueError(version)
        info.update(binary=sha(exe),version=version,status='built')
    except BaseException:
        info['status']='failed'
        raise
    finally: dump(d/'build.json',dict(info,end=utc()))
LOCK={'intra':'f86eedf12825f5bd34fdce567101aa767a6b1b31bb338165180d7522975aaf4f'}
if __name__=='__main__':compile_one(Path(sys.argv[1]),sys.argv[2])
