# Конструктор бойцов: тело MakeHuman + одежда + свои детали (SDF) + запечённые тени
import mhlib as m, numpy as np, glb, os, io, sys, json, trimesh
from PIL import Image, ImageFilter
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from skimage.measure import marching_cubes
D=m.D1;OUT='/home/claude/k3/build/c/';os.makedirs(OUT,exist_ok=True)
names,par,_,Wb=m.rig();IX={n:i for i,n in enumerate(names)}
bV,bVT,bF,bFT,bG=m.base();BODY=bG=='body'
HEADW=Wb[:,[IX['head']]].sum(1);NECKW=Wb[:,IX['neck_01']]
HANDB=[i for i,n in enumerate(names) if any(n.startswith(k) for k in('hand','index','middle','ring','pinky','thumb'))]
HANDW=Wb[:,HANDB].sum(1)
import scipy.sparse as _sp;from scipy.sparse.csgraph import connected_components as _cc
_f=bFT[BODY];_e=np.concatenate([_f[:,[0,1]],_f[:,[1,2]],_f[:,[2,3]]]);_n,_lab=_cc(_sp.coo_matrix((np.ones(len(_e)),(_e[:,0],_e[:,1])),(len(bVT),)*2),directed=False)
_hf=HEADW[bF[BODY]].mean(1);_big=[k for k in np.unique(_lab[_f[:,0]]) if (_lab[_f[:,0]]==k).sum()>900 and _hf[_lab[_f[:,0]]==k].mean()>.5]
HUV=np.isin(_lab,_big);_u0,_u1=bVT[HUV].min(0)-.004,bVT[HUV].max(0)+.004
def headuv():return np.where(HUV[:,None],np.stack([(bVT[:,0]-_u0[0])/(_u1[0]-_u0[0])*.625,(bVT[:,1]-_u0[1])/(_u1[1]-_u0[1])],1),np.stack([.629+bVT[:,0]*.371,bVT[:,1]],1))
def hx(c):c=c.lstrip('#');return np.array([int(c[i:i+2],16)/255 for i in(0,2,4)])
def lin(c):c=np.asarray(c,float);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def noise(P,f=1,seed=0):
    r=np.random.default_rng(seed);o=0
    for k in range(4):
        d=r.normal(size=(5,3));d/=np.linalg.norm(d,axis=1,keepdims=True);ph=r.uniform(0,6.28,5);o=o+np.sin(P@d.T*f*(1.9**k)*6.28+ph).mean(-1)/(1.6**k)
    return o
# ---- SDF ----
def sEll(P,c,r):q=(P-c)/r;k=np.linalg.norm(q,axis=-1);return (k-1)*min(r)*1.0 if np.isscalar(r) is False else k*r-r
def sBox(P,c,h,r=0):q=np.abs(P-c)-(np.array(h)-r);return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def sCap(P,a,b,r0,r1=None):
    a=np.array(a,float);b=np.array(b,float);r1=r0 if r1 is None else r1;t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(P-a-t[...,None]*(b-a),axis=-1)-(r0+(r1-r0)*t)
