# полы арен: бесшовные карты цвета и нормалей (всё сгенерировано)
import numpy as np,cv2,os
from PIL import Image
from scipy.spatial import cKDTree
N=1024;O='/home/claude/k3/build/t/';R=np.random.default_rng(11)
fx=np.fft.fftfreq(N)[:,None]*N;fy=np.fft.fftfreq(N)[None]*N;FR=np.hypot(fx,fy);FR[0,0]=1
def fbm(b=2.,lo=1,hi=400,ax=1.,ay=1.,seed=0):
    r=np.random.default_rng(seed);k=np.hypot(fx*ax,fy*ay);k[0,0]=1;s=np.fft.fft2(r.normal(size=(N,N)))*k**(-b/2)*(k>=lo)*np.exp(-(k/hi)**2);a=np.fft.ifft2(s).real;a-=a.mean();return a/a.std()
def gb(a,s):return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi*FR/N*s)**2*1.0)).real
def nrm(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);return n*.5+.5
def sv(n,A,h,k,q=78):
    A=np.clip(A,0,1);Image.fromarray((A*255).astype(np.uint8)).save(O+'f_'+n+'.webp',quality=q,method=6);Image.fromarray((nrm(gb(h,.7),k)*255).astype(np.uint8)).resize((512,512),Image.LANCZOS).save(O+'fn_'+n+'.webp',quality=74,method=6);print(n,os.path.getsize(O+'f_'+n+'.webp')//1024,os.path.getsize(O+'fn_'+n+'.webp')//1024)
def col(c):c=c.lstrip('#');return np.array([int(c[i:i+2],16)/255 for i in(0,2,4)])
Y,X=np.mgrid[0:N,0:N].astype(float)
def vor(n,jit=.42,seed=1,sx=1.,sy=1.):
    """периодические ячейки: ближайшая, вторая, номер"""
    r=np.random.default_rng(seed);nx,ny=n;gx,gy=np.meshgrid(np.arange(nx),np.arange(ny));px=(gx+.5+(gy%2)*.5+r.uniform(-jit,jit,gx.shape))/nx*N;py=(gy+.5+r.uniform(-jit,jit,gx.shape))/ny*N;P=np.stack([px.ravel()%N,py.ravel()%N],1);T=[];I=[]
    for a in(-1,0,1):
        for b in(-1,0,1):T.append(P+[a*N,b*N]);I.append(np.arange(len(P)))
    T=np.concatenate(T);I=np.concatenate(I);d,i=cKDTree(T).query(np.stack([X.ravel(),Y.ravel()],1),k=2);return d[:,0].reshape(N,N),d[:,1].reshape(N,N),I[i[:,0]].reshape(N,N),len(P)
# асфальт
st=gb(R.normal(size=(N,N)),1.5);st/=st.std();st2=gb(R.normal(size=(N,N)),3.0);st2/=st2.std();big=fbm(2.4,1,40,seed=3);cr=np.abs(fbm(2.6,2,120,seed=4));crack=np.exp(-(cr/.012)**2)*(fbm(3,1,8,seed=5)>.4)
g=.23+.035*st+.030*np.clip(st2-1.1,0,2)-.03*np.clip(-st2-1,0,2)+.028*big;A=np.stack([g*1.0,g*1.0,g*1.03],-1);A*=(1-.65*gb(crack,1.0)[...,None]);h=st*.6+st2*.5-crack*4;sv('asphalt',A,h,.30)
# брусчатка
d1,d2,I,n=vor((11,14),.16,2);e=d2-d1;tone=np.random.default_rng(3).uniform(.72,1.22,n)[I];hue=np.random.default_rng(4).normal(0,1,n)[I];k=np.clip(e/13,0,1);k=k*k*(3-2*k);t=fbm(1.7,3,300,seed=7)
g=(.40+.045*t+.03*st)*tone;A=np.stack([g*(1.02+.03*hue),g,g*(.97-.03*hue)],-1);jo=np.stack([.13+.03*st]*3,-1)*[1.05,1,.9];A=A*k[...,None]+jo*(1-k[...,None]);sv('cobble',A,k*9-(d1/45)**2*3+.35*t,.55)
# гранитные плиты
bw,bh=N/4,N/8;row=np.floor(Y/bh);xo=(X+(row%2)*bw/2)%N;c=np.floor(xo/bw);u=xo%bw;v=Y%bh;e=np.minimum(np.minimum(u,bw-u),np.minimum(v,bh-v));idx=(row*7+c).astype(int);tone=np.random.default_rng(6).uniform(.84,1.12,100)[idx%100];k=np.clip((e-1.5)/4,0,1)
g=(.47+.05*st+.045*np.clip(st2-1,0,2)+.03*big)*tone;A=np.stack([g*1.02,g,g*.985],-1);A=A*k[...,None]+.14*(1-k[...,None]);sv('pavers',A,k*7+.35*st,.5)
# бетон
S=N/2;u=X%S;v=Y%S;e=np.minimum(np.minimum(u,S-u),np.minimum(v,S-v));k=np.clip((e-2)/4,0,1);s_=np.clip(fbm(3.2,1,30,seed=8),-2,2);idx=(np.floor(X/S)+2*np.floor(Y/S)).astype(int);tone=np.array([1,.94,1.05,.97])[idx]
g=(.52+.022*st+.05*s_+.03*fbm(1.5,8,300,seed=9))*tone;A=np.stack([g*1.02,g,g*.96],-1);A*=(1-.5*gb(np.exp(-(np.abs(fbm(2.6,2,120,seed=10))/.010)**2)*(big>.7),1)[...,None]);A=A*k[...,None]+.20*(1-k[...,None]);sv('concrete',A,k*6+.3*st+.4*s_,.4)
# паркет ёлочкой → доски вразбежку
pw=N/8;ph=N/2;c=np.floor(X/pw);yo=(Y+(np.random.default_rng(12).uniform(0,1,8)[(c%8).astype(int)])*N)%N;r_=np.floor(yo/ph);u=X%pw;v=yo%ph;e=np.minimum(np.minimum(u,pw-u),np.minimum(v,ph-v));idx=(c*5+r_).astype(int);tone=np.random.default_rng(13).uniform(.78,1.15,64)[idx%64];off=np.random.default_rng(14).uniform(0,N,64)[idx%64].astype(int)
gr=fbm(1.8,2,400,ax=.12,ay=2.2,seed=15);gr=fbm(1.6,2,420,ax=2.4,ay=.10,seed=15)
gr=gr[(Y.astype(int)+off)%N,(X.astype(int)+off*3)%N];rg=np.sin((gr*1.5+X/pw*5)*3)*.5;k=np.clip((e-.8)/2.2,0,1);b=col('#9a6a3c')[None,None]*(1+.13*gr[...,None]+.05*rg[...,None])*tone[...,None];A=b*k[...,None]+col('#2a180c')*(1-k[...,None]);sv('parquet',A,k*4+.25*gr,.35)
# снег
l=fbm(3.0,2,60,seed=16);f=np.zeros((N,N));
for i in range(46):
    x,y,a=R.uniform(0,N),R.uniform(0,N),R.uniform(-.5,.5)+(i%2)*np.pi;dx=(X-x+N/2)%N-N/2;dy=(Y-y+N/2)%N-N/2;p=dx*np.cos(a)+dy*np.sin(a);q=-dx*np.sin(a)+dy*np.cos(a);f=np.maximum(f,np.clip(1.25-np.hypot(q/15,p/34)**2,0,1)*np.clip(1.2-np.hypot((p)/60,q/30),0,1))
f=gb(f,2.);g=.86+.025*l+.012*st-.10*f;A=np.stack([g*.965,g*.985,g*1.03],-1);sv('snow',A,l*2.2-f*9+.18*st,.5)
# земля с соломой
s1=fbm(2.2,2,200,seed=17);g=.30+.05*s1+.03*st;A=np.stack([g*1.18,g*.90,g*.62],-1);im=(np.clip(A,0,1)*255).astype(np.uint8).copy();hh=np.zeros((N,N),np.float32)
for i in range(2600):
    x,y=R.uniform(0,N,2);a=R.uniform(0,np.pi);L=R.uniform(10,44);c=(col('#c9a55a')*R.uniform(.6,1.15)*255).clip(0,255);p2=(x+np.cos(a)*L,y+np.sin(a)*L)
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            a_=(int(x+ox),int(y+oy));b_=(int(p2[0]+ox),int(p2[1]+oy))
            if max(a_[0],b_[0])<0 or min(a_[0],b_[0])>=N or max(a_[1],b_[1])<0 or min(a_[1],b_[1])>=N:continue
            cv2.line(im,a_,b_,tuple(float(q) for q in c),1 if i%3 else 2,cv2.LINE_AA);cv2.line(hh,a_,b_,1.,2,cv2.LINE_AA)
sv('dirt',im/255.,s1*2+st*.5+hh*3,.4)
# плитка
S=N/4;u=X%S;v=Y%S;e=np.minimum(np.minimum(u,S-u),np.minimum(v,S-v));k=np.clip((e-1.5)/3,0,1);ch=(np.floor(X/S)+np.floor(Y/S))%2;ve=np.exp(-(np.abs(fbm(2.4,2,150,seed=19))/.05)**2);g=np.where(ch>0,.74,.40);g=g*(1+.05*big)+np.where(ch>0,-.12,.10)*ve*.8;A=np.stack([g*1.03,g*.99,g*.93],-1);A=A*k[...,None]+.25*(1-k[...,None]);sv('tiles',A,k*4,.4)
