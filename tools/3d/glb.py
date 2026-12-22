# Минимальный экспорт GLB: скин, морфы, материалы по имени (текстуры игра подставит сама)
import numpy as np, json, struct
def write(path,bones,parents,heads,prims,extras=None):
    """prims: [{name,pos,nrm,uv,j(N,4),w(N,4),idx,morphs:{name:dpos}}] — позиции в метрах"""
    B=bytearray();views=[];acc=[]
    def add(a,target=None,ctype=None,typ=None,mm=False,norm=False):
        while len(B)%4:B.append(0)
        o=len(B);b=a.tobytes();B.extend(b);v={'buffer':0,'byteOffset':o,'byteLength':len(b)}
        if target:v['target']=target
        views.append(v);d={'bufferView':len(views)-1,'componentType':ctype,'count':len(a),'type':typ}
        if norm:d['normalized']=True
        if mm:d['min']=[float(x) for x in a.min(0)];d['max']=[float(x) for x in a.max(0)]
        acc.append(d);return len(acc)-1
    n=len(bones);nodes=[{'name':b,'translation':[float(x) for x in (heads[i]-(heads[parents[i]] if parents[i]>=0 else 0))]} for i,b in enumerate(bones)]
    for i,p in enumerate(parents):
        if p>=0:nodes[p].setdefault('children',[]).append(i)
    ibm=np.zeros((n,16),dtype=np.float32)
    for i in range(n):
        m=np.eye(4,dtype=np.float32);m[3,:3]=-heads[i];ibm[i]=m.reshape(-1)
    skin={'joints':list(range(n)),'inverseBindMatrices':add(ibm,None,5126,'MAT4'),'skeleton':parents.index(-1)}
    meshes=[];mats=[];mroots=[]
    for p in prims:
        at={'POSITION':add(p['pos'].astype(np.float32),34962,5126,'VEC3',True),'NORMAL':add(p['nrm'].astype(np.float32),34962,5126,'VEC3')}
        if p.get('uv') is not None:at['TEXCOORD_0']=add(p['uv'].astype(np.float32),34962,5126,'VEC2')
        if p.get('col') is not None:at['COLOR_0']=add(p['col'].astype(np.float32),34962,5126,'VEC3')
        at['JOINTS_0']=add(p['j'].astype(np.uint8),34962,5121,'VEC4');at['WEIGHTS_0']=add(p['w'].astype(np.float32),34962,5126,'VEC4')
        ix=p['idx'].astype(np.uint32 if len(p['pos'])>65535 else np.uint16).reshape(-1)
        prim={'attributes':at,'indices':add(ix,34963,5125 if len(p['pos'])>65535 else 5123,'SCALAR'),'material':len(mats)}
        me={'name':p['name'],'primitives':[prim]}
        if p.get('morphs'):
            prim['targets']=[{'POSITION':add(d.astype(np.float32),34962,5126,'VEC3',True)} for d in p['morphs'].values()]
            me['extras']={'targetNames':list(p['morphs'])};me['weights']=[0]*len(p['morphs'])
        mats.append({'name':p['mat'],'doubleSided':bool(p.get('ds'))});meshes.append(me)
        nodes.append({'name':p['name'],'mesh':len(meshes)-1,'skin':0});mroots.append(len(nodes)-1)
    while len(B)%4:B.append(0)
    g={'asset':{'version':'2.0','generator':'kulak-kombat'},'scene':0,'scenes':[{'nodes':[parents.index(-1)]+mroots}],'nodes':nodes,'skins':[skin],'meshes':meshes,'materials':mats,'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(B)}]}
    if extras:g['scenes'][0]['extras']=extras
    J=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();J+=b' '*(-len(J)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,12+8+len(J)+8+len(B)));f.write(struct.pack('<II',len(J),0x4E4F534A));f.write(J);f.write(struct.pack('<II',len(B),0x004E4942));f.write(bytes(B))
    return len(B)
def top4(M):
    j=np.argsort(-M,axis=1)[:,:4];w=np.take_along_axis(M,j,1);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);return j,w