def sTor(P,c,R,r,ax=1):q=P-c;i=[k for k in range(3) if k!=ax];l=np.hypot(q[...,i[0]],q[...,i[1]])-R;return np.hypot(l,q[...,ax])-r
def sCyl(P,c,R,h,ax=1,r=0):q=P-c;i=[k for k in range(3) if k!=ax];d=np.stack([np.hypot(q[...,i[0]],q[...,i[1]])-R+r,np.abs(q[...,ax])-h+r],-1);return np.linalg.norm(np.maximum(d,0),axis=-1)+np.minimum(d.max(-1),0)-r
def U(*a):return np.minimum.reduce(a)
def SU(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def SI(a,b,k):return -SU(-a,-b,k)
def rotP(P,c,ax,deg):return (P-c)@Ro.from_rotvec(np.array(ax,float)*np.radians(deg)).as_matrix()+c
class Char:
    def __init__(s,name,par_,det=(),scale=1.0,tall=None):
        s.name=name;s.V=m.human(par_,det);s.scale=scale;s.pr=[];s.hide=np.zeros(len(s.V),bool);s.extras={};s.tex={}
        s.H,s.Tl=m.joints(s.V);s.N=m.vnormals(s.V,bF[BODY]);V=s.V
        # ориентиры головы
        e=lambda g:V[np.unique(bF[bG==g])].mean(0);s.eL=e('helper-l-eye');s.eR=e('helper-r-eye');s.eye=(s.eL+s.eR)/2
        hd=np.where((HEADW>.6)&(np.arange(len(V))<13380))[0];s.hd=hd;h=V[hd];s.top=h[:,1].max();fr=h[(np.abs(h[:,0])<.15)&(h[:,1]<s.eye[1])&(h[:,1]>s.eye[1]-.62)];s.nose=fr[fr[:,2].argmax()];lo=h[(np.abs(h[:,0])<.12)&(h[:,2]>s.eye[2]-.35)&(h[:,1]<s.nose[1]-.45)];s.chin=lo[lo[:,1].argmin()];s.back=h[:,2].min()
        sk=h[(h[:,1]>s.eye[1]+.35)];s.cx=0.;s.hw=sk[:,0].max();s.cz=(sk[:,2].max()+sk[:,2].min())/2;s.hd2=(sk[:,2].max()-sk[:,2].min())/2;er=h[np.abs(h[:,1]-s.eye[1])<.35];s.earx=er[:,0].max();s.ear=er[er[:,0].argmax()]
        s.mouth=np.array([0,s.nose[1]*.52+s.chin[1]*.48,0]);md=h[(np.abs(h[:,0])<.1)&(np.abs(h[:,1]-s.mouth[1])<.12)];s.mouth[2]=md[:,2].max()
        s.floor=V[np.unique(bF[BODY]),1].min()
        if tall:s.scale=tall/((s.top-s.floor)*.1+.02)
    # --- добавление сетки ---
    def add(s,name,V,F,FT=None,VT=None,W=None,mat='vc',col=None,ds=False,ao=True,morph=None,uvflip=True,flat=False):
        if FT is None:
            t=m.tris(F) if F.shape[1]==4 else F;n=m.vnormals(V,F);vi=np.arange(len(V));uv=None
        else:
            vi,ti,f=m.split_uv(V,F,FT,VT);n=m.vnormals(V,F)[vi];t=m.tris(f) if F.shape[1]==4 else f;uv=VT[ti].copy();uv[:,1]=1-uv[:,1]
        j,w=glb.top4(W[vi]);c=np.ones((len(vi),3)) if col is None else (col[vi] if np.ndim(col)==2 else np.tile(col,(len(vi),1)))
        s.pr.append(dict(name=name,mat=mat,pos=V[vi],nrm=n,uv=uv,j=j,w=w,idx=t,ds=ds,col=c.astype(float),ao=ao,morphs={k:d[vi] for k,d in morph.items()} if morph else None));return s.pr[-1]
    # веса от ближайшей точки тела
    def near(s,P,ids=None):
        ids=np.unique(bF[BODY]) if ids is None else ids;d,i=cKDTree(s.V[ids]).query(P,k=4);w=1/np.maximum(d,1e-4)**2;w/=w.sum(1,keepdims=True);return (Wb[ids[i]]*w[:,:,None]).sum(1)
    def rigid(s,n,bone):W=np.zeros((n,len(names)));W[:,IX[bone]]=1;return W
    def proxyW(s,px):W=(Wb[px['ref']]*px['w'][:,:,None]).sum(1);W=np.maximum(W,0);return W/np.maximum(W.sum(1,keepdims=True),1e-9)
    # мимика
    def morphs(s,px=None):
        U_=T_='expression/units/caucasian/';E={'blink':[('eye-left-closure',1),('eye-right-closure',1)],'open':[('mouth-open',.85),('mouth-part-later',.3)],'angry':[('eyebrows-left-down',1),('eyebrows-right-down',1),('nose-compression',.7),('mouth-compression',.35),('eye-left-slit',.35),('eye-right-slit',.35)],'pain':[('eyebrows-left-inner-up',.9),('eyebrows-right-inner-up',.9),('eye-left-slit',.9),('eye-right-slit',.9),('mouth-retraction',.8),('mouth-open',.3),('nose-left-elevation',.5),('nose-right-elevation',.5)],'smile':[('mouth-corner-puller',1),('eye-left-slit',.25),('eye-right-slit',.25)]}
        o={}
        for k,l in E.items():
            d=np.zeros_like(s.V)
            for n,w in l:i,x=m.target(U_+n);d[i]+=x*w
            o[k]=d if px is None else (d[px['ref']]*px['w'][:,:,None]).sum(1)
        return o
    def body(s,gloves=None):
        """видимая кожа: голова+шея, кисти (отдельно), прочее"""
        vis=BODY&~s.hide[bF].all(1);hw=HANDW[bF].mean(1)>.5;mo=s.morphs();head=(HEADW[bF].mean(1)>.02)
        nu=headuv()  # голова крупно: левые 62.5% текстуры
        a=vis&~hw;F=bF[a];s.add('skin',s.V,F,bFT[a],nu,Wb,'skin',morph=mo)
        b=vis&hw;s.add('hands',s.V,bF[b],bFT[b],nu,Wb,'hands' if gloves else 'skin',col=None if not gloves else None)
        s._compact()
    def _compact(s):
        for p in s.pr:
            u,inv=np.unique(p['idx'].reshape(-1),return_inverse=True)
            if len(u)==len(p['pos']):continue
            for k in('pos','nrm','uv','j','w','col'):
                if p.get(k) is not None:p[k]=p[k][u]
            if p['morphs']:p['morphs']={k:d[u] for k,d in p['morphs'].items()}
            p['idx']=inv.reshape(-1,3)
    def skin(s,file,tone=(1,1,1),paint=None,size=1024):
        im=Image.open(f'{D}/skins/textures/{file}.png').convert('RGB');w,h=im.size
        a=im.crop((int(_u0[0]*w),int((1-_u1[1])*h),int(_u1[0]*w),int((1-_u0[1])*h))).resize((int(size*.625),size),Image.LANCZOS);b=im.resize((int(size*.371)+1,size),Image.LANCZOS)
        o=Image.new('RGB',(size,size));o.paste(a,(0,0));o.paste(b,(int(size*.629),0));A=np.asarray(o).astype(float)/255*np.array(tone)
        if paint:A=paint(s,A)
        s.tex['skin']=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8))
    def garment(s,name,hide=True,only=None,split=True,mat='cloth',push=0,nm='',bend=None):
        px=m.proxy(f'clothes/{name}/{name}');V=m.fit(px,s.V);
        if push:V=V+m.vnormals(V,px['F'])*push
        if bend:V=bend(V)
        W=s.proxyW(px);F,FT=px['F'],px['FT']
        if hide:s.hide[px['dele']]=1
        keep=np.ones(len(F),bool) if only is None else only(V[F].mean(1),px['VT'][FT].mean(1))
        leg=[i for i,n in enumerate(names) if n.startswith(('thigh','calf','foot','ball'))]+[IX['pelvis']]
        if split:
            # низ: связные куски, лежащие в основном ниже пояса
            tm=trimesh.Trimesh(V,m.tris(F),process=False);lab=np.zeros(len(V),int);
            import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
            e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]]]);n_,lab=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2),directed=False)
            low=np.array([V[lab==k,1].mean()<s.H[IX['pelvis'],1]-.6 for k in range(n_)]);isl=low[lab[F[:,0]]]
        else:isl=np.zeros(len(F),bool)
        out=[]
        for nm_,k in(('top',~isl&keep),('pants',isl&keep)):
            if k.any():out.append(s.add(nm_+nm,V,F[k],FT[k],px['VT'],W,mat))
        s.extras.setdefault('garment',name);return px,V,out
    def cloth(s,name,fn=None,size=1024,key='cloth'):
        """текстура одежды: fn(rgb,lum,pos,nrm)->rgb; pos — 3D-точка каждого текселя"""
        px=m.proxy(f'clothes/{name}/{name}');V=m.fit(px,s.V);N=m.vnormals(V,px['F']);im=Image.open(f'{D}/clothes/{name}/{name}_diffuse.png').convert('RGB').resize((size,size),Image.LANCZOS);A=np.asarray(im).astype(float)/255
        P,Nn,mk=uvpos(V,N,px['F'],px['FT'],px['VT'],size);L=A@np.array([.3,.59,.11])
        if fn:A=fn(A,L,P,Nn,mk)
        s.tex[key]=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8))
    def shoes(s,name,tint='#ffffff',hide=True):
        px=m.proxy(f'clothes/{name}/{name}');V=m.fit(px,s.V);
        if hide:s.hide[px['dele']]=1
        s.add('shoes',V,px['F'],px['FT'],px['VT'],s.proxyW(px),'shoes');s.extras['shoe']=name;s.extras['shoeTint']=tint
    def hair(s,name,tint='#ffffff',push=0,keep=None,tex=None):
        px=m.proxy(f'hair/{name}/{name}');V=m.fit(px,s.V)
        if push:V=V+m.vnormals(V,px['F'])*push
        F,FT=px['F'],px['FT']
        if keep is not None:k=keep(V[F].mean(1));F,FT=F[k],FT[k]
        W=s.proxyW(px)
        s.add('hair',V,F,FT,px['VT'],W,'hair',ds=True);s.extras['hair']=tex or name;s.extras['hairTint']=tint;return V
    def face(s,brow='eyebrow001',browTint='#3a2a1c',lash='eyelashes01',eye='brown',teeth=True):
        for kind,n,mat in(('eyebrows',brow,'brow'),('eyelashes',lash,'lash')):
            if n:
                px=m.proxy(f'{kind}/{n}/{n}');s.add(mat,m.fit(px,s.V),px['F'],px['FT'],px['VT'],s.rigid(len(px['ref']),'head'),mat,ds=True,ao=False,morph=s.morphs(px));s.extras[mat]=n
        px=m.proxy('eyes/low-poly/low-poly');s.add('eyes',m.fit(px,s.V),px['F'],px['FT'],px['VT'],s.rigid(len(px['ref']),'head'),'eyes',ao=False);s.extras['eye']=eye;s.extras['browTint']=browTint
        if teeth:
            for g in('helper-upper-teeth','helper-lower-teeth'):
                f=bF[bG==g];d=s.morphs();
                if g=='helper-upper-teeth':d={k:x*0 for k,x in d.items()}
                s.add('teeth',s.V,f,W=s.rigid(len(s.V),'head'),mat='vc',col=np.array([.86,.82,.74])*(.95 if 'upper' in g else .85),ao=False,morph=d)
    # оболочка по телу
    def shell(s,name,sel,off,col,mat='vc',src='body',relax=0,cap=False,ds=False,noiseA=0,noiseF=1,tile=None):
        fm=(BODY if src=='body' else bG==src);F=bF[fm];c=s.V[F].mean(1);k=sel(c,F);F=F[k];used=np.unique(F);V=s.V.copy();N=m.vnormals(s.V,bF[fm])
        o=off(V[used]) if callable(off) else off;V[used]+=N[used]*(np.asarray(o)[:,None] if np.ndim(o) else o)
        if relax:V=relaxV(V,F,relax)
        if noiseA:V[used]+=N[used]*(noise(V[used],noiseF)*noiseA)[:,None]
        W=Wb if src=='body' else None
        if W is None:W=np.zeros((len(V),len(names)));W[used]=Wb[used] if Wb[used].sum()>0 else s.near(V[used])
        C=np.ones((len(V),3));C[used]=col(V[used],N[used]) if callable(col) else (hx(col) if isinstance(col,str) else col)
        if tile is not None: # раскраска по 3D: tile=(ключ,size,fn(P,N,mk)->rgb)
            fi=np.where(fm)[0][k];FT2=bFT[fi];key,sz,fn=tile;P,Nn,mk=uvpos(V,m.vnormals(V,F),F,FT2,bVT,sz);s.tex[key]=Image.fromarray((np.clip(fn(P,Nn,mk),0,1)*255).astype(np.uint8));p=s.add(name,V,F,FT2,bVT,W,key,ds=ds)
        else:p=s.add(name,V,F,W=W,mat=mat,col=C,ds=ds)
        s._compact();return p
    def sdf(s,name,fn,lo,hi,res,col,bone='head',mat='vc',tris=1400,smoothN=True,ds=False,near=None):
        lo=np.array(lo,float);hi=np.array(hi,float);n=np.maximum(((hi-lo)/res).astype(int),4);ax=[np.linspace(lo[i],hi[i],n[i]) for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);d=fn(G.reshape(-1,3)).reshape(G.shape[:3])
        V,F,_,_=marching_cubes(d,0,spacing=[(hi[i]-lo[i])/(n[i]-1) for i in range(3)]);V=V+lo;F=F[:,::-1]
        mesh=trimesh.Trimesh(V,F,process=True)
        cc=trimesh.graph.connected_component_labels(mesh.face_adjacency,node_count=len(mesh.faces));n_=np.bincount(cc);mesh.update_faces(n_[cc]>.03*n_.max());mesh.remove_unreferenced_vertices()
        if len(mesh.faces)>tris:mesh=simp(mesh,tris)
        V=np.asarray(mesh.vertices);F=np.asarray(mesh.faces)
        if trimesh.Trimesh(V,F,process=False).volume<0:F=F[:,::-1]
        N=m.vnormals(V,F);C=col(V,N) if callable(col) else np.tile(hx(col) if isinstance(col,str) else col,(len(V),1))
        W=s.rigid(len(V),bone) if near is None else s.near(V,near if isinstance(near,np.ndarray) else None);return s.add(name,V,F,W=W,mat=mat,col=C,ds=ds)
    def headD(s,extra=0):
        """расстояние до поверхности головы (со знаком)"""
        if not hasattr(s,'_hd'):
            f=bF[BODY&((HEADW+NECKW)[bF].mean(1)>.3)];t=trimesh.Trimesh(s.V,m.tris(f),process=False);p,fi=trimesh.sample.sample_surface(t,60000,seed=1);s._hd=(cKDTree(p),p,t.face_normals[fi])
        k,p,n=s._hd
        def f(P):
            d,i=k.query(P,k=6);q=((P[:,None]-p[i])*n[i]).sum(-1);sg=np.where(np.median(q,1)<0,-1,1);o_=((P[:,0]/(s.hw+.12))**2+((P[:,2]-s.cz)/(s.hd2+.12))**2>1)&(P[:,1]>s.chin[1])&(d[:,0]>.2);return d[:,0]*np.where(o_,1,sg)-extra
        return f
    # --- сохранение ---
    def bake(s,rays=48,maxd=6):
        """затенение по вершинам лучами в позе покоя"""
        ps=[p for p in s.pr if p['mat'] not in('lash','brow','glass','eyes')];A=trimesh.util.concatenate([trimesh.Trimesh(p['pos'],p['idx'],process=False) for p in ps]);R=trimesh.ray.ray_pyembree.RayMeshIntersector(A) if hasattr(trimesh.ray,'ray_pyembree') else A.ray
        r=np.random.default_rng(3);d=r.normal(size=(rays,3));d/=np.linalg.norm(d,axis=1,keepdims=True)
        for p in s.pr:
            if not p['ao']:continue
            n=p['nrm'];P=p['pos']+n*.035;hit=np.zeros(len(P));wt=np.zeros(len(P))
            for q in d:
                k=(n@q);dd=np.where(k[:,None]<0,-q,q);kk=np.abs(k)
                loc,ir,_=A.ray.intersects_location(P,dd,multiple_hits=False);dist=np.full(len(P),99.);dist[ir]=np.linalg.norm(loc-P[ir],axis=1);h=np.clip(1-dist/maxd,0,1)**.7;hit+=h*kk;wt+=kk
            a=1-hit/np.maximum(wt,1e-6);a=np.clip(a*1.12,0,1)**1.25;a=np.maximum(a,.6) if p['mat']=='hair' else a;p['aov']=a;p['col']=p['col']*(.28+.72*a)[:,None]
    def save(s,simplify=1.0):
        s._compact();s.bake();S=.1*s.scale;lo=min(p['pos'][:,1].min() for p in s.pr if p['mat']!='glass') if s.name!='armor' else 0.
        for p in s.pr:
            p['pos']=(p['pos']-[0,lo,0])*S
            if p['morphs']:p['morphs']={k:d*S for k,d in p['morphs'].items()}
            if p['mat'] in('vc','metal','fur','leather','gold','glass'):p['col']=lin(p['col']) # цвета вершин — в линейном пространстве
            else:p['col']=p['col']
        rt,cu=m.calib(s.H);s.extras.update(rt=rt,curl=cu,name=s.name);lum={}
        for p in s.pr:
            if p['mat'] in s.tex and p['uv'] is not None and p['mat']!='skin':
                im=np.asarray(s.tex[p['mat']].convert('RGB')).astype(float)/255;h_,w_=im.shape[:2];q=p['uv'];px_=im[np.clip((q[:,1]*h_).astype(int),0,h_-1),np.clip((q[:,0]*w_).astype(int),0,w_-1)];lum[p['name']]=round(float(np.median(lin(px_)@np.array([.3,.59,.11]))),4)
        s3=s.H[IX['spine_03']];hd_=s.H[IX['head']];bv=np.arange(len(Wb))<13380;ch=bv&(Wb[:,[IX['spine_02'],IX['spine_03']]].sum(1)>.75)&(np.abs(s.V[:,1]-s3[1]-1.0)<.6);cv=s.V[ch]
        s.extras.update(lum=lum,cb=[round(float(x)*S,4) for x in(np.abs(cv[:,0]).max(),cv[:,2].max()-s3[2],cv[:,2].min()-s3[2],s.H[IX['neck_01'],1]-s3[1])],hb=[round(float(x)*S,4) for x in(s.hw,s.hd2,s.top-hd_[1],s.eye[1]-hd_[1],s.cz-hd_[2])],tall=round(float((s.top-lo)*S),3))
        n=glb.write(OUT+s.name+'.raw.glb',names,par,(s.H-[0,lo,0])*S,s.pr,s.extras)
        for k,im in s.tex.items():im.save(OUT+f'{s.name}_{k}.png')
        tot=sum(len(p['pos']) for p in s.pr);tr=sum(len(p['idx']) for p in s.pr);print(f"{s.name}: {tot} вершин, {tr} треугольников, {len(s.pr)} частей, рост {((s.top-lo)*S):.2f} м, {n//1024} КБ до сжатия")
