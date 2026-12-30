from PIL import Image
I=[Image.open(k+'_fit.png') for k in('rama','laksh','sita')]
I=[m.crop((m.width//3,0,m.width,m.height)).resize((900,int(m.height*1350/m.width))) for m in I];S=Image.new('RGB',(2700,1000));x=0
for m in I:S.paste(m,(x,0));x+=900
for i,k in enumerate(('rama','laksh','sita')):
    t=Image.open(k+'_tex.png')
    for j in(0,1):S.paste(t.crop((j*1280,0,j*1280+1280,1280)).resize((445,445)),(i*900+450*j,500))
S.save('f.png')
