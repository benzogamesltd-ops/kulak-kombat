# вырезаем предметы с серого фона: листы 3×2 → assets/s/*.webp с прозрачностью
import cv2,numpy as np,os,sys
R='/home/claude/k3/items/raw/';O='/home/claude/k3/items/out/';os.makedirs(O,exist_ok=True)
N=[['tihiy','barb','babulya','tapki','it','knight'],['admin','roza','student','vahter','izb','tihar'],['diktor','omon','sudya','avtozak','umka','general'],['potato','snow','bubble','ballot','petard','baton'],['drone','para','medkit','mega','slipper','can']]
HOLE={'tihar','avtozak','bubble','para','drone','medkit','diktor','mega','baton'}
SH=set(N[0]+N[1]+N[2])|{'potato'}
def bgfit(im,m):
    h,w=m.shape;ys,xs=np.nonzero(m);k=np.random.default_rng(1).choice(len(ys),min(20000,len(ys)),False);x=xs[k]/w-.5;y=ys[k]/h-.5
    A=np.stack([np.ones_like(x),x,y,x*x,y*y,x*y],1);C,_,_,_=np.linalg.lstsq(A,im[ys[k],xs[k]].astype(np.float32),rcond=None)
    X,Y=np.meshgrid(np.arange(w)/w-.5,np.arange(h)/h-.5);return (np.stack([np.ones_like(X),X,Y,X*X,Y*Y,X*Y],-1)@C).astype(np.float32)