def simp(mesh,tris):
    import fast_simplification as fs
    v,f=fs.simplify(np.asarray(mesh.vertices,np.float32),np.asarray(mesh.faces,np.int32),target_count=tris);return trimesh.Trimesh(v,f,process=True)
def relaxV(V,F,k):
    import scipy.sparse as sp
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]);n=len(V);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;dg=np.asarray(A.sum(1)).ravel();V=V.copy();u=dg>0
    for _ in range(k):V[u]=V[u]*.5+(A@V)[u]/dg[u,None]*.5
    return V
def uvpos(V,N,F,FT,VT,size):
    """растеризует 3D-позиции и нормали в развёртку"""
    import cv2
    P=np.zeros((size,size,3),np.float32);Nn=np.zeros((size,size,3),np.float32);mk=np.zeros((size,size),bool);t=m.tris(F);tt=m.tris(FT);uv=VT*[1,-1]+[0,1];uv=uv*size-.5
    for a,b in zip(t,tt):
        q=uv[b];x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-1,0);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+2,size)
        if x1<=x0 or y1<=y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
        if abs(d)<1e-9:continue
        w1=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/d;w2=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/d;w0=1-w1-w2;e=-.6/np.sqrt(abs(d));k=(w0>e)&(w1>e)&(w2>e)
        if not k.any():continue
        W=np.stack([w0[k],w1[k],w2[k]],1);P[Y[k],X[k]]=W@V[a];Nn[Y[k],X[k]]=W@N[a];mk[Y[k],X[k]]=1
    # расширяем за границы островков
    if not mk.all():
        from scipy.ndimage import distance_transform_edt as edt
        d,i=edt(~mk,return_indices=True);P=P[i[0],i[1]];Nn=Nn[i[0],i[1]]
    return P,Nn/np.maximum(np.linalg.norm(Nn,axis=-1,keepdims=True),1e-6),mk
