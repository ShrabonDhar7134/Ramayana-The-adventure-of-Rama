import sys,glob
from PIL import Image
f=sorted(glob.glob(f'/tmp/play{sys.argv[1]}/*.png'));a=int(sys.argv[2]) if len(sys.argv)>2 else 0;n=int(sys.argv[3]) if len(sys.argv)>3 else 12;f=f[a:a+n];I=[Image.open(x).convert('RGB') for x in f];w,h=I[0].size;c=3;W=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)))
for i,x in enumerate(I):W.paste(x,(i%c*w,i//c*h))
W.save('/tmp/c%s.png'%sys.argv[1])
