"""Strict FFmpeg-only readback for constant-rate SDR diagnostics."""
import re

def inspect(log, sps_fps=None):
    line=next(x for x in log.splitlines() if 'Video: ' in x)
    codec=re.search(r'Video: (\w+)(?: \(([^)]+)\))?',line)
    fps=sps_fps or re.search(r' ([0-9.]+) fps',line)[1]
    frames=re.findall(r'\] n:\s*(\d+) pts:\s*(-?\d+) pts_time:(\S+).*?fmt:(\w+).*? s:(\d+)x(\d+) i:(\w)',log)
    colours=re.findall(r'color_range:(\w+) color_space:(\w+) color_primaries:(\w+) color_trc:(\w+)',log)
    if not frames or len(colours)!=len(frames) or len(set(colours))!=1: raise ValueError('colour/frame count')
    for i,(n,pts,t,*fmt) in enumerate(frames):
        if int(n)!=i or abs(float(t)-i/float(fps))>.0006 or fmt!=list(frames[0][3:]) or fmt[-1]!='P':
            raise ValueError('format/cadence')
    rng,space,prim,trc=colours[0]
    return dict(codec_name=codec[1],profile=codec[2],level=None,width=int(fmt[1]),height=int(fmt[2]),
                pix_fmt=fmt[0],color_range=rng,color_space=space,color_transfer=trc,color_primaries=prim,
                fps=fps,frames=len(frames))