def cut(si,k,name):
    S=cv2.imread(R+f's{si+1}.png');h,w=S.shape[0]//2,S.shape[1]//3;px=44 if name=='slipper' else 0;im=S[(k//3)*h:(k//3+1)*h,max(0,(k%3)*w-px):(k%3+1)*w+px].copy()
    h,w=im.shape[:2];b=np.zeros(im.shape[:2],bool);b[:14]=b[-14:]=True;b[:,:14]=b[:,-14:]=True
    # соседний предмет мог залезть краем: берём только серое
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32);med=np.median(lab[b],0);b&=np.abs(lab-med).sum(-1)<14
    for _ in range(3):
        bg=bgfit(im,b);d=np.linalg.norm(cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)-cv2.cvtColor(np.clip(bg,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32),axis=-1)
        n,l=cv2.connectedComponents((d<7).astype(np.uint8));e=set(np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]])))-{0};b=np.isin(l,list(e))&(d<7)
    # тень под предметом: темнее фона, но того же серого
    dl=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32)-cv2.cvtColor(np.clip(bg,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
    shade=(np.abs(dl[...,1:]).max(-1)<3.2)&(dl[...,0]<0)&(dl[...,0]>-46)
    gx=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.5);g=np.hypot(cv2.Sobel(gx,cv2.CV_32F,1,0),cv2.Sobel(gx,cv2.CV_32F,0,1));soft=shade&(g<9)
    n,l=cv2.connectedComponents((b|soft).astype(np.uint8));e=set(np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]])))-{0};out=np.isin(l,list(e))
    gc=np.full(d.shape,cv2.GC_PR_FGD,np.uint8);gc[out]=cv2.GC_BGD if name in('para','drone') else cv2.GC_PR_BGD;gc[b&(cv2.distanceTransform(b.astype(np.uint8),cv2.DIST_L2,3)>5)]=cv2.GC_BGD;gc[(d>30)&~out]=cv2.GC_FGD
    if name not in('para','drone'):
        cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    fg=((gc==1)|(gc==3)).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(fg);mx=st[1:,4].max();fg=np.isin(l,[i for i in range(1,n) if st[i,4]>mx*.02]).astype(np.uint8)
    if name not in HOLE:
        c,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);fg=np.zeros_like(fg);cv2.drawContours(fg,c,-1,1,-1)
        fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    elif name in('tihar','avtozak','bubble'):fg[(d<11)]=0;fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    if name in HOLE: # мелкие дырки — это не дырки
        n,l,st,_=cv2.connectedComponentsWithStats((1-fg).astype(np.uint8));big={'tihar':1200,'avtozak':900,'bubble':900}.get(name,1500)
        for i in range(1,n):
            if st[i,4]<big:fg[l==i]=1
    a=cv2.GaussianBlur(fg.astype(np.float32),(0,0),1.3);a=np.clip((a-.42)/.46,0,1)
    if name in('para','drone'):a=np.maximum(np.clip((d-5)/14,0,1)*(cv2.dilate(fg,np.ones((5,5),np.uint8))),a*(d>9))
    if name=='drone':a[int(h*.60):][out[int(h*.60):]]=0;ly=int(h*.575);z=dl[ly:,:,0];a[ly:][cv2.GaussianBlur(((z>-44)&(z<7)).astype(np.float32),(0,0),1)>.45]=0;a[int(h*.785):]=0
    col=im.astype(np.float32)
    # убрать серую кайму: цвет у края тянем изнутри
    inner=cv2.erode((a>.98).astype(np.uint8),np.ones((3,3),np.uint8));
    if name not in('para','drone'):
        w1=cv2.GaussianBlur(inner.astype(np.float32),(0,0),3)+1e-4;ex=np.stack([cv2.GaussianBlur(col[...,c]*inner,(0,0),3)/w1 for c in range(3)],-1);t=((a<.98)&(w1>.01))[...,None];col=np.where(t,ex,col)
    if name=='omon': # прозрачный пластик
        q=np.clip((np.abs(dl[...,0])-6)/26,0,1);dk=dl[...,0]<-40;a*=np.where(dk,1,.30+.45*q)
    if name=='izb':
        lum=lab[...,0];gl=(np.abs(dl[...,1:]).max(-1)<5)&(np.abs(dl[...,0])<22);gl=cv2.GaussianBlur(gl.astype(np.float32),(0,0),3);gl[int(h*.40):]*=np.linspace(1,0,h-int(h*.40))[:,None]**3;a*=1-.62*gl
    if name=='umka':a*=.90
    if name=='bubble':
        c,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);f=np.zeros_like(fg);cv2.drawContours(f,c,-1,1,-1);ins=cv2.GaussianBlur((f>fg).astype(np.float32),(0,0),1.2);col=col*(1-ins[...,None]*(1-a[...,None]))+np.array([235,150,60],np.float32)*ins[...,None]*(1-a[...,None]);a=np.maximum(a,ins*.45)
    ys,xs=np.nonzero(a>.05);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;p=4
    y0=max(0,y0-p);x0=max(0,x0-p);y1=min(h,y1+p);x1=min(w,x1+p);o=np.dstack([np.clip(col,0,255),a*255]).astype(np.uint8)[y0:y1,x0:x1]
    H=(512 if name in SH else 384 if name in('para','drone') else 256);s=H/max(o.shape[:2])
    if s<1:
        pm=o.astype(np.float32);pm[...,:3]*=pm[...,3:]/255;pm=cv2.resize(pm,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);al=np.maximum(pm[...,3:],1e-3);pm[...,:3]=np.where(pm[...,3:]>.5,pm[...,:3]*255/al,0);o=np.clip(pm,0,255).astype(np.uint8)
    from PIL import Image
    Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGRA2RGBA)).save(O+name+'.webp',quality=88,alpha_quality=95,method=6);return o
if __name__=='__main__':
    tiles=[]
    for si,row in enumerate(N):
        for k,n in enumerate(row):
            o=cut(si,k,n);print(n,o.shape[1],o.shape[0],os.path.getsize(O+n+'.webp')//1024,'КБ',end=' | ');T=np.zeros((260,260,3),np.uint8);T[:]=(150,60,170) if (si+k)%2 else (60,140,40)
            s=250/max(o.shape[:2]);q=cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(np.float32);y=(260-q.shape[0])//2;x=(260-q.shape[1])//2;A=q[...,3:]/255;T[y:y+q.shape[0],x:x+q.shape[1]]=(q[...,:3]*A+T[y:y+q.shape[0],x:x+q.shape[1]]*(1-A)).astype(np.uint8);tiles.append(T)
    cv2.imwrite('/home/claude/t/items.jpg',np.vstack([np.hstack(tiles[i*6:i*6+6]) for i in range(5)]),[cv2.IMWRITE_JPEG_QUALITY,92]);print()
