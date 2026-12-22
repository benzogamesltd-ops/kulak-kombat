# ищет удары: скорость кисти/стопы и вытянутость вперёд
import sys,numpy as np,bvh
for c in sys.argv[1:]:
    n,p,R,P=bvh.load(c);ix={k:i for i,k in enumerate(n)};T=len(P);out=[]
    fw=np.einsum('nij,j->ni',R@R[0].transpose(0,2,1)[None] if False else np.einsum('nij,jk->nik',R[:,ix['Hips']],R[0,ix['Hips']].T),np.array([0,0,1.]));fw[:,1]=0;fw/=np.linalg.norm(fw,axis=1,keepdims=True)
    for nm,a,b in [('RH','RightArm','RightHand'),('LH','LeftArm','LeftHand'),('RF','RightUpLeg','RightFoot'),('LF','LeftUpLeg','LeftFoot')]:
        d=P[:,ix[b]]-P[:,ix[a]];L=np.linalg.norm(d,axis=1);ext=(d*fw).sum(1)
        v=np.zeros(T);v[1:-1]=np.linalg.norm(P[2:,ix[b]]-P[:-2,ix[b]]-(P[2:,ix['Hips']]-P[:-2,ix['Hips']]),axis=1)*15
        hgt=P[:,ix[b],1]
        for i in range(3,T-3):
            if ext[i]>=ext[i-2:i+3].max() and ext[i]>.72*L.max() and v[max(1,i-8):i+1].max()>(45 if 'H' in nm else 55) and (nm[1]=='H' or hgt[i]>5):
                if not out or (i-1)/30-out[-1][0]>.25 or out[-1][1]!=nm:out.append(((i-1)/30,nm,ext[i],hgt[i],v[max(1,i-8):i+1].max()))
    out.sort();print(c,f'{(T-1)/30:.1f}s',' '.join(f'{t:.2f}{k}h{h:.0f}v{v:.0f}' for t,k,e,h,v in out[:60]))
