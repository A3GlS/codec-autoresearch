"""Local paired exact-output trial. No candidate-supplied measurements."""
import os,resource,time,signal,subprocess,sys,math,statistics,threading
from pathlib import Path
from bench import sha,dump,load,utc
from search import REF,FLAGS,limits
def encode(args,log,timeout):
    with log.open('wb') as f:
        with subprocess.Popen(args,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'},stdout=f,stderr=f,
                              stdin=subprocess.DEVNULL,preexec_fn=limits,start_new_session=True) as p:
            def abort():
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
            timer=threading.Timer(timeout,abort)
            timer.start()
            try:
                _,status,usage=os.wait4(p.pid,0)
                p.returncode=os.waitstatus_to_exitcode(status)
                if p.returncode:raise RuntimeError(str(log))
                return usage.ru_utime+usage.ru_stime
            except BaseException:
                if p.returncode is None:abort()
                raise
            finally:timer.cancel()
def trial(variant,clip,preset,count,q,reps,tag):
    import re
    if variant not in ('zero','reuse','zero+reuse','intra') or not re.fullmatch('[a-z0-9-]{1,40}',tag): raise ValueError('unrecognised trial')
    if clip not in ['panel','moving','tiles','river','scroll','editor','slides'] or preset not in ['medium','slow','fast'] or not (1<=reps<=12 and 1<=count<=100 and 12<=q<=36):
        raise ValueError('trial bounds')
    d=Path('runs/speed')/tag
    d.mkdir(parents=True)
    src=Path('fixtures')/(clip+'.yuv')
    digest=sha(src)
    if digest!=(REF if clip=='river' else load(src.with_suffix('.json'))['sha256']):raise ValueError('source mismatch')
    flags=FLAGS.copy()
    flags[flags.index('medium')]=preset
    bins={k:Path('worktrees')/k/'out/x265' for k in ['ref',variant]}
    info={k:sha(v) for k,v in bins.items()}
    for k,v in bins.items():
        if info[k]!=load(v.parents[1]/'build.json')['binary']:raise ValueError('binary')
    r=dict(start=utc(),variant=variant,clip=clip,suite=digest,preset=preset,count=count,crf=q,reps=reps,
           flags=flags,binaries=info,script=sha(__file__),status='running',observations=[],ranking_eligible=False)
    dump(d/'results.json',r)
    stop=time.monotonic()+360
    expected=None
    try:
        for i in range(reps+1):
            order=list(bins)
            if i%2==0:order.reverse()
            for name in order:
                out=d/(name+'.hevc')
                args=[str(bins[name]),'--input',str(src),'--frames',str(count),*flags,'--crf',str(q),'-o',str(out)]
                start=time.monotonic()
                if start>=stop:raise TimeoutError()
                cpu=encode(args,d/f'{i}-{name}.log',min(60,stop-start))
                wall=time.monotonic()-start
                h=sha(out)
                r['observations'].append(dict(pair=i,warmup=i==0,name=name,wall=wall,cpu=cpu,sha256=h,bytes=out.stat().st_size))
                if not out.stat().st_size or h!=(expected or h):raise ValueError('stream mismatch')
                expected=h
                dump(d/'results.json',r)
            print(tag,i,*[round(x['wall'],4) for x in r['observations'][-2:]],flush=True)
        for m in ['wall','cpu']:
            by={k:[x[m] for x in r['observations'] if x['name']==k and not x['warmup']] for k in bins}
            savings=[100*(1-b/a) for a,b in zip(by['ref'],by[variant])]
            r[m]=dict(stock=statistics.median(by['ref']),patched=statistics.median(by[variant]),paired_reduction_pct=savings,median=statistics.median(savings))
        r['status']='identical'
        print(tag,r['wall'],r['cpu'],flush=True)
    except BaseException as e:
        r.update(status='failed',reason=repr(e))
        raise
    finally: dump(d/'results.json',dict(r,end=utc()))
if __name__=='__main__':
    v,c,p,n,q,r,t=sys.argv[1:]
    trial(v,c,p,int(n),int(q),int(r),t)
