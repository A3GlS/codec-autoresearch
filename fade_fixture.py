import array,sys
def fade(dst,w,h,n):
    # Conservative range keeps the synthetic brightness changes mostly unclipped.
    with open(dst,'wb') as f:
        for frame in range(n):
            a=array.array('H')
            for y in range(h):
                for x in range(w):
                    xx=(x+frame//2)%w
                    texture=((xx*73)^(y*47)^((xx//9+y//7)*101))&511
                    gain=(56,78,92,66)[(frame//2)%4]
                    v=(texture*gain//64)+60+(frame%2)*94
                    a.append(min(1023,v))
            a.extend([512]*(w*h//2))
            if sys.byteorder!='little':a.byteswap()
            f.write(a.tobytes())