# ---------- раскраска одежды по 3D-координатам ----------
from PIL import ImageDraw,ImageFont
def raster(attr,F,FT,VT,size):
    P,_,_=uvpos(np.concatenate([attr,np.zeros((len(attr),max(0,3-attr.shape[1])))],1)[:,:3],np.zeros((len(attr),3))+[0,0,1],F,FT,VT,size);return P
class Paint:
    def __init__(q,s,name,size=1024):
        px=m.proxy(f'clothes/{name}/{name}');V=m.fit(px,s.V);N=m.vnormals(V,px['F']);im=Image.open(f'{D}/clothes/{name}/{name}_diffuse.png').convert('RGB').resize((size,size),Image.LANCZOS)
        q.s=s;q.name=name;q.A=np.asarray(im).astype(float)/255;q.src=q.A.copy();q.P,q.N,q.mk=uvpos(V,N,px['F'],px['FT'],px['VT'],size);q.L=q.A@np.array([.3,.59,.11]);q.size=size
        W=s.proxyW(px);F=px['F'];import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
        e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]]]);n_,lab=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2),directed=False);low=np.array([V[lab==k,1].mean()<s.H[IX['pelvis'],1]-.6 for k in range(n_)])[lab]
        arm=W[:,[IX[x] for x in('upperarm_l','lowerarm_l','upperarm_r','lowerarm_r','hand_l','hand_r')]].sum(1)
        a=raster(np.stack([low*1.,arm,W[:,[IX['lowerarm_l'],IX['lowerarm_r'],IX['hand_l'],IX['hand_r']]].sum(1)],1),F,px['FT'],px['VT'],size);q.low=a[...,0]>.5;q.arm=a[...,1];q.fore=a[...,2];q.lab=lab;q.V=V;q.px=px
        # координаты вдоль/поперёк руки и ноги
        H=s.H;q.sx=np.sign(q.P[...,0]);
        def limb(a,b):
            A0=np.where(q.sx[...,None]>0,H[IX[a+'_l']],H[IX[a+'_r']]);B0=np.where(q.sx[...,None]>0,H[IX[b+'_l']],H[IX[b+'_r']]);d=B0-A0;t=((q.P-A0)*d).sum(-1)/(d*d).sum(-1);return t,q.P-(A0+d*t[...,None])
        q.at,q.ad=limb('upperarm','hand');q.lt,q.ld=limb('thigh','foot')
    def top(q):return ~q.low
    def color(q,m_,c,gain=1.0,lo=0.,flat=0.):
        """перекраска с сохранением складок; flat гасит контраст исходника"""
        L=q.L;med=max(np.median(L[m_&q.mk]) if (m_&q.mk).any() else .3,.03);k=np.clip(L/med,.2,1.9);k=1+(k-1)*(1-flat);q.A=np.where(m_[...,None],np.clip(lo+hx(c)*k[...,None]*gain,0,1),q.A);return q
    def flat(q,m_,c,a=1.0,shade=True):
        k=1.
        if shade:L=q.L;med=max(np.median(L[m_&q.mk]) if (m_&q.mk).any() else .3,.03);k=np.clip(1+(L/med-1)*.35,.6,1.3)[...,None]
        q.A=np.where(m_[...,None],q.A*(1-a)+np.clip(hx(c)*k,0,1)*a,q.A);return q
    def clean(q,m_,r=14):
        """убирает рисунок (логотип/полосы), оставляя крупные складки"""
        import cv2
        B=cv2.GaussianBlur(q.L.astype(np.float32),(0,0),r);G_=cv2.GaussianBlur(q.L.astype(np.float32),(0,0),2.2);q.L=np.where(m_,B,q.L);return q
    def decal(q,im,cx,cy,w,front=True,a=1.0,mask=None):
        h=w*im.size[1]/im.size[0];I=np.asarray(im.convert('RGBA')).astype(float)/255;u=(q.P[...,0]-cx)/w+.5;v=.5-(q.P[...,1]-cy)/h
        if not front:u=1-u
        ok=(u>=0)&(u<1)&(v>=0)&(v<1)&((q.N[...,2]>.12) if front else (q.N[...,2]<-.12))&(q.arm<.35)&~q.low
        if mask is not None:ok&=mask
        x=np.clip((u*im.size[0]).astype(int),0,im.size[0]-1);y=np.clip((v*im.size[1]).astype(int),0,im.size[1]-1);S=I[y,x];al=(S[...,3]*ok*a)[...,None];k=np.clip(.75+.25*q.L/max(np.median(q.L[ok]) if ok.any() else .3,.02),.55,1.25)[...,None];q.A=q.A*(1-al)+np.clip(S[...,:3]*k,0,1)*al;return q
    def grime(q,k=.12,f=.5,seed=1):n=noise(q.P,f,seed);q.A=q.A*(1-k*np.clip(n,0,1))[...,None];return q
    def save(q,key='cloth'):q.s.tex[key]=Image.fromarray((np.clip(q.A,0,1)*255).astype(np.uint8));return q
FT_='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def label(txt,fg,bg=None,size=90,pad=18,w=None,font=FT_):
    f=ImageFont.truetype(font,size);b=f.getbbox(txt);W=w or b[2]-b[0]+pad*2;H=b[3]-b[1]+pad*2;im=Image.new('RGBA',(W,H),(0,0,0,0) if bg is None else tuple(int(x*255) for x in hx(bg))+(255,));ImageDraw.Draw(im).text(((W-(b[2]-b[0]))/2-b[0],pad-b[1]),txt,font=f,fill=tuple(int(x*255) for x in hx(fg))+(255,));return im
def stubble(s,A,k=.35,col='#2a201a',low=True,scalp=0):
    """щетина на текстуре кожи (по 3D-точке)"""
    P,N,mk=s.skinpos();c=np.floor(P/.013);g=np.abs(np.sin(c@np.array([12.9898,78.233,37.719]))*43758.5453)%1.0;import cv2;g=cv2.GaussianBlur(g.astype(np.float32),(0,0),.7);g=np.clip((g-.2)*1.6,0,1)
    y0=s.nose[1]-.12;b=smooth(y0+.05,y0-.25,P[...,1])*smooth(s.chin[1]-.55,s.chin[1]-.15,P[...,1])*smooth(s.cz-.15,s.cz+.25,P[...,2]);li=np.exp(-((P[...,0]/.34)**2+((P[...,1]-s.mouth[1])/.13)**2)**2);b=b*(1-li)
    a=(b*k*(.55+.9*g))[...,None]
    if scalp:sc=smooth(s.eye[1]+.62,s.eye[1]+.95,P[...,1]+.55*smooth(s.cz+.2,s.cz-.5,P[...,2]))*((HEADMASK(s,P))) ;a=np.maximum(a,(sc*scalp*(.8+.35*g))[...,None])
    return A*(1-np.clip(a,0,1))+hx(col)*np.clip(a,0,1)
