from bench import sha, dump, tool, command
from pathlib import Path
from inspect_video import inspect
import sys
SOURCE='17dfe6e9154647ab7bb1942227d1a38cdcde2f3afc00bc75684b62c9abc24e39'
def prepare(src):
    if sha(src)!=SOURCE: raise ValueError('unexpected original')
    out=Path('fixtures/river.yuv')
    ff=tool('ffmpeg')
    args=['-nostdin','-xerror','-threads','2','-filter_threads','1','-i',src,'-an','-vf',
          'trim=end_frame=250,showinfo,format=yuv420p10le','-fps_mode','passthrough','-f','rawvideo',str(out)]
    _,err=command([ff,*args],log=out.with_suffix('.log'))
    meta=inspect(err)
    if meta['frames']!=250 or meta['fps']!='50' or out.stat().st_size!=1920*1080*3*250: raise ValueError(meta)
    args[args.index(src)]='Misty_river.webm'
    dump(out.with_suffix('.json'),dict(id='river',group='digitura-misty-river',category='water/mist',
         split='development only, lossy 50fps transcode',author='Digitura',license='https://creativecommons.org/publicdomain/zero/1.0/',
         page='https://commons.wikimedia.org/wiki/File:Misty_river.webm',source='https://upload.wikimedia.org/wikipedia/commons/3/3d/Misty_river.webm',
         original=SOURCE,properties=meta,first=0,count=250,chroma_location='unspecified',hdr=False,
         canonical='yuv420p10le',canonical_sha256=sha(out),ffmpeg=sha(ff),command=args))
if __name__=='__main__': prepare(sys.argv[1])
