# Клипы: повороты относительно T-позы (родитель→кость), корень в долях высоты таза. «Вперёд» = +Z.
import numpy as np, json, base64, bvh
from scipy.spatial.transform import Rotation as Ro
BN=['pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','upperarm_l','lowerarm_l','hand_l','clavicle_r','upperarm_r','lowerarm_r','hand_r','thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r']
PA=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,16,0,18,19,20]
SRC=['Hips','LowerBack','Spine','Spine1','Neck1','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase']
SW=[0,1,2,3,4,5,10,11,12,13,6,7,8,9,18,19,20,21,14,15,16,17]
def clip(src,t0,t1,face='hips',mirror=False,yaw=0,contact=None,loop=False,drift=1,air=False,wrist=.35,ff=None,smooth=1):
    n,p,R,P=bvh.load(src);ix={k:i for i,k in enumerate(n)};a,b=1+int(round(t0*30)),1+int(round(t1*30));F=np.arange(a,min(b,len(P)-1)+1)
    hipH=P[0,ix['Hips'],1]-P[0,ix['LeftFoot'],1]+.8
    D=np.stack([np.einsum('nij,jk->nik',R[F,ix[s]],R[0,ix[s]].T) for s in SRC],1)
    X=P[F,ix['Hips']].copy();fl=min(P[1:,ix['LeftToeBase'],1].min(),P[1:,ix['RightToeBase'],1].min(),P[1:,ix['LeftFoot'],1].min()-1)
    fr=lambda t:min(len(P)-1,1+int(round(t*30)))
    if face=='hips':v=np.einsum('nij,j->i',D[:,0],np.array([0,0,1.]))
    elif face=='chest':v=np.einsum('nij,j->i',D[:,3],np.array([0,0,1.]))
    elif face[0]=='@':  # '@RightHand:17.46' — направление на точку удара
        s,t=face[1:].split(':');i=fr(float(t));v=P[i,ix[s]]-P[i,ix['Hips']]
    elif face[0]=='>':  # движение таза
        v=X[-1]-X[0]
    v=v*[1,0,1];ang=np.arctan2(v[0],v[2])+np.radians(yaw)
    A=Ro.from_euler('y',-ang).as_matrix();D=np.einsum('ij,nbjk->nbik',A,D);X=(X-[X[0,0],0,X[0,2]])@A.T
    X[:,1]=(P[F,ix['Hips'],1]-fl)
    if mirror:
        M=np.diag([-1.,1,1]);D=np.einsum('ij,nbjk,kl->nbil',M,D[:,SW],M);X=X*[-1,1,1]
    X=X/(hipH+.0);k=np.linspace(0,1,len(X))[:,None]
    if drift:X[:,[0,2]]-=k*X[-1:,[0,2]]*drift
    L=np.empty_like(D)
    for i,q in enumerate(PA):L[:,i]=D[:,i] if q<0 else np.einsum('nji,njk->nik',D[:,q],D[:,i])
    Q=np.stack([Ro.from_matrix(L[:,i]).as_quat() for i in range(len(BN))],1)
    for i in (9,13): # кисти: гасим излом запястья
        Q[:,i]=(Ro.from_rotvec(Ro.from_quat(Q[:,i]).as_rotvec()*wrist)).as_quat()
    for t in range(1,len(Q)):
        s=np.sign((Q[t]*Q[t-1]).sum(-1,keepdims=True));s[s==0]=1;Q[t]*=s
    if smooth:
        q=np.pad(Q,((1,1),(0,0),(0,0)),'edge');Q=(q[:-2]+2*q[1:-1]+q[2:])/4;x=np.pad(X,((1,1),(0,0)),'edge');X=(x[:-2]+2*x[1:-1]+x[2:])/4
    Q/=np.linalg.norm(Q,axis=-1,keepdims=True)
    if loop: # сшиваем начало и конец
        m=max(3,int(len(Q)*.28));w=(np.linspace(0,1,m+1)[1:]**2*(3-2*np.linspace(0,1,m+1)[1:]))
        A0=Q[:m].copy();n2=len(Q)-m
        for j in range(m):
            z=Q[n2+j].copy();s=np.sign((z*A0[j]).sum(-1,keepdims=True));z=z*(1-w[j])+A0[j]*s*w[j];Q[n2+j]=z/np.linalg.norm(z,axis=-1,keepdims=True);X[n2+j]=X[n2+j]*(1-w[j])+(X[j]*w[j])
        Q=Q[m-1:];X=X[m-1:]
    c=None if contact is None else (contact-t0)/(t1-t0)
    return dict(q=Q,x=X,d=t1-t0,c=c,loop=loop,air=air)