def HEADMASK(s,P):return (P[...,1]>s.chin[1]-.2)&(np.abs(P[...,0])<1.2)
def skinpos(s,size=1024):
    if not hasattr(s,'_sp'):
        nu=headuv();s._sp=uvpos(s.V,s.N,bF[BODY],bFT[BODY],nu,size)
    return s._sp
Char.skinpos=skinpos

TORSO=np.where((np.arange(len(Wb))<13380)&((HEADW+NECKW+HANDW)<.05)&(Wb[:,[IX['upperarm_l'],IX['upperarm_r'],IX['lowerarm_l'],IX['lowerarm_r']]].sum(1)<.35))[0]
# ---------- готовые детали ----------
def bodyD(s,bones,extra=0,key=None):
    """расстояние до части тела (список костей)"""
    k0='_bd'+(key or '_'.join(bones))
    if not hasattr(s,k0):
        w=Wb[:,[IX[b] for b in bones]].sum(1);f=bF[BODY&(w[bF].mean(1)>.35)];t=trimesh.Trimesh(s.V,m.tris(f),process=False);p,fi=trimesh.sample.sample_surface(t,50000,seed=2);setattr(s,k0,(cKDTree(p),p,t.face_normals[fi]))
    k,p,n=getattr(s,k0)
    def f(P):
        d,i=k.query(P,k=6);q=((P[:,None]-p[i])*n[i]).sum(-1);return d[:,0]*np.where(np.median(q,1)<0,-1,1)-extra
    return f
def furaga(s,crown,bandc,visor='#0c0c0e',big=1.0,badge='#d8ab3a',piping=None,tilt=-9,cock='#b3122a'):
    f=s.headD();y0=s.eye[1]+.60;cz=s.cz+.04;R=s.hw+.13;Rz=s.hd2+.13;c0=np.array([0,y0+.62,cz])
    def ring(P):return SI(np.abs(np.hypot(P[:,0]/R,(P[:,2]-cz)/Rz)-1)*min(R,Rz)-.055,np.abs(P[:,1]-y0-.02-.05*(P[:,2]-cz))-.24,.04)
    lo=[-1.75,y0-.7,cz-2.0];hi=[1.75,y0+1.7,cz+2.2]
    s.sdf('capb',ring,lo,hi,.05,bandc,tris=900)
    if piping:
        for k in(-.20,.24):s.sdf('capp',lambda P:np.maximum(np.abs((np.hypot(P[:,0]/R,(P[:,2]-cz)/Rz)-1)*min(R,Rz)-.03)-.055,np.abs(P[:,1]-y0-.02-k-.05*(P[:,2]-cz))-.045),[lo[0],y0-.45,lo[2]],[hi[0],y0+.5,hi[2]],.042,piping,mat='gold',tris=640)
    def top(P):
        q=rotP(P,c0,(1,0,0),tilt);r=np.hypot(q[:,0]/(R*1.24*big),(q[:,2]-cz)/(Rz*1.22*big));h=q[:,1]-c0[1];d=np.maximum((r-1)*R*1.1,np.abs(h+.02)-.12);cone=np.maximum(np.hypot(q[:,0]/R,(q[:,2]-cz)/Rz)-(1+.24*big*np.clip((h+.52)/.45,0,1)),np.abs(h+.25)-.27)*R;return SU(d-.05,cone,.10)
    s.sdf('capt',top,lo,hi,.06,crown,tris=1500)
    vis=lambda P:(lambda q:SI(SI(np.abs(q[:,1]-(y0-.24)+.16*(q[:,0]/.8)**2)-.028,np.hypot(q[:,0]/.98,(q[:,2]-cz-Rz*.62)/.92)-1,.03),-(np.hypot(q[:,0]/(R*.985),(q[:,2]-cz)/(Rz*.985))-1)*R,.02))(rotP(P,np.array([0,y0-.24,cz+Rz]),(1,0,0),-24))
    s.sdf('visor',vis,[-1.2,y0-1.0,cz+.2],[1.2,y0+.3,cz+2.1],.042,visor,mat='gloss',tris=700)
    if badge:s.sdf('badge',lambda P:U(sEll(P,np.array([0,y0+.10,cz+Rz+.09]),np.array([.17,.2,.07])),sEll(P,np.array([0,y0+.52,cz+Rz*1.18+.02]),np.array([.10,.10,.05]))),[-.4,y0-.3,cz+Rz-.3],[.4,y0+.9,cz+Rz+.6],.03,lambda V,N:np.where((np.hypot(V[:,0],V[:,1]-y0-.10)<.085)[:,None],hx(cock),hx(badge)),mat='gold',tris=420)
def glasses(s,frame='#17171a',r=.27,sun=False,lens=None,square=.0,mat='gloss',th=.022):
    z=max(s.eL[2],s.eR[2])+.30;L=[]
    def fr(P):
        o=None
        for e in(s.eL,s.eR):
            q=P-np.array([e[0]*1.03,e[1]-.03,z-.05*abs(e[0])]);a=np.hypot(q[:,0],q[:,1]*(1.12))if not square else (np.abs(q[:,0]/1.12)**4+np.abs(q[:,1]*1.25)**4)**.25;t=np.hypot(a-r,q[:,2])-th;o=t if o is None else U(o,t)
        o=U(o,sCap(P,[-.12,s.eye[1]+.02,z+.03],[.12,s.eye[1]+.02,z+.03],th*.9))
        for sg in(1,-1):o=U(o,sCap(P,[sg*(abs(s.eL[0])*1.03+r*.95),s.eye[1]+.05,z-.06],[sg*(s.earx*.985),s.eye[1]+.08,s.ear[2]+.1],th*.85))
        return o
    s.sdf('glasses',fr,[-1.2,s.eye[1]-.6,s.ear[2]-.2],[1.2,s.eye[1]+.6,z+.3],.028,frame,mat=mat,tris=1500)
    def le(P):
        o=None
        for e in(s.eL,s.eR):
            q=P-np.array([e[0]*1.03,e[1]-.03,z-.05*abs(e[0])]);a=np.hypot(q[:,0],q[:,1]*1.12) if not square else (np.abs(q[:,0]/1.12)**4+np.abs(q[:,1]*1.25)**4)**.25;t=np.maximum(a-r,np.abs(q[:,2]+.12*(a/r)**2*.3)-.014);o=t if o is None else U(o,t)
        return o
    s.sdf('lens',le,[-1.0,s.eye[1]-.55,z-.3],[1.0,s.eye[1]+.55,z+.25],.03,lens or ('#050608' if sun else '#dfeaf2'),mat='gloss' if sun else 'glass',tris=420)
