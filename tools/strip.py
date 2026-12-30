import sys,glob;from PIL import Image
for t in sys.argv[1:]:
    f=sorted(glob.glob(f'/tmp/{t}/*.png'));W=Image.new('RGB',(6*320,((len(f)+5)//6)*320))
    for i,x in enumerate(f):W.paste(Image.open(x).resize((320,320)),((i%6)*320,i//6*320))
    W.save(f'/tmp/{t}.png')
