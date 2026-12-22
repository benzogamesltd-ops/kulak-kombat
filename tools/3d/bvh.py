import numpy as np, functools
@functools.lru_cache(None)
def load(name,step=4):
    """BVH → имена суставов, родители, глобальные повороты (T,J,3,3) и позиции (T,J,3); 120→30 кадров/с. Кадр 0 — T-поза."""
    L=open(f'/home/claude/src/cmu/{name}.bvh').read().split('\n');names=[];par=[];off=[];ch=[];st=[];i=0;cur=-1;end=False
    while True:
        p=L[i].split();i+=1
        if not p:continue
        if p[0] in('ROOT','JOINT'):names.append(p[1]);par.append(cur);off.append(None);ch.append(None);st.append(cur);cur=len(names)-1;end=False
        elif p[0]=='End':end=True;st.append(('e',cur))
        elif p[0]=='OFFSET':
            if not end:off[cur]=[float(x) for x in p[1:4]]
        elif p[0]=='CHANNELS':ch[cur]=[c for c in p[2:]]
        elif p[0]=='}':
            x=st.pop()
            if isinstance(x,tuple):end=False
            else:cur=x
        elif p[0]=='MOTION':break
    while not L[i].startswith('Frame Time'):i+=1
    i+=1;D=np.array([[float(x) for x in l.split()] for l in L[i:] if l.strip()])
    D=np.concatenate([D[:1],D[1::step]]);n=len(D);J=len(names);off=np.array(off)
    R=np.zeros((n,J,3,3));P=np.zeros((n,J,3));k=0
    def rot(ax,a):
        c,s=np.cos(a),np.sin(a);m=np.zeros((len(a),3,3));m[:,0,0]=m[:,1,1]=m[:,2,2]=1
        i1,i2={'X':(1,2),'Y':(2,0),'Z':(0,1)}[ax];m[:,i1,i1]=c;m[:,i1,i2]=-s;m[:,i2,i1]=s;m[:,i2,i2]=c;return m
    for j in range(J):
        l=np.broadcast_to(np.eye(3),(n,3,3)).copy();t=np.broadcast_to(off[j],(n,3)).copy()
        for c in ch[j]:
            v=D[:,k];k+=1
            if c.endswith('position'):t[:,'XYZ'.index(c[0])]=v+(0 if True else 0)
            else:l=l@rot(c[0],np.radians(v))
        if par[j]<0:R[:,j]=l;P[:,j]=t
        else:R[:,j]=R[:,par[j]]@l;P[:,j]=P[:,par[j]]+np.einsum('nij,nj->ni',R[:,par[j]],t)
    return names,par,R,P
