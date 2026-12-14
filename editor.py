"""Scripted split editor with a live update region and natural picture in picture."""
from pathlib import Path
from bench import tool,sha,dump,command
from search import REF
def make():
    font='/System/Library/Fonts/Menlo.ttc'
    ff=tool('ffmpeg')
    src=Path('fixtures/river.yuv')
    if sha(src)!=REF:raise ValueError('river')
    out=Path('fixtures/editor.yuv')
    graph=("color=c=0x171E29:s=1920x1080:r=50,drawbox=x=1140:y=0:w=780:h=1080:c=0x242F3D:t=fill,"
           f"drawtext=fontfile={font}:textfile=speed.txt:expansion=none:fontcolor=0xE0EDF4:fontsize=18:line_spacing=7:x=25:y='25-27*floor(n/6)',"
           "drawbox=x=1140:y=0:w=780:h=1080:c=0x242F3D:t=fill,"
           f"drawtext=fontfile={font}:textfile=build.txt:expansion=none:fontcolor=0x99EED2:fontsize=16:line_spacing=5:x=1160:y=25,"
           "drawbox=x=1140:y=600:w=780:h=480:c=0x151D27:t=fill[bg];"
           "[0:v]scale=736:414[v];[bg][v]overlay=1162:632:format=yuv420p10,format=yuv420p10le")
    args=['-v','error','-nostdin','-filter_complex_threads','1','-f','rawvideo','-s','1920x1080','-pix_fmt','yuv420p10le',
          '-framerate','50','-i',str(src),'-filter_complex',graph,'-frames:v','100','-f','rawvideo',str(out)]
    command([ff,*args])
    if out.stat().st_size!=622080000:raise ValueError('size')
    dump(out.with_suffix('.json'),dict(args=args,sha256=sha(out),font=sha(font),ffmpeg=sha(ff),code=sha('speed.txt'),build=sha('build.txt'),river=REF))
if __name__=='__main__':make()