def pack(cl,meta=None):
    out={};B=bytearray()
    for n,c in cl.items():
        q=np.clip(np.round(c['q']*32767),-32767,32767).astype('<i2');x=np.clip(np.round(c['x']*8000),-32767,32767).astype('<i2')
        out[n]={'o':len(B)//2,'n':len(q),'d':round(float(c['d']),3)}
        if c.get('c') is not None:out[n]['c']=round(float(c['c']),3)
        if c.get('loop'):out[n]['l']=1
        if c.get('air'):out[n]['a']=1
        B+=np.concatenate([q.reshape(len(q),-1),x],1).astype('<i2').tobytes()
    return {'bones':BN,'clips':out,'b64':base64.b64encode(bytes(B)).decode()}

# ── правка клипов: суставы в осях T-позы ──
IDX={b:i for i,b in enumerate(BN)}
def qm(a,b):return (Ro.from_quat(a)*Ro.from_quat(b)).as_quat()
def slerp(a,b,k):
    s=np.sign((a*b).sum(-1,keepdims=True));s[s==0]=1;q=a*(1-k)+b*s*k;return q/np.linalg.norm(q,axis=-1,keepdims=True)
def mrot(a,b):
    a=np.array(a,float);b=np.array(b,float);a/=np.linalg.norm(a);b/=np.linalg.norm(b);v=np.cross(a,b);c=a@b;n=np.linalg.norm(v)
    return Ro.identity() if n<1e-6 else Ro.from_rotvec(v/n*np.arctan2(n,c))
def arm(c,side,up,fo,k=1.,tw=0,ftw=0,hand=0):
    """ставит руку: up/fo — направления плеча и предплечья в осях груди (x — наружу, y — вверх, z — вперёд)"""
    sg=1 if side=='l' else -1;X=[sg,0,0];U=mrot(X,np.array(up)*[sg,1,1])*Ro.from_rotvec(np.radians(tw)*np.array(X,float));Fo=mrot(X,np.array(fo)*[sg,1,1])*Ro.from_rotvec(np.radians(ftw)*np.array(X,float));n=len(c['q']);k=np.broadcast_to(np.asarray(k,float),(n,))[:,None]
    cl=c['q'][:,IDX['clavicle_'+side]];u=np.stack([(Ro.from_quat(q).inv()*U).as_quat() for q in cl]);c['q'][:,IDX['upperarm_'+side]]=slerp(c['q'][:,IDX['upperarm_'+side]],u,k);f=(U.inv()*Fo).as_quat();c['q'][:,IDX['lowerarm_'+side]]=slerp(c['q'][:,IDX['lowerarm_'+side]],np.tile(f,(n,1)),k);c['q'][:,IDX['hand_'+side]]=slerp(c['q'][:,IDX['hand_'+side]],np.tile([0,0,0,1.],(n,1)),k*.8);return c
def flex(c,side,deg,k=1.):
    sg=-1 if side=='l' else 1;n=len(c['q']);k=np.broadcast_to(np.asarray(k,float),(n,))[:,None];f=Ro.from_euler('y',sg*deg,degrees=True).as_quat();j=IDX['lowerarm_'+side];c['q'][:,j]=slerp(c['q'][:,j],np.tile(f,(n,1)),k);return c
def add(c,bone,ax,deg):
    n=len(c['q']);d=np.broadcast_to(np.asarray(deg,float),(n,));j=IDX[bone];r=Ro.from_rotvec(np.array(ax,float)[None]*np.radians(d)[:,None]);c['q'][:,j]=(r*Ro.from_quat(c['q'][:,j])).as_quat();return c
def mixparts(a,b,bones,k=1.):
    """кости bones берём из b (растягивая по времени)"""
    n=len(a['q']);m=len(b['q']);t=np.linspace(0,m-1,n);i=np.minimum(t.astype(int),m-2);f=(t-i)[:,None];k=np.broadcast_to(np.asarray(k,float),(n,))[:,None]
    for x in bones:j=IDX[x];q=slerp(b['q'][i,j],b['q'][i+1,j],f);a['q'][:,j]=slerp(a['q'][:,j],q,k)
    return a
def lower(a,b):
    """низ из b, верх из a"""
    a=mixparts(a,b,['thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r']);n=len(a['q']);t=np.linspace(0,len(b['x'])-1,n);a['x']=np.stack([np.interp(t,np.arange(len(b['x'])),b['x'][:,k]) for k in range(3)],1);return a
def hold(c,i,n=2):
    q=c['q'][i:i+1];x=c['x'][i:i+1]*[0,1,0];return dict(q=np.repeat(q,n,0),x=np.repeat(x,n,0),d=.5,c=None,loop=False,air=False)
def bump(n,a,b,c_,d):t=np.linspace(0,1,n);f=lambda e0,e1:np.clip((t-e0)/(e1-e0),0,1)**2*(3-2*np.clip((t-e0)/(e1-e0),0,1));return f(a,b)*(1-f(c_,d))
ARMS=['clavicle_l','upperarm_l','lowerarm_l','hand_l','clavicle_r','upperarm_r','lowerarm_r','hand_r']
CL={}
def build():
    C=CL
    C['idle']=clip('15_13',11.35,12.95,'@RightHand:10.57',mirror=True,loop=True)
    C['idle2']=clip('14_02',39.95,41.2,'@RightHand:43.2',mirror=True,loop=True)
    C['jab']=clip('79_08',1.82,2.42,'@LeftHand:2.07',contact=2.07)
    C['cross']=clip('13_17',17.15,17.85,'@RightHand:17.46',contact=17.46)
    C['upper']=clip('17_10',17.72,18.42,'@RightHand:18.07',contact=18.07)
    C['front']=clip('135_04',2.72,3.62,'@RightFoot:3.24',contact=3.24)
    C['round']=clip('135_07',6.08,7.3,'@RightFoot:6.72',contact=6.72)
    C['low']=clip('74_03',1.55,2.4,'@RightFoot:1.94',contact=1.96)
    C['knee']=clip('86_06',51.7,52.8,'@RightLeg:52.24',contact=52.24)
    C['chop']=clip('86_06',49.45,50.7,'@RightHand:50.05',contact=50.09)
    C['spink']=clip('88_06',0,1.02,'@LeftFoot:0.63',contact=.6,air=True)
    C['fall']=clip('90_18',.55,1.9,'hips',drift=0)
    C['jumpk']=clip('90_05',1.95,2.75,'@LeftFoot:2.5',contact=2.46,air=True)
    # ходьба: ноги шага, верх — боевая стойка
    w=clip('08_01',0.03,1.12,'>',loop=True);n=len(w['q']);g=clip('15_13',11.35,12.95,'@RightHand:10.57',mirror=True,loop=True);t=np.linspace(0,len(g['q'])-1,n).astype(int);gu=dict(q=g['q'][t].copy(),x=g['x'][t].copy(),d=w['d'],c=None,loop=True,air=False)
    pel=gu['q'][:,0].copy();wk=lower(gu,w);yv=Ro.from_quat(pel[0]).as_euler('yxz')[0]*.45;wk['q'][:,0]=(Ro.from_quat(w['q'][:,0])).as_quat();wk['q'][:,1]=(Ro.from_euler('y',yv)*Ro.from_quat(wk['q'][:,1])).as_quat();add(wk,'pelvis',[1,0,0],6);wk['d']=.92;C['walk']=wk
    # локоть: прямой, у которого рука сложена
    e=clip('13_17',17.10,17.85,'@RightHand:17.46',contact=17.46,yaw=-8);k=bump(len(e['q']),.08,.34,.66,.92);flex(e,'r',148,k);add(e,'upperarm_r',[0,0,1],-14*k);add(e,'spine_02',[0,1,0],16*k);C['elbow']=e
    # толчок двумя руками (заряд)
    p=clip('13_17',17.05,17.95,'@RightHand:17.46',contact=17.46);k=bump(len(p['q']),.10,.44,.68,.95);arm(p,'l',[.18,-.05,1],[-.02,.10,1],k,ftw=-60);arm(p,'r',[.18,-.05,1],[-.02,.10,1],k,ftw=-60);C['push']=p
    C['throw']=clip('111_33',5.95,7.05,'>',contact=6.62)
    C['slash']=clip('02_07',6.55,7.85,'hips',contact=7.18)
    # блок
    b=clip('15_13',11.35,12.95,'@RightHand:10.57',mirror=True,loop=True);arm(b,'l',[.10,-.42,.80],[-.22,.92,.18],1,ftw=70);arm(b,'r',[.16,-.52,.72],[-.10,.92,.22],1,ftw=70);add(b,'spine_01',[1,0,0],9);add(b,'neck_01',[1,0,0],10);C['block']=b
    # прыжок
    C['jump']=clip('16_01',.78,1.52,'hips',air=True);C['air']=hold(C['jumpk'],4)
    # победа, радость, пляска
    fx_=clip('80_43',1.4,3.9,'hips',loop=True);n=len(fx_['q']);t=np.linspace(0,2*np.pi,n);arm(fx_,'l',[.96,.08,.14],[-.22,.94,.16],1);arm(fx_,'r',[.96,.08,.14],[-.22,.94,.16],1);[add(fx_,'lowerarm_'+q,[0,0,1],(7 if q=='l' else -7)*np.sin(t*3)) for q in 'lr'];add(fx_,'spine_02',[1,0,0],-6);C['flex']=fx_;C['cheer']=clip('79_69',3.15,4.25,'hips');C['dance']=clip('90_30',6.35,8.85,'hips',loop=True)
    v=clip('80_43',1.4,3.9,'hips',loop=True);n=len(v['q']);t=np.linspace(0,2*np.pi,n);arm(v,'r',[.30,.95,.10],[.10,1,.05],1);add(v,'lowerarm_r',[0,0,1],10*np.sin(t*2));arm(v,'l',[.62,-.72,.10],[-.55,-.35,.35],.85);C['win']=v
    s_=clip('80_43',1.4,3.4,'hips',loop=True);arm(s_,'r',[.92,.02,.30],[-.62,.62,.18],1,ftw=30);arm(s_,'l',[.16,-1,.02],[.05,-1,.12],1);C['salute']=s_
    c_=clip('80_43',1.4,3.9,'hips',loop=True);arm(c_,'l',[.30,-.88,.38],[-.92,.05,.42],1);arm(c_,'r',[.30,-.80,.46],[-.92,.18,.50],1);C['crossed']=c_
    q=clip('80_43',1.4,3.9,'hips',loop=True);C['stand']=q
    d_=clip('18_10',2.0,4.4,'chest',loop=True);C['taunt']=d_
    h=clip('15_13',11.35,12.95,'@RightHand:10.57',mirror=True,loop=True);add(h,'spine_02',[1,0,0],26);add(h,'neck_01',[1,0,0],22);arm(h,'l',[.30,-.95,.15],[-.10,-.80,.55],.8);arm(h,'r',[.30,-.95,.15],[-.20,-.75,.6],.8);C['dizzy']=h
    z=clip('80_43',1.4,3.4,'hips',loop=True);arm(z,'r',[.28,-.62,.74],[.06,.93,.36],1,ftw=-80);arm(z,'l',[.80,-.62,-.12],[-.72,-.52,.42],1);C['statue']=hold(z,3)
    return C
if __name__=='__main__':
    build();json.dump(pack(CL),open('/home/claude/k3/build/anim.json','w'));print({k:(len(v['q']),round(v['d'],2),v['c'] and round(v['c'],2)) for k,v in CL.items()})
