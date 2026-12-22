# фоны арен: исходники 2496×1664 (Canva) → assets/a/N.webp, титул t.webp, миниатюры th.webp (10×2 по 192×128)
import sys,os
from PIL import Image
R='/home/claude/k3/bg/raw/';O=sys.argv[1];W=int(sys.argv[2]);Q=int(sys.argv[3]);tot=0
os.makedirs(O,exist_ok=True);S=Image.new('RGB',(1920,256))
for k in [*range(20),'t']:
    im=Image.open(R+('title.jpg' if k=='t' else 'a%02d.jpg'%k)).convert('RGB')
    p=O+'/%s.webp'%k;im.resize((W,W*2//3),Image.LANCZOS).save(p,quality=Q,method=6);n=os.path.getsize(p);tot+=n;print(k,n//1024,end=' | ')
    if k!='t':S.paste(im.resize((192,128),Image.LANCZOS),(k%10*192,k//10*128))
S.save(O+'/th.webp',quality=80,method=6);print('\nминиатюры',os.path.getsize(O+'/th.webp')//1024,'КБ; всего',tot//1024,'КБ')
