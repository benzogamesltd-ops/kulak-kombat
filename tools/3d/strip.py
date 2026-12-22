# полоски фигурок: strip.py out.jpg clip:start:end[:n] ...   (секунды, вид «лицом вправо»)
import sys,numpy as np,cv2,bvh
rows=[a.split(':') for a in sys.argv[2:]];CW,CH=112,150;N=16
img=np.full((len(rows)*CH,N*CW,3),32,np.uint8)
SEG=[('Hips','LeftUpLeg'),('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('LeftFoot','LeftToeBase'),('Hips','RightUpLeg'),('RightUpLeg','RightLeg'),('RightLeg','RightFoot'),('RightFoot','RightToeBase'),('Hips','Spine1'),('Spine1','Head'),('Spine1','LeftArm'),('LeftArm','LeftForeArm'),('LeftForeArm','LeftHand'),('Spine1','RightArm'),('RightArm','RightForeArm'),('RightForeArm','RightHand')]
for r,a in enumerate(rows):
    n,p,R,P=bvh.load(a[0]);ix={k:i for i,k in enumerate(n)};s,e=float(a[1]),float(a[2]);ts=np.linspace(s,e,N);mir=len(a)>3 and a[3]=='m'
    f0=min(len(P)-1,1+int(s*30));fw=R[f0,ix['Hips']]@R[0,ix['Hips']].T@np.array([0,0,1.]);
    # среднее направление таза за отрезок
    q=[min(len(P)-1,1+int(t*30)) for t in ts];fw=np.mean([R[i,ix['Hips']]@R[0,ix['Hips']].T@np.array([0,0,1.]) for i in q],0);fw[1]=0;fw/=np.linalg.norm(fw)
    side=np.array([-fw[2],0,fw[0]]);view=fw*.93+side*.36;view/=np.linalg.norm(view)
    fl=P[1:,:,1].min()
    for c,i in enumerate(q):
        X=P[i];o=P[i,ix['Hips']]*0+P[q[0],ix['Hips']]
        pt=lambda j:(int(c*CW+CW*.45+((X[ix[j]]-o)@view)*3.6),int(r*CH+CH-10-(X[ix[j]][1]-fl)*4.3))
        for a1,b1 in SEG:
            col=(90,170,255) if 'Right' in b1 or 'Right' in a1 else (255,190,90) if 'Left' in b1 or 'Left' in a1 else (230,230,230)
            cv2.line(img,pt(a1),pt(b1),col,2,cv2.LINE_AA)
        cv2.circle(img,pt('Head'),6,(230,230,230),-1,cv2.LINE_AA);cv2.putText(img,f'{ts[c]:.2f}',(c*CW+3,r*CH+12),0,.36,(160,160,160),1,cv2.LINE_AA)
    cv2.putText(img,a[0],(3,r*CH+CH-4),0,.42,(80,255,160),1,cv2.LINE_AA)
cv2.imwrite(sys.argv[1],img,[1,82]);print(img.shape)