def mustache(s,c,w=.62,th=.13,curl=.0,droop=.12,y=.0,fz=.0):
    M=s.mouth.copy();y0=(s.nose[1]*.62+M[1]*.38)-.06+y;z0=M[2]+.02+fz;f=s.headD()
    def d(P):
        o=None
        for sg in(1,-1):
            pts=[[0,y0+.03,z0],[sg*w*.45,y0-.02,z0-.03],[sg*w*.85,y0-droop,z0-.16],[sg*w*1.18,y0-droop+curl,z0-.30]];rr_=[th*.75,th,th*.72,th*.24]
            for k in range(3):t=sCap(P,pts[k],pts[k+1],rr_[k],rr_[k+1]);o=t if o is None else SU(o,t,.09)
        n=np.sin(P[:,1]*62+np.abs(P[:,0])*14)*.011+np.sin(P[:,2]*50+P[:,1]*20)*.005;return o+n
    c0=hx(c);s.sdf('mus',d,[-1.2,y0-.7,z0-.8],[1.2,y0+.6,z0+.5],.032,lambda V,N:np.clip(c0*(1+.30*np.sin(V[:,1]*62+np.abs(V[:,0])*14)[:,None]+.22*noise(V,3,1)[:,None]),0,1),mat='fur',tris=1700)
def beard(s,c,th=.10,lng=.0,full=True):
    f=s.headD();yt=s.nose[1]-.10;c0=hx(c);M=s.mouth;sb=s.eye[1]-.38
    def d(P):
        q=P.copy();q[:,1]+=lng*smooth(s.chin[1]+.2,s.chin[1]-.4,P[:,1])*.7;X=np.abs(P[:,0])
        top=yt-.22+.10*np.sin(P[:,0]*30)*.2+(sb-yt+.35)*smooth(.55,.98,X);reg=np.maximum(P[:,1]-top,(s.ear[2]+.12+.10*smooth(M[1],s.chin[1],P[:,1])*-3)-P[:,2]);reg=np.maximum(reg,s.chin[1]+.42-(.62+lng)*smooth(s.chin[2]-.55,s.chin[2]-.05,P[:,2])-P[:,1])
        lip=.13-np.hypot(P[:,0]/2.3,(P[:,1]-M[1])/1.0);nos=-np.maximum(X-.24,np.abs(P[:,1]-s.nose[1])-.20);reg=np.maximum(np.maximum(reg,lip),nos);k=smooth(0,.30,-reg)
        return f(q)-(th*1.35+.05*noise(P,2.2,4)*.5)*k+.045
    s.sdf('beard',d,[-1.2,s.chin[1]-.9-lng,s.cz-.6],[1.2,sb+.4,s.nose[2]+.4],.045,lambda V,N:np.clip(c0*(1+.30*np.sin(V[:,0]*50+V[:,2]*30)[:,None]*.5+.35*noise(V,3,1)[:,None]),0,1),mat='fur',tris=2400)
def hood(s,c,mat='vc'):
    a,b=s.H[IX['neck_01']],s.H[IX['spine_03']];y=a[1]-.02;C=np.array([0,y+.02,a[2]-.42])
    s.sdf('hood',lambda P:SU(np.hypot(np.hypot(P[:,0]/1.25,(P[:,2]-C[2]+.05)/1.05)-.78,(P[:,1]-C[1]+.30*(P[:,2]-C[2]))/1.0)-.20-.12*smooth(0,-.8,P[:,2]-C[2]),sEll(P,C+[0,-.42,-.72],np.array([.62,.55,.26])),.22)+noise(P,.9,2)*.03,[-1.7,y-1.6,C[2]-1.5],[1.7,y+1.0,C[2]+1.4],.075,c,mat=mat,tris=1500,near=TORSO)
def buttons(s,c,n=5,y0=None,y1=None,x=0,r=.085,mat='gold',push=.0,two=None):
    y0=y0 or s.H[IX['spine_03'],1]+.9;y1=y1 or s.H[IX['pelvis'],1]+.2;f=[p for p in s.pr if p['name'].startswith('top')][0]['pos'];Y=np.linspace(y0,y1,n);C=[]
    for y in Y:
        for xx in([x] if two is None else [-two,two]):
            k=np.hypot(f[:,0]-xx,f[:,1]-y)<.42;k&=f[:,2]>-.2;C.append([xx,y,(f[k,2].max() if k.any() else 1.2)+.02+push])
    C=np.array(C)
    s.sdf('btn',lambda P:np.min([sEll(P,q,np.array([r,r,.05])) for q in C],0),C.min(0)-.25,C.max(0)+.25,.034,c,mat=mat,tris=90*len(C),near=1)
def partD(s,nm='top',sel=None):
    P=[p for p in s.pr if p['name'].startswith(nm)];t=trimesh.util.concatenate([trimesh.Trimesh(p['pos'],p['idx'],process=False) for p in P])
    if sel is not None:t.update_faces(sel(t.triangles_center));t.remove_unreferenced_vertices()
    p,fi=trimesh.sample.sample_surface(t,40000,seed=4);n=t.face_normals[fi];k=cKDTree(p)
    def f(P):d,i=k.query(P,k=8);q=((P[:,None]-p[i])*n[i]).sum(-1);return d[:,0]*np.where(np.median(q,1)<0,-1,1)
    return f
def epaul(s,c='#d8ab3a',c2='#8a1020',mat='gold',stars=3):
    """погоны лежат на ткани плеча"""
    for sd,sg in(('l',1),('r',-1)):
        a=s.H[IX['upperarm_'+sd]];n=s.H[IX['neck_01']];f=partD(s,'top',lambda C:(sg*C[:,0]>.3)&(C[:,1]>a[1]-1.2)&(np.abs(C[:,0])<abs(a[0])+1.0));x0,x1=sg*(abs(a[0])*.52),sg*(abs(a[0])*1.12);lo=np.array([min(x0,x1)-.2,a[1]-.6,a[2]-.6]);hi=np.array([max(x0,x1)+.2,n[1]+.5,a[2]+.75]);zc=a[2]+.06
        reg=lambda P,w=0:np.maximum(np.maximum(np.abs(P[:,0]-(x0+x1)/2)-abs(x1-x0)/2,np.abs(P[:,2]-zc)-.29)+w,a[1]-.3-P[:,1])
        s.sdf('epl',lambda P:SI(np.abs(f(P)-.07)-.045,reg(P),.04),lo,hi,.042,c,near=TORSO,mat=mat,tris=420);s.sdf('epr',lambda P:SI(np.abs(f(P)-.115)-.025,np.maximum(np.maximum(np.abs(P[:,0]-(x0+x1)/2)-abs(x1-x0)/2+.03,np.abs(np.abs(P[:,2]-zc)-.12)-.035),a[1]-.3-P[:,1]),.02),lo,hi,.036,c2,near=TORSO,tris=360)
        X=np.linspace(x0+sg*.12,x1-sg*.14,stars);tp=[p for p in s.pr if p['name'].startswith('top')][0]['pos'];C=[]
        for x in X:k=(np.hypot(tp[:,0]-x,tp[:,2]-zc)<.28)&(tp[:,1]>a[1]-.4);C.append([x,(tp[k,1].max() if k.any() else a[1]+.4)+.09,zc])
        s.sdf('eps',lambda P:np.min([sEll(P,np.array(q),np.array([.085,.05,.085])) for q in C],0),lo-[0,0,0],hi+[0,.3,0],.036,'#f7ead0',near=TORSO,mat='gold',tris=80*stars)
def medals(s,cols=('#c0392b','#2f6fd0','#2e8b57','#d8ab3a'),x=-.75,y=None,rows=1):
    y=y or s.H[IX['spine_03'],1]+.45;f=[p for p in s.pr if p['name'].startswith('top')][0]['pos'];n=len(cols)
    for r_ in range(rows):
        for i,c in enumerate(cols):
            X=x+(i-(n-1)/2)*.27;Y=y-r_*.52;k=(np.hypot(f[:,0]-X,f[:,1]-Y)<.4)&(f[:,2]>0);Z=(f[k,2].max() if k.any() else 1.1)+.0
            s.sdf('rib',lambda P:sBox(P,np.array([X,Y,Z]),(.105,.13,.03),.015),[X-.2,Y-.25,Z-.12],[X+.2,Y+.25,Z+.12],.03,lambda V,N:np.where((np.abs(V[:,0]-X)<.035)[:,None],hx('#f4f1e6'),hx(c)),tris=60,near=1)
            s.sdf('med',lambda P:sCyl(P,np.array([X,Y-.25,Z+.01]),.115,.025,ax=2,r=.01),[X-.2,Y-.45,Z-.1],[X+.2,Y-.05,Z+.15],.028,'#e6bf55',mat='gold',tris=90,near=1)
