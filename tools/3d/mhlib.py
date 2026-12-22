# Сборка людей из свободных (CC0) данных MakeHuman: тело + таргеты + одежда + скелет
import numpy as np, json, os, glob, functools
D1='/home/claude/src/mhd/usr/share/makehuman/data'       # одежда, кожа, волосы, риги
D2='/home/claude/src/mh/makehuman/data'                  # базовая сетка и таргеты
T=D2+'/targets'
# ---------- базовая сетка ----------
@functools.lru_cache(None)
def base():
    V=[];VT=[];F=[];FT=[];G=[];g=''
    for l in open(D2+'/3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            a=[x.split('/') for x in p[1:]]
            F.append([int(x[0])-1 for x in a]+([int(a[-1][0])-1] if len(a)==3 else []));FT.append([int(x[1])-1 for x in a]+([int(a[-1][1])-1] if len(a)==3 else []));G.append(g)
    return np.array(V),np.array(VT),np.array(F),np.array(FT),np.array(G)
@functools.lru_cache(None)
def target(name):
    f=T+'/'+name+'.target'
    ids=[];d=[]
    for l in open(f):
        if l[0]=='#':continue
        p=l.split()
        if len(p)<4:continue
        ids.append(int(p[0]));d.append([float(x) for x in p[1:4]])
    return np.array(ids,dtype=int),np.array(d).reshape(-1,3)
def macro(gender=1,age=.5,weight=.5,muscle=.5,height=.5,prop=.7,race=('caucasian',)):
    """как в MakeHuman: веса макротаргетов — произведения факторов"""
    g={'male':gender,'female':1-gender}
    if age<.5:
        a1=(age-.1875)/.3125; ag={'child':max(0,1-a1),'young':max(0,a1)}
    else: ag={'old':age*2-1,'young':1-(age*2-1)}
    w={'maxweight':max(0,weight*2-1),'minweight':max(0,1-weight*2)};w['averageweight']=1-w['maxweight']-w['minweight']
    m={'maxmuscle':max(0,muscle*2-1),'minmuscle':max(0,1-muscle*2)};m['averagemuscle']=1-m['maxmuscle']-m['minmuscle']
    h={'maxheight':max(0,height*2-1),'minheight':max(0,1-height*2)}
    pr={'idealproportions':max(0,prop*2-1),'uncommonproportions':max(0,1-prop*2)}
    out=[]
    for gk,gv in g.items():
        for ak,av in ag.items():
            for r in race:out.append((f'macrodetails/{r}-{gk}-{ak}',gv*av/len(race)))
            for mk,mv in m.items():
                for wk,wv in w.items():
                    k=gv*av*mv*wv
                    if k<=1e-4:continue
                    out.append((f'macrodetails/universal-{gk}-{ak}-{mk}-{wk}',k))
                    for hk,hv in h.items():out.append((f'macrodetails/height/{gk}-{ak}-{mk}-{wk}-{hk}',k*hv))
                    for pk,pv in pr.items():out.append((f'macrodetails/proportions/{gk}-{ak}-{mk}-{wk}-{pk}',k*pv))
    return [(n,v) for n,v in out if v>1e-4]
def morph(targets):
    V=base()[0].copy()
    for n,w in targets:
        i,d=target(n);V[i]+=d*w
    return V
def human(params,details=()):
    det=[]
    for n,w in dict(details).items():
        # 'nose/nose-hump':+.5 → incr, −.5 → decr; l/r удваиваются через '*'
        names=[n.replace('*',c) for c in 'lr'] if '*' in n else [n]
        for q in names:
            c=[q] if os.path.exists(T+'/'+q+'.target') else [q+s for s in (('-incr','-up','-out','-forward','-convex') if w>0 else ('-decr','-down','-in','-backward','-concave')) if os.path.exists(T+'/'+q+s+'.target')]
            if not c:raise KeyError(q)
            det.append((c[0],abs(w) if c[0]!=q else w))
    return morph(macro(**params)+det)
# ---------- одежда ----------
@functools.lru_cache(None)
def proxy(path):
    f=D1+'/'+path;d=os.path.dirname(f);A=np.zeros((0,));sc={};rows=[];dele=[];mode='';obj=None
    for l in open(f+'.mhclo'):
        p=l.split()
        if not p or p[0][0]=='#':
            continue
        if p[0]=='verts':mode='v';continue
        if p[0]=='delete_verts':mode='d';continue
        if p[0] in('x_scale','y_scale','z_scale'):sc[p[0][0]]=(int(p[1]),int(p[2]),float(p[3]));continue
        if p[0]=='obj_file':obj=p[1];continue
        if mode=='v' and (p[0].lstrip('-').isdigit()):
            if len(p)==1:rows.append([int(p[0])]*3+[1,0,0,0,0,0])
            else:rows.append([int(x) for x in p[:3]]+[float(x) for x in p[3:9]]+([0]*(9-len(p))))
        elif mode=='d' and (p[0].isdigit()):
            i=0
            while i<len(p):
                a=int(p[i])
                if i+1<len(p) and p[i+1]=='-':dele+=range(a,int(p[i+2])+1);i+=3
                else:dele.append(a);i+=1
        elif mode=='d':mode=''
    R=np.array(rows);z=np.load(d+'/'+obj[:-4]+'.npz')
    return dict(ref=R[:,:3].astype(int),w=R[:,3:6],off=R[:,6:9],sc=sc,dele=np.array(dele,dtype=int),V0=z['coord'],F=z['fvert'].astype(int),FT=z['fuvs'].astype(int),VT=z['texco'],dir=d)
def fit(px,V):
    S=np.array([abs(V[px['sc'][k][0]][i]-V[px['sc'][k][1]][i])/px['sc'][k][2] if k in px['sc'] else 1 for i,k in enumerate('xyz')])
    r=px['ref'];w=px['w'][:,:,None]
    return (V[r]*w).sum(1)+px['off']*S
# ---------- скелет ----------
FACE={'head','jaw','special01','special03','special04'}
@functools.lru_cache(None)
def rig():
    d=json.load(open(D1+'/rigs/game_engine.mhskel'));W=json.load(open(D1+'/rigs/default_weights.mhw'))['weights']
    df=json.load(open(D1+'/rigs/default.mhskel'))['bones']
    names=[];
    def add(n):
        if n in names:return
        p=d['bones'][n]['parent']
        if p:add(p)
        names.append(n)
    for n in d['bones']:add(n)
    ref={}
    for n,b in d['bones'].items():
        for r in (b.get('weights_reference') or b.get('reference') or []):ref[r]=n
    def owner(b):
        while b and b not in ref:b=df[b]['parent']
        return ref.get(b,'pelvis')
    nV=len(base()[0]);M=np.zeros((nV,len(names)))
    for b,l in W.items():
        j=names.index(owner(b))
        for v,w in l:M[int(v),j]+=w
    s=M.sum(1,keepdims=True);M=np.where(s>0,M/np.maximum(s,1e-9),0)
    par=[names.index(d['bones'][n]['parent']) if d['bones'][n]['parent'] else -1 for n in names]
    J=[(d['joints'][d['bones'][n]['head']],d['joints'][d['bones'][n]['tail']]) for n in names]
    return names,par,J,M
def joints(V):
    names,par,J,M=rig();return np.array([V[a].mean(0) for a,b in J]),np.array([V[b].mean(0) for a,b in J])
# ---------- утилиты сетки ----------
def tris(F):
    q=F[:,3]!=F[:,2]
    return np.concatenate([F[:,[0,1,2]],F[q][:,[0,2,3]]])
def vnormals(V,F):
    n=np.zeros_like(V);t=tris(F) if F.shape[1]==4 else F
    c=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]])
    for k in range(3):np.add.at(n,t[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def split_uv(V,F,FT,VT,extra=()):
    """объединяет (вершина, uv) → уникальные вершины"""
    a=F.reshape(-1).astype(np.int64)*(len(VT)+1)+FT.reshape(-1);u,inv=np.unique(a,return_inverse=True)
    vi=u//(len(VT)+1);ti=u%(len(VT)+1)
    return vi,ti,inv.reshape(F.shape)
# ---------- калибровка скелета: поворот покой→T-поза и оси сгиба пальцев ----------
from scipy.spatial.transform import Rotation as Ro
def _al(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c);k=a@b
    if s<1e-8:return np.array([0,0,0,1.])
    return Ro.from_rotvec(c/s*np.arctan2(s,k)).as_quat()
def calib(H):
    names,par,J,M=rig();ix={n:i for i,n in enumerate(names)};p=lambda n:H[ix[n]];rt={};curl={}
    for s,sg in (('l',1.),('r',-1.)):
        X=np.array([sg,0,0]);D=np.array([0,-1.,0])
        rt['upperarm_'+s]=_al(p('lowerarm_'+s)-p('upperarm_'+s),X);rt['lowerarm_'+s]=_al(p('hand_'+s)-p('lowerarm_'+s),X)
        fw=p('middle_01_'+s)-p('hand_'+s);fw/=np.linalg.norm(fw);ac=p('pinky_01_'+s)-p('index_01_'+s);n=np.cross(fw,ac)*(-sg);n/=np.linalg.norm(n)
        # кисть: пальцы вдоль X, ладонь вниз
        B0=np.stack([fw,n,np.cross(fw,n)],1);B1=np.stack([X,D,np.cross(X,D)],1);rt['hand_'+s]=Ro.from_matrix(B1@B0.T).as_quat()
        rt['thigh_'+s]=_al(p('calf_'+s)-p('thigh_'+s),D);rt['calf_'+s]=_al(p('foot_'+s)-p('calf_'+s),D)
        for f in('index','middle','ring','pinky'):
            for k in(1,2,3):
                a=p(f'{f}_0{k}_{s}');b=p(f'{f}_0{k+1}_{s}') if k<3 else a+(a-p(f'{f}_02_{s}'));c=np.cross(b-a,n);curl[f'{f}_0{k}_{s}']=c/np.linalg.norm(c)
        for k in(1,2,3):
            a=p(f'thumb_0{k}_{s}');b=p(f'thumb_0{k+1}_{s}') if k<3 else a+(a-p(f'thumb_02_{s}'));
            tgt=n*(.75 if k==1 else .55)+(ac/np.linalg.norm(ac))*(.55 if k==1 else .8)+fw*(-.1);c=np.cross(b-a,tgt);curl[f'thumb_0{k}_{s}']=c/np.linalg.norm(c)
    return {k:[round(float(x),5) for x in v] for k,v in rt.items()},{k:[round(float(x),4) for x in v] for k,v in curl.items()}
