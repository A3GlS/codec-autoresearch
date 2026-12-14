from pathlib import Path
from bench import command,dump,sha,tool

if __name__ == '__main__':
    ff=tool('ffmpeg')
    font='/System/Library/Fonts/Menlo.ttc'
    out=Path('fixtures/slides.yuv')
    text=['Codec Autoresearch','01   Make a prediction','02   Measure the error','03   Stop at zero','Same bytes. Less work.']
    g='color=c=0x142638:s=1920x1080:r=50'
    for i,t in enumerate(text):
        g+=f",drawtext=fontfile={font}:text={t}:x=160:y={110+190*i}:fontsize={76 if not i else 48}:fontcolor={'0x72F5C3' if not i else 'white'}"
    g+='[bg];color=c=0xFB6F50:s=28x28:r=50[p];[bg][p]overlay=x=100+4*sin(n/6):y=306+190*floor(n/34)+6*cos(n/7),format=yuv420p10le'
    args=['-v','error','-nostdin','-f','lavfi','-i',g,'-frames:v','100','-f','rawvideo',str(out)]
    command([ff,*args])
    if out.stat().st_size!=622080000:raise ValueError('frame count')
    dump(out.with_suffix('.json'),dict(sha256=sha(out),ffmpeg=sha(ff),args=args,font=sha(font)))