def belt(s,c='#1b1410',buckle='#c9a227',y=None,h=.17,off=.0,mat='leather',bw=.24):
    y=y or s.H[IX['pelvis'],1]+.42;f=np.concatenate([p['pos'] for p in s.pr if p['name'].startswith(('top','pants','robe','coat','cuir','tab','mail','furb'))]);k=np.abs(f[:,1]-y)<.35;p=f[k];p=p[np.abs(p[:,0])<2.2];a=np.linspace(-np.pi,np.pi,49);C=np.array([0,(p[:,2].max()+p[:,2].min())/2]);th=np.arctan2(p[:,0],p[:,2]-C[1]);r=np.hypot(p[:,0],p[:,2]-C[1]);R=np.array([np.percentile(r[np.abs((th-q+np.pi)%(2*np.pi)-np.pi)<.2],96) if (np.abs((th-q+np.pi)%(2*np.pi)-np.pi)<.2).any() else r.max() for q in a]);R=(np.roll(R,1)+R*2+np.roll(R,-1))/4+.03+off
    fn=lambda P:SI(np.abs(np.hypot(P[:,0],P[:,2]-C[1])-np.interp(np.arctan2(P[:,0],P[:,2]-C[1]),a,R)-.02)-.045,np.abs(P[:,1]-y)-h,.03);m_=R.max()+.3
    s.sdf('belt',fn,[-m_,y-h-.15,C[1]-m_],[m_,y+h+.15,C[1]+m_],.06,c,mat=mat,tris=900,near=1)
    if buckle:zf=C[1]+np.interp(0,a,R)+.05;s.sdf('buckle',lambda P:np.maximum(sBox(P,np.array([0,y,zf]),(bw,h*.95,.05),.03),-sBox(P,np.array([0,y,zf]),(bw*.55,h*.5,.2),.02)),[-.5,y-.4,zf-.2],[.5,y+.4,zf+.2],.032,buckle,mat='gold',tris=260,near=1)
Char.garment0=Char.garment
def garment2(s,name,parts=('top','pants'),keeplegs=False,**k):
    h0=s.hide.copy();px,V,out=s.garment0(name,**k)
    if 'pants' not in parts:s.pr=[p for p in s.pr if not(p['name'].startswith('pants') and p in out)]
    if 'top' not in parts:s.pr=[p for p in s.pr if not(p['name'].startswith('top') and p in out)]
    if keeplegs:y=s.H[IX['calf_l'],1]+.4;s.hide=np.where((s.V[:,1]<y)&(np.abs(s.V[:,0])<3.2),h0,s.hide)
    return px,V,[p for p in out if p in s.pr]
Char.garment=garment2
def skirt(s,y1,off,fn,flare=0.0,key='robe',size=512,name='robe',top=None):
    """юбка/подол из вспомогательной сетки: до высоты y1"""
    f=bF[bG=='helper-skirt'];v=np.unique(f);ymax=s.V[v,1].max() if top is None else top;ymin=s.V[v,1].min();V0=s.V.copy();y=s.V[v,1];t=np.clip((ymax-y)/(ymax-ymin),0,1);s.V=s.V.copy();s.V[v,1]=np.where(y>ymax-.05,y,ymax-(ymax-y1)*t);s.V[v,0]*=1+flare*t;s.V[v,2]*=1+flare*t
    bFT_=bFT[bG=='helper-skirt'];ok=len(np.unique(bFT_))>50
    # веса: таз сверху, ноги снизу
    W=np.zeros_like(Wb);x=s.V[v,0];k=smooth(.10,.62,t)[:,None];sd=smooth(-.55,.55,x)[:,None];kn=smooth(.50,.85,t)[:,None]
    def e(b):q=np.zeros(len(names));q[IX[b]]=1;return q
    leg=lambda c:e('thigh_'+c)*(1-kn*.75)+e('calf_'+c)*(kn*.75)
    W[v]=e('pelvis')*(1-k)+(leg('l')*sd+leg('r')*(1-sd))*k
    Vv=s.V.copy();N=m.vnormals(Vv,f);Vv[v]+=N[v]*off
    # своя развёртка: угол × высота
    a=np.arctan2(Vv[f][:,:,0],Vv[f][:,:,2]);c=a.mean(1,keepdims=True);a=np.where(a-c>np.pi,a-2*np.pi,np.where(a-c<-np.pi,a+2*np.pi,a));spread=a.max(1)-a.min(1);bad=spread>2.5;a[bad]=np.where(a[bad]<0,a[bad]+2*np.pi,a[bad]);U_=np.stack([a/(2*np.pi)*.94+.5,1-np.clip((ymax-Vv[f][:,:,1])/(ymax-y1),0,1)*.96-.02],-1).reshape(-1,2);FTn=np.arange(len(U_)).reshape(f.shape)
    P,Nn,mk=uvpos(Vv,m.vnormals(Vv,f),f,FTn,U_,size);s.tex[key]=Image.fromarray((np.clip(fn(P,Nn,mk),0,1)*255).astype(np.uint8));p=s.add(name,Vv,f,FTn,U_,W,key,ds=True);s.V=np.where(np.isin(np.arange(len(s.V)),v)[:,None],s.V,V0);s._compact();return p
def ornament(P,y,h,rx,c1,c0,A,m_=None,rep=.52):
    """белорусский ромбический узор красным по льняному"""
    a=np.arctan2(P[...,0],P[...,2]);u=(a*rx/rep)%1.0-.5;v=(P[...,1]-y)/h;d=np.abs(u)*2+np.abs(v);k=(np.abs(v)<1)
    pat=((d<.28)|((d>.45)&(d<.68))|((np.abs(v)>.80)&(np.abs(v)<.93))|((d>.95)&(np.abs(v)<.7)&(np.abs(np.abs(u)-.5)<.12)))
    k=k if m_ is None else k&m_;A=np.where(k[...,None],np.where(pat[...,None],hx(c1),hx(c0)),A);return A
def cyluv(P,F,y0,y1,rep=1.0):
    """развёртка цилиндром: угол × высота, со швом сзади"""
    a=np.arctan2(P[F][:,:,0],P[F][:,:,2]);c=a.mean(1,keepdims=True);sp=a.max(1)-a.min(1);bad=sp>3.0;a=a.copy();q=a[bad];q=np.where(q<0,q+2*np.pi,q);a[bad]=q
    U_=np.stack([a/(2*np.pi)*.92+.46,1-np.clip((y1-P[F][:,:,1])/(y1-y0),0,1)*.98-.01],-1).reshape(-1,2);FT=np.arange(len(U_)).reshape(F.shape)
    # склеиваем одинаковые точки развёртки
    k=np.round(np.concatenate([F.reshape(-1,1),U_*4096],1)).astype(int);u,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);return U_[i],inv.reshape(F.shape)
