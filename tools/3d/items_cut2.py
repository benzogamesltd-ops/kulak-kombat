# листы 6–8: талисманы, еда, монеты (серый фон) и световые эффекты (чёрный фон) → assets/s/*.webp
import cv2,numpy as np,os,sys
from PIL import Image
from cut import bgfit
R='/home/claude/k3/items/raw/';O='/home/claude/k3/items/out/';K=1/.6
G6={'podkova':(40,30,340,360),'krossy':(375,75,740,360),'znachok':(830,10,1035,372),'noski':(1130,12,1465,376),'samovar':(45,368,335,735),'zubr':(425,372,660,728),'dranik':(728,440,1130,700),'kvas':(1235,366,1400,735),'salo':(12,790,392,1085),'chai':(425,770,740,1065),'trophy':(795,736,1065,1090),'quest':(1175,736,1440,1095)}
G7={'pack1':(30,180,350,350),'pack2':(410,35,695,390),'pack3':(760,45,1070,392),'pack4':(1135,65,1465,388),'pack5':(10,435,370,785),'coin':(440,470,675,755),'flag':(770,430,1095,785),'gift':(1140,455,1465,785)}
B8={'fx_fire':(20,20,295,295),'fx_ice':(312,20,585,295),'fx_electro':(620,20,880,295),'fx_gold':(905,20,1180,290),'fx_rainbow':(1195,20,1480,290),'fx_bulba':(10,300,290,545),'au_swamp':(305,318,592,528),'au_ice':(603,318,892,528),'au_fire':(902,310,1192,528),'au_gold':(1198,322,1492,528),'au_vasilek':(10,562,300,795),'v_confetti':(305,540,595,812),'v_fireworks':(605,540,892,815),'v_lightning':(930,530,1150,825),'v_hearts':(1198,540,1480,815),'heart':(1246,602,1352,698)}
HOLES={'podkova','trophy','samovar','kvas','pack2'}
# белое на сером: контур задан вручную (точки в пикселях вырезки), второй список — просвет
P={'chai':[[(24,110),(28,80),(50,52),(90,33),(140,22),(200,18),(270,22),(330,35),(375,60),(395,90),(397,118),(391,138),(415,138),(450,148),(477,170),(493,200),(497,225),(488,262),(470,295),(445,322),(410,340),(375,350),(371,385),(355,420),(325,445),(285,460),(230,468),(180,466),(125,454),(85,434),(60,410),(50,385),(46,330),(44,250),(42,175),(28,140)],[(377,177),(405,172),(437,177),(462,196),(476,222),(470,245),(455,270),(435,292),(405,308),(379,316)]],
 'flag':[[(20,33),(26,20),(39,14),(52,20),(59,33),(55,46),(55,64),(90,67),(120,70),(175,85),(230,107),(290,132),(350,147),(410,145),(460,135),(498,120),(502,180),(505,240),(503,300),(504,345),(510,420),(514,451),(470,461),(410,462),(340,451),(280,439),(230,423),(180,407),(130,404),(90,409),(55,424),(55,572),(29,572),(29,48)],[]],
 'krossy':[[(28,285),(32,268),(45,250),(75,230),(110,212),(145,190),(165,160),(185,125),(205,100),(215,75),(235,50),(255,32),(280,27),(305,35),(325,55),(340,64),(350,45),(365,32),(390,28),(410,35),(420,55),(425,66),(445,70),(465,80),(475,70),(490,62),(515,57),(540,62),(552,80),(556,105),(560,130),(565,165),(572,200),(580,240),(584,270),(578,289),(555,307),(520,321),(490,339),(470,364),(445,389),(410,407),(375,419),(340,424),(295,420),(250,408),(210,393),(166,377),(160,351),(110,344),(60,331),(28,313)],[]],
 'pack4':[[(22,27),(150,23),(285,20),(424,35),(424,62),(530,71),(529,180),(527,300),(521,410),(515,512),(487,511),(437,466),(412,471),(250,486),(100,499),(60,466),(28,437),(25,300),(23,150)],[]]}
