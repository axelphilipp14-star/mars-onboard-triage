import sys, random, pathlib
from PIL import Image, ImageDraw
root=pathlib.Path(sys.argv[1]); out=sys.argv[2]
classes=["fsg","fse","fss","fsf"]
random.seed(0); n=8; s=160
sheet=Image.new("L",(n*s+90,len(classes)*s),255); d=ImageDraw.Draw(sheet)
for i,c in enumerate(classes):
    fs=sorted(root.glob(f"*/{c}/*.jpg")); pick=random.sample(fs,n)
    d.text((5,i*s+70),c,fill=0)
    for j,f in enumerate(pick): sheet.paste(Image.open(f).convert("L").resize((s,s)),(90+j*s,i*s))
    print(c,len(fs))
sheet.save(out)
