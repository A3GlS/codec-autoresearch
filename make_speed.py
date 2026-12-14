from bench import command,sha,dump,tool
from pathlib import Path
graphs={
'panel':'smptebars=s=1920x1080:r=50,drawgrid=w=80:h=40:t=2:c=gray[bg];testsrc2=s=640x360:r=50[v];[bg][v]overlay=160:120',
'moving':'testsrc2=s=1920x1080:r=50',
'tiles':'color=c=0x182230:s=1920x1080:r=50,drawgrid=w=64:h=32:t=1:c=0x7e8e96[bg];testsrc=s=768x432:r=50[v];[bg][v]overlay=x=200+3*n:y=324',
'scroll':'testsrc2=s=2048x1080:r=50,crop=1920:1080:x=2*mod(n*4\\,64):y=0'}
def make():
    Path('fixtures').mkdir(exist_ok=True)
    ff=tool('ffmpeg')
    for k,g in graphs.items():
        p=Path('fixtures')/(k+'.yuv')
        args=['-v','error','-nostdin','-filter_threads','1','-f','lavfi','-i',g+',format=yuv420p10le','-frames:v','100','-f','rawvideo',str(p)]
        command([ff,*args])
        if p.stat().st_size!=622080000:raise ValueError('size')
        dump(p.with_suffix('.json'),dict(graph=g,sha256=sha(p),ffmpeg=sha(ff),args=args))
if __name__=='__main__':make()