NE={'podkova','znachok','noski','samovar','zubr','dranik','kvas','salo','trophy','quest','pack1','pack2','pack3','pack5','coin','gift'}
def save(o,name,H,q=88):
    s=H/max(o.shape[:2])
    if s<1:
        pm=o.astype(np.float32);pm[...,:3]*=pm[...,3:]/255;pm=cv2.resize(pm,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);al=np.maximum(pm[...,3:],1e-3);pm[...,:3]=np.where(pm[...,3:]>.5,pm[...,:3]*255/al,0);o=np.clip(pm,0,255).astype(np.uint8)
    Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGRA2RGBA)).save(O+name+'.webp',quality=q,alpha_quality=95,method=6);return o
def grey(S,name,b4):
    x0,y0,x1,y1=[int(v*K) for v in b4];im=S[y0:y1,x0:x1].copy();h,w=im.shape[:2]
    if name=='krossy': # полоски слишком похожи на знак известной марки: закрашиваем белым
        hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);red=((hsv[...,0]<12)|(hsv[...,0]>165))&(hsv[...,1]>70);z=np.zeros((h,w),bool)
        for a,b,c,d in ((508,160,584,232),(610,178,692,296)):z[int((b-75)*K):int((d-75)*K),int((a-375)*K):int((c-375)*K)]=True
        # красный кант пятки не трогаем: он правее x=690
        m=cv2.dilate((red&z).astype(np.uint8),np.ones((9,9),np.uint8));im=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA);n=cv2.GaussianBlur(im,(0,0),2.2);t=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None];rng=np.random.default_rng(3).normal(0,2.2,(h,w,1));im=np.clip(im*(1-t)+(n+rng)*t,0,255).astype(np.uint8)
    b=np.zeros((h,w),bool);b[:8]=b[-8:]=True;b[:,:8]=b[:,-8:]=True;lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32);med=np.median(lab[b],0);b&=np.abs(lab-med).sum(-1)<16
    for _ in range(3):
        bg=np.clip(bgfit(im,b),0,255).astype(np.uint8);L=cv2.cvtColor(bg,cv2.COLOR_BGR2LAB).astype(np.float32);d=np.linalg.norm(lab-L,axis=-1)
        n,l=cv2.connectedComponents((d<7).astype(np.uint8));e=set(np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]])))-{0};b=np.isin(l,list(e))&(d<7)
    dl=lab-L;shade=(np.abs(dl[...,1:]).max(-1)<4)&(dl[...,0]<2)&(dl[...,0]>-52)
    gx=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.5);g=np.hypot(cv2.Sobel(gx,cv2.CV_32F,1,0),cv2.Sobel(gx,cv2.CV_32F,0,1));soft=shade&(g<10)
    n,l=cv2.connectedComponents((b|soft).astype(np.uint8));e=set(np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]])))-{0};out=np.isin(l,list(e))
    if name in NE:
        q=(np.abs(dl[...,1:]).max(-1)<(4.5 if name in('noski','gift','quest') else 7))&(dl[...,0]<3)&(dl[...,0]>(-150 if name in('coin','pack1','dranik') else -74));q=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0;n,l=cv2.connectedComponents((b|soft|q).astype(np.uint8));e=set(np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]])))-{0};out=np.isin(l,list(e))
    gc=np.full((h,w),cv2.GC_PR_FGD,np.uint8);gc[out]=cv2.GC_BGD if name in NE else cv2.GC_PR_BGD;gc[b&(cv2.distanceTransform(b.astype(np.uint8),cv2.DIST_L2,3)>5)]=cv2.GC_BGD;gc[(d>34)&~out&~shade]=cv2.GC_FGD
    hole=np.zeros((h,w),bool)
    if name in HOLES: # просвет в ручке или подкове: тот же серый, но внутри контура
        n2,l2,st2,_=cv2.connectedComponentsWithStats(((d<11)|(soft&(g<6)&(dl[...,0]>-30))).astype(np.uint8))
        for i in range(1,n2):
            if st2[i,4]>500 and i not in set(np.unique(l2[out&(l2>0)])):hole|=l2==i
        gc[hole]=cv2.GC_BGD
    cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);fg=((gc==1)|(gc==3)).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(fg);mx=st[1:,4].max();fg=np.isin(l,[i for i in range(1,n) if st[i,4]>mx*.012]).astype(np.uint8)
    c,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);f=np.zeros_like(fg);cv2.drawContours(f,c,-1,1,-1);f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    if name in HOLES:f[cv2.morphologyEx(hole.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))>0]=0
    if name in P:
        f=np.zeros((h,w),np.uint8);cv2.fillPoly(f,[np.array(P[name][0],np.int32)],1)
        if name=='chai':f=(cv2.GaussianBlur(f.astype(np.float32),(0,0),4)>.5).astype(np.uint8)
        if P[name][1]:cv2.fillPoly(f,[np.array(P[name][1],np.int32)],0)
        if name in('krossy','flag'):f=(cv2.GaussianBlur(f.astype(np.float32),(0,0),2)>.5).astype(np.uint8);z=(d>=9)|(cv2.erode(f,np.ones((13,13),np.uint8))>0);f&=z.astype(np.uint8);f=cv2.morphologyEx(cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    a=np.clip((cv2.GaussianBlur(f.astype(np.float32),(0,0),1.3)-.45)/.45,0,1)
    if name in('znachok','zubr'):a*=np.clip((np.arange(h)-6)/26,0,1)[:,None]
    col=im.astype(np.float32);inner=cv2.erode((a>.98).astype(np.uint8),np.ones((3,3),np.uint8));w1=cv2.GaussianBlur(inner.astype(np.float32),(0,0),3)+1e-4;ex=np.stack([cv2.GaussianBlur(col[...,k]*inner,(0,0),3)/w1 for k in range(3)],-1);col=np.where(((a<.98)&(w1>.01))[...,None],ex,col)
    ys,xs=np.nonzero(a>.05);p=4;y0,y1,x0,x1=max(0,ys.min()-p),min(h,ys.max()+1+p),max(0,xs.min()-p),min(w,xs.max()+1+p)
    return save(np.dstack([np.clip(col,0,255),a*255]).astype(np.uint8)[y0:y1,x0:x1],name,384 if name=='flag' else 256)
def light(S,name,b4):
    x0,y0,x1,y1=[int(v*K) for v in b4];im=S[y0:y1,x0:x1].astype(np.float32);h,w=im.shape[:2];m=im.max(-1);a=np.clip((m-14)/(238-14),0,1)
    y,x=np.mgrid[0:h,0:w];ed=np.minimum(np.minimum(x,w-1-x),np.minimum(y if name!='v_lightning' else np.full_like(y,99),h-1-y));a*=np.clip(ed/16,0,1)
    if name=='heart':a*=np.clip((1.02-np.hypot((x-w/2)/(w/2),(y-h/2)/(h/2)))/.22,0,1)
    col=np.clip(im/np.maximum(m,1)[...,None]*255,0,255)
    return save(np.dstack([col,a*255]).astype(np.uint8),name,{'heart':160,'v_lightning':512}.get(name,384),82)
if __name__=='__main__':
    T=[];only=sys.argv[1:]
    for f,D,fn in (('s6',G6,grey),('s7',G7,grey),('s8',B8,light)):
        S=cv2.imread(R+f+'.png')
        for n,bx in D.items():
            if only and n not in only:continue
            o=fn(S,n,bx);print(n,o.shape[1],o.shape[0],os.path.getsize(O+n+'.webp')//1024,end='КБ | ')
            t=np.zeros((250,250,3),np.uint8);t[:]=(34,26,30) if fn is light else ((150,60,170) if len(T)%2 else (60,140,40));s=240/max(o.shape[:2]);q=cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(np.float32);y=(250-q.shape[0])//2;x=(250-q.shape[1])//2;A=q[...,3:]/255;t[y:y+q.shape[0],x:x+q.shape[1]]=(q[...,:3]*A+t[y:y+q.shape[0],x:x+q.shape[1]]*(1-A)).astype(np.uint8);T.append(t)
    while len(T)%6:T.append(np.zeros((250,250,3),np.uint8))
    cv2.imwrite('/home/claude/t/items2.jpg',np.vstack([np.hstack(T[i:i+6]) for i in range(0,len(T),6)]),[1,92]);print()
