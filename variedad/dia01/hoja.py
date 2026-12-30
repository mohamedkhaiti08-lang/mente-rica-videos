import sys,glob
from PIL import Image
f=sorted(glob.glob(sys.argv[1]));n=int(sys.argv[3]) if len(sys.argv)>3 else 7
r=-(-len(f)//n);s=Image.new('RGB',(n*270,480*r),(255,150,90))
for i,p in enumerate(f):
  m=Image.open(p).convert('RGBA').resize((270,480));s.paste(m,(i%n*270,i//n*480),m)
s.save(sys.argv[2])