def shellc(s,name,sel,off,fn,key='robe',size=512,src='helper-tights',relax=2,ds=True,inflate=None,mat=None,wfix=None):
    """оболочка по телу с цилиндрической развёрткой и раскраской по 3D"""
    fm=(BODY if src=='body' else bG==src);F=bF[fm];c=s.V[F].mean(1);F=F[sel(c,F)];u=np.unique(F);V=s.V.copy();N=m.vnormals(s.V,bF[fm]);o=off(V[u]) if callable(off) else off;V[u]+=N[u]*(np.asarray(o)[:,None] if np.ndim(o) else o)
    if inflate:V[u]=inflate(V[u])
    if relax:V=relaxV(V,F,relax)
    W=np.zeros((len(V),len(names)));W[u]=s.near(V[u]) if src!='body' else Wb[u]
    if wfix:W[u]=wfix(V[u],W[u])
    y0,y1=V[u,1].min(),V[u,1].max();VT,FT=cyluv(V,F,y0,y1);P,Nn,mk=uvpos(V,m.vnormals(V,F),F,FT,VT,size);A=np.clip(fn(P,Nn,mk),0,1)
    if key in s.tex:key=key+'2'
    s.tex[key]=Image.fromarray((A*255).astype(np.uint8));s.add(name,V,F,FT,VT,W,mat or key,ds=ds);s._compact();return V,F
def torso(s,y0,y1,xm=1.75):
    """выбор граней торса (без рук) у вспомогательного трико"""
    a=[IX[b] for b in('upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','clavicle_l','clavicle_r')]
    return lambda c,F:(c[:,1]>y0)&(c[:,1]<y1)&(np.abs(c[:,0])<xm)
_sk=skirt
def skirt(s,y1,off,fn,flare=0.0,key='robe',size=512,name='robe',top=None,tuck=None):
    """tuck=y — выше этой высоты подол прячется под куртку"""
    if key in s.tex:key=key+'2'
    f=bF[bG=='helper-skirt'];v=np.unique(f);ymax=s.V[v,1].max() if top is None else top;ymin=s.V[v,1].min();V0=s.V.copy();y=s.V[v,1];t=np.clip((ymax-y)/(ymax-ymin),0,1);s.V=s.V.copy();s.V[v,1]=ymax-(ymax-y1)*t;s.V[v,0]*=1+flare*t;s.V[v,2]*=1+flare*t
    W=np.zeros_like(Wb);x=s.V[v,0];k=smooth(.10,.62,t)[:,None];sd=smooth(-.55,.55,x)[:,None];L=(ymax-y1)/max(ymax-s.H[IX['foot_l'],1],1);kn=(smooth(.50,.85,t*L))[:,None]
    def e(b):q=np.zeros(len(names));q[IX[b]]=1;return q
    leg=lambda c:e('thigh_'+c)*(1-kn*.75)+e('calf_'+c)*(kn*.75);W[v]=e('pelvis')*(1-k)+(leg('l')*sd+leg('r')*(1-sd))*k
    Vv=s.V.copy();N=m.vnormals(Vv,f);yy=Vv[v,1];o=off if tuck is None else off*(1-smooth(tuck-.1,tuck+.7,yy)*1.25);Vv[v]+=N[v]*(np.asarray(o)[:,None] if np.ndim(o) else o)
    y0_,y1_=Vv[v,1].min(),Vv[v,1].max();VT,FT=cyluv(Vv,f,y0_,y1_);P,Nn,mk=uvpos(Vv,m.vnormals(Vv,f),f,FT,VT,size);s.tex[key]=Image.fromarray((np.clip(fn(P,Nn,mk),0,1)*255).astype(np.uint8));s.add(name,Vv,f,FT,VT,W,key,ds=True);s.V=V0;s._compact()
def _d0():pass
def dome(s,name,col,off=.16,y0=None,open_=None,c2=None,mat='vc',tris=1200,hy=None,extra=None,sq=2.0,res=.05,zf=0.,near=None):
    """гладкий купол по размеру головы: шапки, шлемы"""
    y0=y0 if y0 is not None else s.eye[1]+.45;R=np.array([s.hw+off,(hy or s.top+off)-s.eye[1]-.1,s.hd2+off+zf]);C=np.array([0,s.eye[1]+.1,s.cz+zf*.6])
    def d(P):
        q=(P-C)/R;q=np.stack([q[:,0],np.maximum(q[:,1],0),q[:,2]],1);r=(np.abs(q)**sq).sum(1)**(1/sq);o=SI(np.abs((r-1)*R.min())-.05,y0-P[:,1],.03)
        if open_ is not None:o=SI(o,-open_(P),.04)
        if extra is not None:o=U(o,extra(P))
        return o
    lo=[-R[0]-.3,y0-.4,C[2]-R[2]-.4];hi=[R[0]+.3,C[1]+R[1]+.5,C[2]+R[2]+.8];s.sdf(name,d,lo,hi,res,col,mat=mat,tris=tris,near=near);return C,R

def cuff(s,name,c,y0,h,o=.10,t=.075,mat='vc',tilt=0,tris=1100,near=None,hd=None):
    """ободок/околыш по форме головы"""
    f=hd or s.headD();s.sdf(name,lambda P:SI(np.abs(f(P)-o)-t,np.abs(P[:,1]-y0-tilt*(P[:,2]-s.cz))-h,.05),[-1.5,y0-h-.4,s.back-.5],[1.5,y0+h+.4,s.nose[2]+.5],.045,c,mat=mat,tris=tris,near=near)
def cap3(s,name,col,y0,top=.22,off=.12,mat='vc',tris=1100,sag=0.,res=.05):
    """мягкая шапка по форме головы (без ушей)"""
    f=s.headD()
    def d(P):
        q=P.copy();q[:,1]=np.where(P[:,1]>y0+.25,y0+.25+(P[:,1]-y0-.25)*(1-top/(s.top-y0)),P[:,1]);return SI(np.abs(f(q)-off)-.05,y0-P[:,1],.04)
    s.sdf(name,d,[-1.5,y0-.3,s.back-.6],[1.5,s.top+top+.6,s.nose[2]+.4],res,col,mat=mat,tris=tris)
def tubeP(P,pts,rs):
    o=None
    for k in range(len(pts)-1):t=sCap(P,pts[k],pts[k+1],rs[k],rs[k+1]);o=t if o is None else SU(o,t,.05)
    return o
def fr(s,x,y,push=.0,r=.4,names=('top',)):
    """точка на груди: (x,y) → z поверхности одежды"""
    f=np.concatenate([p['pos'] for p in s.pr if p['name'].startswith(tuple(names))]);k=(np.hypot(f[:,0]-x,f[:,1]-y)<r)&(f[:,2]>0);return np.array([x,y,(f[k,2].max() if k.any() else 1.1)+push])
def tie(s,c,c2=None,l=2.6,w=.17):
    y0=s.H[IX['neck_01'],1]-.62;C=[fr(s,0,y0-l*t,.03,r=.3) for t in np.linspace(0,1,6)]
    def d(P):
        t=np.clip((y0-P[:,1])/l,0,1);z=np.interp(t,np.linspace(0,1,6),[q[2] for q in C]);W_=w*(.55+.65*t);tip=np.maximum(0,(y0-l+.28)-P[:,1]);return SI(SI(np.abs(P[:,0])-W_+tip*.65,np.abs(P[:,2]-z)-.035,.02),np.maximum(P[:,1]-y0,(y0-l)-P[:,1]),.02)
    s.sdf('tie',d,[-.5,y0-l-.2,min(q[2] for q in C)-.2],[.5,y0+.2,max(q[2] for q in C)+.25],.045,c,tris=460,near=TORSO);s.sdf('tiek',lambda P:sBox(P,np.array([0,y0+.07,C[0][2]+.03]),(.12,.12,.07),.05),[-.3,y0-.2,C[0][2]-.2],[.3,y0+.3,C[0][2]+.3],.035,c2 or c,tris=120,near=TORSO)
def patchlbl(s,txt,c,bg,y,w,h,name='lbl',front=True,fs=110,push=.03,x=0):pass
