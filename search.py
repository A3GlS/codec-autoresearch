import resource
REF='f45c7fa43bcd782d24ba9e55550dec5d8a2222a79d3f4fa20ea8565f3c48146c'
FLAGS='--input-depth 10 --input-res 1920x1080 --fps 50 --preset medium --profile main10 --pools 3 --frame-threads 1 --keyint 100 --min-keyint 100 --no-open-gop --no-scenecut --vbv-maxrate 20000 --vbv-bufsize 20000 --level-idc 4.1 --no-high-tier --hrd --colorprim bt709 --transfer bt709 --colormatrix bt709 --range limited --no-info --no-progress'.split()
def limits():
    resource.setrlimit(resource.RLIMIT_CPU,(100,100))
    resource.setrlimit(resource.RLIMIT_FSIZE,(24000000,24000000))
