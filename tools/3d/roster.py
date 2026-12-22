from chars import *
R={}
def reg(f):R[f.__name__[2:]]=f;return f
# ───────── ГЕРОИ ─────────
@reg
def c_iskra():
    s=Char('iskra',dict(gender=0,age=.49,weight=.42,muscle=.78,height=.55,prop=.85),tall=1.70,det={'nose/nose-scale-horiz':-.25,'mouth/mouth-scale-horiz':.15,'chin/chin-triangle':.35,'eyes/*-eye-scale':.12,'cheek/*-cheek-bones':.3,'eyebrows/eyebrows-angle':.2 if os.path.exists(m.T+'/eyebrows/eyebrows-angle-up.target') else 0})
    g='male_casualsuit02';s.garment(g);q=Paint(s,g);t=q.top();q.clean(t,16).color(t,'#1f6fd6',flat=.25);q.color(q.low,'#1a2433',gain=1.0,flat=.35)
    a=(q.arm>.4)&t
    for z in(-.13,.13):q.flat(a&(np.abs(q.ad[...,2]-z)<.055)&(q.ad[...,1]>.05),'#f4f6fa')
    for z in(-.13,.13):q.flat(q.low&(np.abs(q.P[...,2]-(np.where(True,s.H[IX['thigh_l'],2],0)*(1-q.lt)+s.H[IX['foot_l'],2]*q.lt)-z)<.05)&(q.ld[...,0]*q.sx>.1),'#f4f6fa')
    zp=t&(q.N[...,2]>.3)&(np.abs(q.P[...,0])<.045)&(q.arm<.3);q.flat(zp,'#e8edf4',.9)
    q.flat(t&(q.arm<.35)&(q.P[...,1]>s.H[IX['neck_01'],1]-.28)&(q.N[...,1]<.9),'#f4f6fa',.92);q.flat(t&(q.P[...,1]<s.H[IX['pelvis'],1]+.05)&(q.arm<.3),'#14365f',.8);q.grime(.10).save()
    s.shoes('shoes05');s.hair('ponytail01','#e7b53a');s.extras['hairL']=.10
    s.face('eyebrow006','#8a6420','eyelashes02','blue')
    s.skin('young_lightskinned_female_diffuse',(1.03,1.0,.97),lambda s,A:lips(s,A,'#b4504e',.45));s.body(gloves=1)
    # повязка на лбу
    hd=s.headD();y=s.eye[1]+.62
    band(s,'band','#f5c21b',y,.15,.17)
    wraps(s,'#eef1f5');return s
def lips(s,A,c,k):
    P,N,mk=s.skinpos();l=np.exp(-(((P[...,0])/.3)**2+((P[...,1]-s.mouth[1])/.085)**2)**1.6)*smooth(s.mouth[2]-.35,s.mouth[2]-.12,P[...,2]);return A*(1-l[...,None]*k)+hx(c)*l[...,None]*k
def band(s,n,c,y,h,off,c2=None,knot=True,tilt=.22,bone='head'):
    """повязка вокруг головы: на лбу плотно, на волосах чуть шире"""
    f=s.headD();yc=lambda P:y+.30*tilt*(P[:,2]-s.cz)*1.6-.10
    def d(P):
        o=off*(.30+.70*smooth(s.nose[2]-.25,s.cz-.1,P[:,2]));sh=np.abs(f(P)-o)-.028;return SI(sh,np.abs(P[:,1]-yc(P))-h,.03)
    s.sdf(n,d,[-1.15,y-.8,s.back-.5],[1.15,y+.8,s.nose[2]+.4],.040,c if c2 is None else (lambda V,N:np.where((np.abs(V[:,1]-yc(V))<h*.42)[:,None],hx(c2),hx(c))),tris=1500)
    if knot:s.sdf(n+'k',lambda P:U(sEll(P,np.array([0,y-.25,s.back-.12]),np.array([.15,.12,.11])),sCap(P,[.03,y-.28,s.back-.15],[.16,y-1.0,s.back-.36],.07,.035),sCap(P,[-.03,y-.28,s.back-.15],[-.2,y-.9,s.back-.28],.07,.035)),[-.5,y-1.3,s.back-.6],[.5,y+.1,s.back+.2],.04,c,tris=460)
def wraps(s,c,c2=None):
    s.extras['glove']=c
@reg
def c_tihiy():
    s=Char('tihiy',dict(gender=1,age=.56,weight=.72,muscle=1.0,height=.78,prop=.6),tall=1.95,det={'chin/chin-width':.6,'chin/chin-jaw-drop':.3,'nose/nose-scale-horiz':.35,'head/head-square':.5,'neck/neck-scale-horiz':.6,'neck/neck-scale-depth':.5,'forehead/forehead-nubian':.2 if os.path.exists(m.T+'/forehead/forehead-nubian-up.target') else 0})
    g='male_casualsuit04';s.garment(g);q=Paint(s,g);t=q.top();q.clean(t,16).color(t,'#1e6b47',flat=.2);q.color(q.low,'#2b2f33',flat=.25);q.decal(label('ТИХО','#dfe9df',size=120),0,s.H[IX['spine_03'],1]+1.35,1.9,a=.85);q.grime(.16).save()
    s.shoes('shoes02','#3a2c22');s.face('eyebrow001','#1c1512','eyelashes01','brown')
    s.skin('middleage_lightskinned_male_diffuse2',(.93,.87,.80),lambda s,A:tattoo(s,stubble(s,A,.75,'#17120f',scalp=.55)));s.body(gloves=1);wraps(s,'#cfc8b8');return s
def tattoo(s,A):
    P,N,mk=s.skinpos();H=s.H
    for sd in('l','r'):
        a,b=H[IX['upperarm_'+sd]],H[IX['lowerarm_'+sd]];d=b-a;t=((P-a)@d)/(d@d);u=P-(a+d*t[...,None]);w=(np.linalg.norm(u,axis=-1)<1.0)
        for c0 in(.62,.72,.82):
            z=np.abs(t-c0-.02*np.abs(((np.arctan2(u[...,2],u[...,1])*6/np.pi)%2)-1))<.018;k=(z&w&mk)[...,None]*.62;A=A*(1-k)+hx('#1d2a3a')*k
    return A
@reg
def c_barb():
    s=Char('barb',dict(gender=1,age=.52,weight=.42,muscle=.80,height=.62,prop=.8),tall=1.84,det={'cheek/*-cheek-bones':.5,'chin/chin-triangle':.25,'nose/nose-hump':.3,'head/head-fat':-.4,'eyes/*-eye-height1':-.2})
    g='male_casualsuit05';s.garment(g);q=Paint(s,g);t=q.top();col=q.src;stripe=t&(np.abs(col[...,0]-col[...,1])>.09)|(t&(col.mean(-1)>.55));import cv2;stripe=cv2.dilate(stripe.astype(np.uint8),np.ones((9,9)))>0;isl=t&~stripe
    lab=shirtmask(q);q.clean(lab,10);q.color(t&~lab,'#8e1420',flat=.1,gain=1.05);q.color(lab,'#17171b',flat=.6);q.color(q.low,'#15161a',flat=.2,gain=1.1);q.grime(.12).save();s.extras['rough']=.48
    s.shoes('shoes01','#191919');s.hair('short01','#cfd6dc');s.extras['hairL']=.045;s.face('eyebrow010','#8d9499','eyelashes01','grey')
    s.skin('young_lightskinned_male_diffuse2',(.98,.93,.90),lambda s,A:scar(s,stubble(s,A,.42,'#5a5450')));s.body(gloves=1);wraps(s,'#141416');s.extras['gloveL']=1;return s
def shirtmask(q):
    """полосатая рубашка под курткой suit05 — по островкам развёртки"""
    c=q.src;st=(np.abs(c[...,0]-c[...,1])>.16);import cv2;lab=q.lab;F=q.px['F'];FT=q.px['FT'];VT=q.px['VT'];uv=VT[FT].mean(1);x=np.clip((uv[:,0]*q.size).astype(int),0,q.size-1);y=np.clip(((1-uv[:,1])*q.size).astype(int),0,q.size-1);B=cv2.blur(st.astype(np.float32),(25,25));v=B[y,x];li=lab[F[:,0]];sc=np.array([v[li==k].mean() if (li==k).any() else 0 for k in range(lab.max()+1)]);low=np.array([q.V[lab==k,1].mean()<q.s.H[IX['pelvis'],1]-.6 for k in range(lab.max()+1)]);a=raster(((sc>.18)&~low)[lab].astype(float)[:,None],F,FT,VT,q.size);return a[...,0]>.5
def scar(s,A):
    P,N,mk=s.skinpos();x0=s.eR[0]-.03;d=np.abs(P[...,0]-(x0+.10*(P[...,1]-s.eye[1])));k=smooth(.045,.015,d)*smooth(s.eye[1]-.62,s.eye[1]-.5,P[...,1])*smooth(s.eye[1]+.5,s.eye[1]+.38,P[...,1])*(P[...,2]>s.cz);k=k[...,None]*.6;return A*(1-k)+hx('#c98078')*k
@reg
def c_babulya():
    s=Char('babulya',dict(gender=0,age=.93,weight=.74,muscle=.45,height=.25,prop=.35),tall=1.58,det={'nose/nose-scale-vert':.4,'nose/nose-scale-horiz':.5,'nose/nose-point':.4,'chin/chin-prominent':.4,'head/head-round':.4,'cheek/*-cheek-volume':.4,'mouth/mouth-scale-vert':-.3})
    g='male_casualsuit05';s.garment(g,parts=('top',),keeplegs=True);q=Paint(s,g);sh=shirtmask(q);q.clean(q.top(),7);q.color(q.top()&~sh,'#6d3f86',flat=.2);q.color(sh,'#efe7d6',flat=.5)
    kn=(np.sin(q.P[...,1]*70)*.5+.5)*.12;q.A=q.A*(1-kn*(q.top()&~sh))[...,None];q.save()
    def sk(P,N,mk):
        A=np.ones(P.shape)*hx('#3a3346');A=A*(1+.12*np.sin(np.arctan2(P[...,0],P[...,2])*26))[...,None];ap=(np.abs(P[...,0])<1.05+.12*(s.H[IX['pelvis'],1]-P[...,1])*.4)&(P[...,2]>.2);A=np.where(ap[...,None],hx('#f1eadb')*(1-.06*np.abs(np.sin(P[...,0]*9)))[...,None],A);y0=s.H[IX['calf_l'],1]-1.9
        A=ornament(P,y0+.75,.34,3.2,'#c21a2b','#f1eadb',A,ap);A=ornament(P,y0+.12,.20,4,'#c21a2b','#3a3346',A,~ap);return A
    skirt(s,s.H[IX['calf_l'],1]-2.0,.28,sk,flare=.10,tuck=s.H[IX['pelvis'],1]-1.0);s.shoes('shoes04','#4a4642')
    s.face('eyebrow002','#b9b2aa','eyelashes01','blue');s.skin('old_lightskinned_female_diffuse',(1.0,.95,.92),lambda s,A:lips(s,A,'#a85a56',.3));s.body()
    f=s.headD();oc=np.array([0,s.eye[1]-.28,s.nose[2]-.15])
    kos=lambda V,N:np.where(((np.abs(np.hypot(V[:,0]/.80,(V[:,1]-oc[1])/1.02)-1.10)<.055)&(V[:,2]>s.cz))[:,None],hx('#f6f1e6'),hx('#f6f1e6'))
    def sc(P):
        o=.17+.16*smooth(s.chin[1]+.2,s.chin[1]-.8,P[:,1]);hole=np.maximum((np.hypot(P[:,0]/.80,(P[:,1]-oc[1])/1.02)-1)*.8,(s.cz+.1)-P[:,2]);return SI(SI(np.abs(f(P)-o)-.05+noise(P,.9,2)*.03,-hole,.05),(s.chin[1]-.55)-P[:,1]-.75*np.maximum(0,s.cz+.3-P[:,2]),.05)
    pts=[]
    for a in np.radians(np.linspace(-58,238,34)):
        x,y=.80*1.03*np.cos(a),oc[1]+1.02*1.03*np.sin(a);z=np.linspace(s.nose[2]+.5,s.cz-.1,60);Z=f(np.stack([z*0+x,z*0+y,z],1))-.17-.16*smooth(s.chin[1]+.2,s.chin[1]-.8,y);k=np.where(Z<0)[0];pts.append([x,y,z[k[0]] if len(k) else s.cz])
    pts=np.array(pts);pts[1:-1]=(pts[:-2]+pts[1:-1]*2+pts[2:])/4;s.sdf('kant',lambda P:tubeP(P,pts,[.075]*34),pts.min(0)-.25,pts.max(0)+.25,.045,'#c21a2b',tris=1300,near=1)
    s.sdf('scarf',sc,[-1.8,s.chin[1]-2.0,s.back-1.0],[1.8,s.top+.6,s.nose[2]+.4],.055,kos,tris=3000,near=1)
    s.sdf('knot',lambda P:U(sEll(P,np.array([0,s.chin[1]-.28,s.chin[2]+.02]),np.array([.17,.15,.14])),sCap(P,[.05,s.chin[1]-.32,s.chin[2]+.04],[.34,s.chin[1]-1.05,s.chin[2]+.36],.10,.17),sCap(P,[-.05,s.chin[1]-.32,s.chin[2]+.04],[-.30,s.chin[1]-.98,s.chin[2]+.38],.10,.16)),[-.8,s.chin[1]-1.5,s.chin[2]-.4],[.8,s.chin[1]+.2,s.chin[2]+.9],.05,lambda V,N:np.where((V[:,1]<s.chin[1]-.86)[:,None],hx('#c21a2b'),hx('#f6f1e6')),tris=800,near=1)
    glasses(s,'#5a3a22',r=.28);s.extras['head']=1.18;return s
@reg
def c_tapki():
    s=Char('tapki',dict(gender=1,age=.62,weight=.72,muscle=.5,height=.55,prop=.4),tall=1.78,det={'stomach/stomach-tone':-.3,'nose/nose-scale-horiz':.4,'nose/nose-scale-depth':.3,'head/head-round':.4,'ears/*-ear-wing':.6})
    g='male_casualsuit04';s.garment(g);q=Paint(s,g);t=q.top();q.clean(t,14).color(t,'#f0eee8',flat=.45,gain=.98);y=s.H[IX['spine_03'],1]+.25;q.flat(t&(np.abs(q.P[...,1]-y)<.36)&(q.arm<.5),'#c0202e');q.color(q.low,'#24457e',flat=.45)
    for z in(-.12,.12):q.flat(q.low&(np.abs(q.ld[...,2]-z)<.05)&(q.ld[...,0]*q.sx>.1),'#f0eee8')
    st=noise(q.P,.8,7);q.A=q.A*(1-.18*np.clip(st-.35,0,1)*(t))[...,None];q.save()
    px=m.proxy('clothes/shoes01/shoes01');s.hide&=~(s.V[:,1]<s.H[IX['foot_l'],1]+1.4)
    def sock(s,A):
        A=stubble(s,A,.62,'#2b211a');P,N,mk=s.skinpos();k=((P[...,1]<s.H[IX['foot_l'],1]+1.25)&(np.abs(P[...,0])<3))[...,None];c=np.where((np.abs(P[...,1]-(s.H[IX['foot_l'],1]+.95))<.09)[...,None],hx('#c0202e'),hx('#e9e6de'));return np.where(k,c*(1+.08*np.sin(P[...,0]*60))[...,None],A)
    s.hair('short02','#6b4423');s.extras['hairL']=.05;s.face('eyebrow009','#3c2614','eyelashes01','green');s.skin('middleage_lightskinned_male_diffuse',(1.02,.95,.90),sock);s.body();mustache(s,'#5a3a20',w=.40,th=.10,droop=.10)
    for sd in('l','r'):
        a,b=s.H[IX['foot_'+sd]],s.H[IX['ball_'+sd]];C=np.array([(a[0]+b[0])/2+(b[0]-a[0])*.35,s.floor,(a[2]+b[2])/2+.42]);d=b-a;ya=np.degrees(np.arctan2(d[0],d[2]));f=bodyD(s,['foot_'+sd,'ball_'+sd],key='ft'+sd)
        pl=lambda V,N:np.where((((np.floor(V[:,0]*4.2)+np.floor(V[:,2]*4.2)+np.floor(V[:,1]*4.2))%2)>0)[:,None],hx('#7a2f28'),hx('#c9b48a'))
        s.sdf('sole',lambda P,C=C,ya=ya:(lambda q:SI(np.hypot((q[:,0]-C[0])/(.62+.10*smooth(-.2,1.0,q[:,2]-C[2])),(q[:,2]-C[2])/1.62)-1,np.abs(q[:,1]-C[1]+.02)-.09,.04))(rotP(P,C,(0,1,0),-ya)),C-[1.1,.4,2.0],C+[1.1,.4,2.0],.07,'#3a2a20',tris=300,near=1)
        s.sdf('toe',lambda P,f=f,b=b:SI(SI(np.abs(f(P)-.10)-.05,(b[2]-.62)-P[:,2]+.25*(P[:,1]-s.floor),.05),s.floor+.02-P[:,1],.03),[b[0]-1,s.floor-.2,b[2]-1.2],[b[0]+1,s.floor+1.5,b[2]+1.6],.06,pl,tris=800,near=1)
    return s
@reg
def c_it():
    s=Char('it',dict(gender=1,age=.5,weight=.30,muscle=.38,height=.72,prop=.55),tall=1.86,det={'head/head-fat':-.3,'nose/nose-scale-vert':.3,'nose/nose-hump':.3,'chin/chin-width':-.4,'ears/*-ear-wing':.5,'neck/neck-scale-vert':.3})
    g='male_casualsuit02';s.garment(g);q=Paint(s,g);t=q.top();q.clean(t,15).color(t,'#383c54',flat=.2,gain=1.1);q.color(q.low,'#3c5a86',flat=.1);y=s.H[IX['spine_03'],1]+1.45;q.decal(label('</>','#7df9ff',size=130),0,y,1.75);q.decal(label('404','#7df9ff',size=130),0,y,1.7,front=False);q.flat(t&(q.P[...,1]<s.H[IX['pelvis'],1]+.05)&(q.arm<.3),'#1d1f2a');q.flat(t&(q.fore>.5)&(q.at>.93),'#1d1f2a');q.save()
    s.shoes('shoes05','#dfe3e8');s.hair('short03','#3b2a1a');s.extras['hairL']=.07;s.face('eyebrow001','#2a1c12','eyelashes01','brown');s.skin('young_lightskinned_male_diffuse3',(1.0,.96,.93),lambda s,A:stubble(s,A,.34,'#33241a'));s.body()
    hood(s,'#383c54');glasses(s,'#101014',r=.27,square=1,th=.03)
    f=s.headD();y0=s.ear[1]+.02
    s.sdf('hph',lambda P:SI(np.abs(np.hypot(P[:,0]/(s.earx+.20),(P[:,1]-y0)/(s.top-y0+.18))-1)*.95-.05,np.maximum(np.abs(P[:,2]-s.ear[2]-.05)-.14,y0-P[:,1]),.04),[-1.4,y0-.3,s.ear[2]-.5],[1.4,s.top+.5,s.ear[2]+.6],.045,'#1b1c22',mat='gloss',tris=900)
    s.sdf('hpc',lambda P:U(sCyl(P,np.array([s.earx+.12,y0-.02,s.ear[2]+.08]),.36,.13,ax=0,r=.06),sCyl(P,np.array([-s.earx-.12,y0-.02,s.ear[2]+.08]),.36,.13,ax=0,r=.06)),[-1.5,y0-.6,s.ear[2]-.6],[1.5,y0+.6,s.ear[2]+.7],.045,lambda V,N:np.where(((np.abs(V[:,0])>s.earx+.2)&(np.hypot(V[:,1]-y0+.02,V[:,2]-s.ear[2]-.08)<.2))[:,None],hx('#2fe3ff'),hx('#24262e')),mat='gloss',tris=900);return s

def steelc(c='#b9c1c9'):return lambda V,N:np.clip(hx(c)*(1+.10*noise(V,.8,3)[:,None]),0,1)
def cross6(P,yc,c,A,front=True,k=1.0):
    """шестиконечный крест"""
    X,Y=np.abs(P[...,0])/k,(P[...,1]-yc)/k;z=(P[...,2]>0)==front;q=(((X<.13)&(np.abs(Y+.02)<1.05))|((X<.42)&(np.abs(Y-.52)<.12))|((X<.66)&(np.abs(Y-.05)<.12)))&z;return np.where(q[...,None],hx(c),A)
def strapmail(P):return np.clip(hx('#7b828a')*(1+.32*np.sin(P[:,0]*40)*np.sin(P[:,1]*40))[:,None],0,1)
def limbplates(s,steel,items):
    H=s.H
    for sd in('l','r'):
        for nm,A,B,off,r0,r1,res in items:
            x,y=H[IX[A+'_'+sd]],H[IX[B+'_'+sd]];fb=bodyD(s,[A+'_'+sd]);tL=lambda P,x=x,y=y:((P-x)@(y-x))/((y-x)@(y-x));L=np.linalg.norm(y-x)
            s.sdf(nm,lambda P,fb=fb,tL=tL,r0=r0,r1=r1,off=off,L=L:SI(np.abs(fb(P)-off)-.055,np.maximum(r0-tL(P),tL(P)-r1)*L,.05),np.minimum(x,y)-1.4,np.maximum(x,y)+1.4,res,steel,bone=A+'_'+sd,mat='metal' if steel.__name__!='pad' else 'vc',tris=560)
def kneepads(s,col,mat,r=.62,z=.16):
    for sd in('l','r'):
        k0=s.H[IX['calf_'+sd]];s.sdf('knee',lambda P,k0=k0:np.maximum(np.abs(sEll(P,k0+[0,.05,z],np.array([r*.92,r*1.1,r*1.12])))-.055,(k0[2]+.12)-P[:,2]),k0-[1,1.1,.6],k0+[1,1.2,1.4],.08,col,bone='calf_'+sd,mat=mat,tris=360)
@reg
def c_knight():
    s=Char('knight',dict(gender=1,age=.56,weight=.60,muscle=.92,height=.7,prop=.75),tall=1.92,det={'chin/chin-width':.4,'nose/nose-hump':.5,'head/head-square':.3})
    s.hide|=(np.arange(len(s.V))<13380)&((HEADW+NECKW+HANDW)<.25);H=s.H;yN,yP=H[IX['neck_01'],1],H[IX['pelvis'],1]
    s.shell('mail',lambda c,F:np.ones(len(c),bool),.15,lambda P,N:strapmail(P),mat='metal',src='helper-tights',relax=1);s.shoes('shoes01','#4a4e54');steel=steelc()
    yc=H[IX['spine_03'],1]+1.25
    def coat(P,N,mk):
        A=np.ones(P.shape)*hx('#b3131f');A=A*(1+.10*noise(P,.5,5)+.10*np.sin(np.arctan2(P[...,0],P[...,2])*22)*smooth(yP+1.2,yP-1,P[...,1]))[...,None];A=cross6(P,yc,'#f3efe4',A);A=cross6(P,yc,'#f3efe4',A,front=False);e=np.abs(P[...,1]-(yP-3.52))<.13;return np.where(e[...,None],hx('#d8ab3a'),A)
    shellc(s,'coat',torso(s,yP-.35,yN-.42,1.62),.34,coat,'cloth',1024,relax=3);skirt(s,yP-3.7,.22,coat,flare=-.20,key='robe',top=yP+.55)
    for sd,sg in(('l',1),('r',-1)):
        a,b=H[IX['upperarm_'+sd]],H[IX['lowerarm_'+sd]];d=(b-a)/np.linalg.norm(b-a)
        def pa(P,a=a,d=d):
            o=None
            for k in range(3):
                c=a+d*(.02+.42*k)+np.array([0,.05,0]);q=P-c;al=q@d;pr=q-al[:,None]*d;r=np.linalg.norm(pr,axis=1);R=.95-.09*k;t=np.maximum(np.abs(np.hypot(r/R,np.minimum(al,0)/.55)-1)*R*.8-.045,al-.36);t=np.maximum(t,-(P[:,1]-a[1]+.75-.25*k));o=t if o is None else np.minimum(o,t)
            return o
        s.sdf('paul',pa,a-[1.9,1.9,1.4],a+[1.9,1.7,1.4],.075,steel,bone='upperarm_'+sd,mat='metal',tris=1400)
    limbplates(s,steel,[('vamb','lowerarm','hand',.24,.10,.90,.075),('grea','calf','foot',.26,.12,.88,.10)]);kneepads(s,steel,'metal')
    C=np.array([0,s.eye[1]+.12,s.cz]);R=np.array([s.hw+.30,s.top-s.eye[1]+.20,s.hd2+.34]);mk0=s.eye[1]
    def helm(P):
        q=(P-C)/R;q=np.stack([q[:,0]*(1+.10*smooth(0,-1.6,P[:,1]-C[1])),np.maximum(q[:,1],0),q[:,2]],1);r=np.linalg.norm(q,axis=1);sh=np.abs((r-1)*R[0]-.07*np.exp(-(P[:,0]/.10)**2)*smooth(C[1],s.top,P[:,1]))-.05
        eyes=np.maximum(np.abs(P[:,0])-.86,np.abs(P[:,1]-(mk0-.03))-.27);mouth=np.maximum(np.abs(P[:,0])-(.24+.22*smooth(mk0-.2,s.chin[1],P[:,1])),P[:,1]-(mk0-.2));op=np.maximum(np.minimum(eyes,mouth),s.cz-P[:,2]);nas=np.maximum(np.maximum(np.abs(P[:,0])-.095,np.abs(P[:,1]-(mk0-.05))-.52),np.abs((r-1)*R[0]-.02)-.05)
        return np.minimum(SI(SI(sh,-op,.035),(s.chin[1]+.02)-P[:,1],.04),np.where(P[:,2]>s.cz,nas,9))
    s.sdf('helm',helm,[-1.5,s.chin[1]-.3,s.cz-R[2]-.3],[1.5,s.top+.6,s.cz+R[2]+.4],.048,steel,mat='metal',tris=2600)
    s.sdf('hb',lambda P:np.maximum(np.abs((np.linalg.norm((P-C)/R*[1,0,1]+np.stack([P[:,0]*0,np.maximum((P[:,1]-C[1])/R[1],0),P[:,0]*0],1),axis=1)-1)*R[0]-.02)-.065,np.abs(P[:,1]-(s.eye[1]+.44))-.075),[-1.5,s.eye[1]+.2,s.cz-R[2]-.3],[1.5,s.eye[1]+.7,s.cz+R[2]+.4],.045,'#d8ab3a',mat='gold',tris=700)
    fh=s.headD();s.sdf('coif',lambda P:SI(np.abs(fh(P)-.13-.34*smooth(s.chin[1]+.1,s.chin[1]-1.0,P[:,1]))-.05,np.maximum((s.chin[1]-1.15)-P[:,1],P[:,1]-s.chin[1]-.1+1.2*np.maximum(0,P[:,2]-s.cz-.4)),.05),[-2.0,s.chin[1]-1.6,s.back-1.0],[2.0,s.chin[1]+.4,s.nose[2]+.8],.07,lambda V,N:strapmail(V),mat='metal',tris=1300,near=1)
    pl=[[0,s.top+.16,s.cz+.35],[0,s.top+.85,s.cz-.1],[0,s.top+.72,s.cz-.95],[0,s.top-.05,s.cz-1.55],[0,s.top-.95,s.cz-1.75]]
    s.sdf('plume',lambda P:np.minimum.reduce([sCap(P*[1.5,1,1],pl[i],pl[i+1],[.12,.26,.33,.27][i],[.26,.33,.27,.08][i]) for i in range(4)])+.05*np.sin(P[:,1]*14+P[:,2]*9)*.6+noise(P,1.4,3)*.04,[-.7,s.top-1.5,s.cz-2.4],[.7,s.top+1.5,s.cz+.8],.06,lambda V,N:np.clip(hx('#c01624')*(1+.4*noise(V,2,2)[:,None]),0,1),mat='fur',tris=1300)
    s.face('eyebrow001','#5a3c22','eyelashes01','blue');s.skin('middleage_lightskinned_male_diffuse2',(1.0,.94,.90),lambda s,A:stubble(s,A,.55,'#4a3220'));s.body(gloves=1);wraps(s,'#8d959d');s.extras['gloveM']=1;belt(s,'#3a2a1a',y=yP+.50,h=.16,off=.09);return s
@reg
def c_admin():
    s=Char('admin',dict(gender=1,age=.54,weight=.50,muscle=.62,height=.62,prop=.65),tall=1.82,det={'nose/nose-scale-horiz':.2,'cheek/*-cheek-volume':.2,'head/head-round':.2})
    g='male_casualsuit02';s.garment(g);q=Paint(s,g);t=q.top();q.clean(t,15).color(t,'#2a9fdc',flat=.2,gain=1.03);q.color(q.low,'#26272e',flat=.25);im=Image.new('RGBA',(400,300),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((20,20,380,220),60,fill='#f6fbff');d.polygon([(90,205),(170,205),(80,285)],fill='#f6fbff');[d.ellipse((95+k*85,95,135+k*85,135),fill='#2a9fdc') for k in range(3)];q.decal(im,0,s.H[IX['spine_03'],1]+1.5,1.35);q.flat(t&(q.P[...,1]<s.H[IX['pelvis'],1]+.05)&(q.arm<.3),'#1f7fb4');q.flat(t&(q.fore>.5)&(q.at>.93),'#1f7fb4');q.save()
    s.shoes('shoes06','#ffffff');s.face('eyebrow009','#3a2416','eyelashes01','brown');s.skin('young_lightskinned_male_diffuse2',(1.0,.95,.90),lambda s,A:stubble(s,A,.7,'#3a2416'));s.body();hood(s,'#2a9fdc');beard(s,'#4a2e1a',th=.13,lng=.12);mustache(s,'#4a2e1a',w=.42,th=.10,droop=.16)
    y0=s.eye[1]+.42;rb=lambda c,V,k=44:np.clip(hx(c)*(1+.20*np.sin(np.arctan2(V[:,0],V[:,2]-s.cz)*k))[:,None],0,1)
    cap3(s,'bean',lambda V,N:rb('#3a3b43',V),y0+.1,top=.30,off=.09,tris=1500);cuff(s,'beanc',lambda V,N:rb('#c0392b',V,52),y0+.10,.20,o=.13,t=.06,tris=1500);return s
@reg
def c_roza():
    s=Char('roza',dict(gender=0,age=.5,weight=.38,muscle=.60,height=.62,prop=.92),tall=1.72,det={'mouth/mouth-scale-vert':.2,'eyes/*-eye-scale':.4,'cheek/*-cheek-bones':.3,'chin/chin-triangle':.4,'nose/nose-scale-horiz':-.3})
    g='female_casualsuit01';s.garment(g);q=Paint(s,g);t=q.top();q.clean(t,12).color(t,'#f3f0ea',flat=.45,gain=.98);q.color(q.low,'#e9e7e4',flat=.35,gain=.98);H=s.H
    for y,h in((H[IX['spine_03'],1]+1.55,.30),):q.A=ornament(q.P,y,h,1.5,'#c0182a','#f3f0ea',q.A,t&(q.arm<.5)&(q.N[...,2]>-.2)&q.mk,rep=.40)
    e=t&(q.arm>.5);r=q.at;k=e&q.mk&(np.abs(r-.30)<.045);q.flat(k&((np.floor(np.arctan2(q.ad[...,1],q.ad[...,2])*6)%2)>0),'#c0182a');q.save()
    s.shoes('shoes06','#c0202e');s.extras['shoeL']=.12;s.hair('long01','#b4622a');s.extras['hairL']=.09;s.face('eyebrow006','#7a4420','eyelashes02','green');s.skin('young_lightskinned_female_diffuse2',(1.03,1.0,.98),lambda s,A:lips(s,A,'#c02838',.7));s.body()
    c=np.array([-s.earx-.06,s.eye[1]+.62,s.cz+.42])
    def rose(P):
        q=P-c;q=q@Ro.from_euler('yz',[-62,8],degrees=True).as_matrix();r=np.linalg.norm(q*[1,1,1.35],axis=1);rx=np.hypot(q[:,0],q[:,1]);a=np.arctan2(q[:,1],q[:,0]);g=np.sin(a*2+rx*26);return r-.40-.055*np.abs(g)**.7*np.sign(g)*smooth(.02,.12,rx)-.05*np.cos(a*5)*smooth(.2,.42,rx)
    s.sdf('rose',rose,c-.75,c+.75,.030,lambda V,N:np.clip(hx('#fffaf2')*(.72+.28*smooth(-.03,.05,np.sin(np.arctan2(((V-c)@Ro.from_euler('yz',[-62,8],degrees=True).as_matrix())[:,1],((V-c)@Ro.from_euler('yz',[-62,8],degrees=True).as_matrix())[:,0])*2+np.hypot(((V-c)@Ro.from_euler('yz',[-62,8],degrees=True).as_matrix())[:,0],((V-c)@Ro.from_euler('yz',[-62,8],degrees=True).as_matrix())[:,1])*26)))[:,None],0,1),tris=2400)
    s.sdf('leaf',lambda P:U(sEll(P,c+[.02,-.34,.18],np.array([.05,.24,.12])),sEll(P,c+[.02,-.10,.44],np.array([.05,.12,.22]))),c-.8,c+.9,.04,'#3f7a3a',tris=160)
    y=H[IX['pelvis'],1]+.62;belt(s,'#c0182a',buckle=None,y=y,h=.24,off=.04,mat='vc')
    for z,l in((.55,2.3),(.15,1.9)):s.sdf('sash',lambda P:sBox(rotP(P,np.array([1.35,y,z]),(0,0,1),8),np.array([1.35,y-l/2,z]),(.045,l/2,.15),.03),[.9,y-l-.3,z-.35],[1.9,y+.3,z+.35],.05,lambda V,N:np.where(((np.abs(V[:,1]-(y-l+.28))<.10)|(V[:,1]<y-l+.10))[:,None],hx('#f3f0ea'),hx('#c0182a')),tris=160,bone='thigh_l')
    return s
@reg
def c_student():
    s=Char('student',dict(gender=1,age=.42,weight=.36,muscle=.55,height=.6,prop=.75),tall=1.80,det={'head/head-fat':-.2,'ears/*-ear-wing':.7,'nose/nose-scale-vert':-.2,'cheek/*-cheek-bones':.2})
    g='male_casualsuit02';s.garment(g);q=Paint(s,g);t=q.top();q.clean(t,15).color(t,'#e3a81f',flat=.2,gain=1.05);q.color(q.low,'#4a628f',flat=.05,gain=1.05);q.decal(label('5+','#7a2230',size=170),0,s.H[IX['spine_03'],1]+1.45,1.25);q.flat(t&(q.P[...,1]<s.H[IX['pelvis'],1]+.05)&(q.arm<.3),'#b9841a');q.flat(t&(q.fore>.5)&(q.at>.93),'#b9841a');q.save()
    s.shoes('shoes05','#ffffff');s.hair('short02','#7a5230',keep=lambda c:c[:,1]<s.eye[1]+.50);s.extras['hairL']=.05;s.face('eyebrow004','#4a2f1a','eyelashes01','blue');s.skin('young_lightskinned_male_diffuse',(1.02,.97,.94));s.body();hood(s,'#e3a81f')
    y0=s.eye[1]+.52;br=lambda P:(lambda q:SI(SI(np.abs(q[:,1]-(y0+.04)+.10*(q[:,0]/.8)**2)-.030,np.hypot(q[:,0]/.80,(q[:,2]-(s.cz-s.hd2*.72))/1.35)-1,.03),(q[:,2]-(s.cz-s.hd2*.80)),.03))(rotP(P,np.array([0,y0,s.cz-s.hd2]),(1,0,0),10))
    cap3(s,'cap',lambda V,N:hx('#c22a34')*np.where((np.abs((np.arctan2(V[:,0],V[:,2]-s.cz)*3/np.pi+.5)%1-.5)<.035),.72,1.)[:,None],y0,top=.20,off=.13,tris=1700);C=np.array([0,s.top,s.cz]);R=np.array([0,.33,0]);s.sdf('brim',br,[-1.1,y0-.5,s.cz-3.0],[1.1,y0+.6,s.cz],.045,'#a81f2b',tris=420);s.sdf('capbt',lambda P:sEll(P,np.array([0,C[1]+R[1]+.03,C[2]]),np.array([.10,.06,.10])),[-.2,C[1]+R[1]-.2,C[2]-.2],[.2,C[1]+R[1]+.2,C[2]+.2],.03,'#8e1a24',tris=80);return s
# ───────── РЕЖИМ ─────────
@reg
def c_vahter():
    s=Char('vahter',dict(gender=1,age=.90,weight=.52,muscle=.35,height=.45,prop=.35),tall=1.72,det={'nose/nose-scale-vert':.5,'nose/nose-scale-horiz':.5,'nose/nose-hump':.4,'ears/*-ear-scale':.5,'neck/neck-double':.4,'mouth/mouth-scale-vert':-.3})
    g='male_casualsuit05';s.garment(g);q=Paint(s,g);sh=shirtmask(q);t=q.top();q.clean(t&~sh,9);q.color(t&~sh,'#7a6545',flat=.15);q.color(sh,'#c9cfd6',flat=.6);q.color(q.low,'#3c3a38',flat=.25);q.grime(.10).save()
    s.shoes('shoes01','#2a1d14');s.hair('short04','#a9a9a6',keep=lambda c:c[:,1]<s.eye[1]+.62);s.extras['hairL']=.05;s.face('eyebrow012','#8d8a84','eyelashes01','grey');s.skin('old_lightskinned_male_diffuse',(1.0,.94,.90),lambda s,A:stubble(s,A,.3,'#b0aca6'));s.body()
    furaga(s,'#5d6066','#2f3034',visor='#101012',big=.86,badge='#c9a24a',cock='#2f6b3a');glasses(s,'#2a2420',r=.27,th=.026);mustache(s,'#8e8b86',w=.42,th=.13,droop=.18);tie(s,'#4a3030',l=1.9);return s
@reg
def c_izb():
    s=Char('izb',dict(gender=0,age=.70,weight=.90,muscle=.45,height=.42,prop=.35),tall=1.68,det={'chin/chin-prominent':-.2,'neck/neck-double':.6,'cheek/*-cheek-volume':.6,'mouth/mouth-scale-horiz':-.2,'nose/nose-scale-horiz':.3})
    g='female_elegantsuit01';s.garment(g,parts=('top',),keeplegs=True);q=Paint(s,g);t=q.top();q.clean(t,14);q.color(t,'#8a2f5a',flat=.25,gain=1.05);v=t&(q.N[...,2]>.2)&(q.arm<.4);y1=s.H[IX['neck_01'],1];q.flat(v&(np.abs(q.P[...,0])<.42*np.clip((q.P[...,1]-(y1-2.6))/2.2,0,1)),'#f2ece2',.95);q.flat(v&(np.abs(np.abs(q.P[...,0])-.42*np.clip((q.P[...,1]-(y1-2.6))/2.2,0,1)-.05)<.05)&(q.P[...,1]>y1-2.6),'#5c1c3b');q.save()
    fs=lambda P,N,mk:np.ones(P.shape)*hx('#54253f')*(1+.07*np.sin(np.arctan2(P[...,0],P[...,2])*18))[...,None]
    skirt(s,s.H[IX['calf_l'],1]-.5,.10,fs,flare=-.04);s.shoes('shoes03','#241417')
    A=lambda s,A:np.where(((s.skinpos()[0][...,1]<s.H[IX['calf_l'],1]+1.2)&(np.abs(s.skinpos()[0][...,0])<3.2))[...,None],A*.55+hx('#5a4038')*.25,lips(s,A,'#b81f3a',.8))
    s.face('eyebrow006','#4a2a18','eyelashes02','brown');s.skin('middleage_lightskinned_female_diffuse',(1.03,.98,.95),A);s.body();f=s.headD();c0=hx('#8a5a2b')
    st=lambda V,N:np.clip(c0*(.92+.13*np.sin(V[:,2]*46+V[:,1]*24+4*np.sin(V[:,0]*3))[:,None]+.10*noise(V,1.5,4)[:,None]),0,1)
    def hr(P):
        o=.20+.22*smooth(s.eye[1]+.3,s.top,P[:,1])+.10*smooth(s.cz,s.back,P[:,2]);face_=np.maximum((np.hypot(P[:,0]/.86,(P[:,1]-(s.eye[1]-.30))/.98)-1)*.8,(s.cz+.12)-P[:,2]);ear=np.maximum(s.ear[1]-.05-P[:,1],P[:,2]*0-9);return SI(SI(f(P)-o+.009*np.sin(P[:,2]*46+P[:,1]*24+4*np.sin(P[:,0]*3)),-face_,.10),np.maximum((s.ear[1]-.25)-P[:,1]-.8*np.clip(s.ear[2]-P[:,2],0,.75),0-9),.08)
    s.sdf('hairs',hr,[-1.6,s.chin[1]-.8,s.back-.9],[1.6,s.top+.9,s.nose[2]+.3],.048,st,mat='fur',tris=3000);b=np.array([0,s.top+.32,s.cz-.55]);s.sdf('bun',lambda P:np.linalg.norm((P-b)*[1,1.2,1],axis=1)-.52+.03*np.sin(np.arctan2(P[:,0]-b[0],P[:,2]-b[2])*3+P[:,1]*18),b-.8,b+.8,.05,st,mat='fur',tris=900)
    glasses(s,'#8a1f3a',r=.29,th=.03);
    for sg in(1,-1):s.sdf('ear',lambda P:sEll(P,np.array([sg*(s.earx-.02),s.ear[1]-.42,s.ear[2]+.02]),np.array([.075,.12,.075])),[sg*s.earx-.3,s.ear[1]-.8,s.ear[2]-.3],[sg*s.earx+.3,s.ear[1]-.1,s.ear[2]+.3],.03,'#e6bf55',mat='gold',tris=90)
    N0=s.H[IX['neck_01']];s.sdf('beads',lambda P:np.min([np.linalg.norm(P-(lambda v:v)(np.array([.78*np.sin(a),N0[1]-.05-.42*np.cos(a)*(np.cos(a)>0),N0[2]+.10+.98*np.cos(a)])),axis=1)-.095 for a in np.linspace(-2.2,2.2,21)],0),[-1.3,N0[1]-1.0,N0[2]-1.2],[1.3,N0[1]+.5,N0[2]+1.6],.045,'#c0182a',mat='gloss',tris=1500,near=1);return s
@reg
def c_tihar():
    s=Char('tihar',dict(gender=1,age=.58,weight=.60,muscle=.78,height=.66,prop=.55),tall=1.83,det={'chin/chin-width':.5,'head/head-square':.4,'nose/nose-scale-horiz':.3,'neck/neck-scale-horiz':.3})
    g='male_casualsuit05';s.garment(g);q=Paint(s,g);sh=shirtmask(q);t=q.top();q.clean(t&~sh,9);q.color(t&~sh,'#232327',flat=.1,gain=1.05);q.color(sh,'#5a5f66',flat=.7);q.color(q.low,'#2c3444',flat=.15);q.save();s.extras['rough']=.42
    s.shoes('shoes03','#17171a');s.face('eyebrow001','#1c1512','eyelashes01','brown');s.hair('short04','#2a2320',keep=lambda c:c[:,1]<s.eye[1]+.50);s.extras['hairL']=.05;s.skin('middleage_lightskinned_male_diffuse',(.96,.89,.84),lambda s,A:stubble(s,A,.6,'#1c1512'));s.body(gloves=1);wraps(s,'#131315');s.extras['gloveL']=1
    y0=s.eye[1]+.50;tw=lambda V,N:np.clip(hx('#3a3a40')*(1+.25*np.sin(V[:,0]*42)*np.sin(V[:,2]*42)+.12*noise(V,1.5,3))[:,None],0,1)
    cap3(s,'kep',tw,y0-.02,top=.02,off=.10,tris=900)
    def kp(P):q=rotP(P,np.array([0,s.top-.12,s.cz+.2]),(1,0,0),13);return SI((np.hypot(q[:,0]/(s.hw+.30),(q[:,2]-s.cz-.10)/(s.hd2+.42))-1)*1.0,np.abs(q[:,1]-(s.top-.18)-.10*np.cos(q[:,2]*1.4))-.17,.16)
    s.sdf('kept',kp,[-1.7,s.top-1.0,s.back-.8],[1.7,s.top+.6,s.nose[2]+.7],.06,tw,tris=1300);s.sdf('kepv',lambda P:(lambda q:SI(SI(np.abs(q[:,1]-(y0+.10)+.12*(q[:,0]/.8)**2)-.045,np.hypot(q[:,0]/.92,(q[:,2]-s.cz-s.hd2*.70)/.86)-1,.04),s.cz+s.hd2*.6-q[:,2],.04))(rotP(P,np.array([0,y0,s.cz+s.hd2]),(1,0,0),-14)),[-1.2,y0-.7,s.cz],[1.2,y0+.6,s.nose[2]+1.0],.045,tw,tris=600)
    glasses(s,'#0c0c0e',r=.30,sun=True,square=1,th=.035);e=s.ear;s.sdf('wire',lambda P:tubeP(P,[[e[0]-.02,e[1]-.05,e[2]+.18],[e[0]+.05,e[1]-.35,e[2]-.10],[e[0]-.02,e[1]-.75,e[2]-.28],[e[0]-.05,e[1]-1.25,e[2]-.20]],[.07,.035,.035,.035]),e+[-.5,-1.6,-.8],e+[.4,.3,.6],.032,'#e8e8ea',tris=420,near=1);return s
@reg
def c_diktor():
    s=Char('diktor',dict(gender=1,age=.62,weight=.55,muscle=.5,height=.6,prop=.7),tall=1.82,det={'cheek/*-cheek-bones':.4,'chin/chin-cleft':.5,'mouth/mouth-scale-horiz':.35,'head/head-oval':.3})
    g='male_elegantsuit01';s.garment(g);q=Paint(s,g);t=q.top();c=q.src;L=q.L;br=(L>.42)&t&(q.N[...,2]>-.3)
    q.A=np.clip(q.src*1.0,0,1);dk=(L<.30);q.A=np.where(dk[...,None],np.clip(hx('#2a4470')*(L/max(np.median(L[dk&q.mk]),.02)).clip(.35,2.0)[...,None],0,1),q.A);q.save()
    s.shoes('shoes03','#141416');s.hair('short01','#2b2018');s.extras['hairL']=.05;s.face('eyebrow004','#1f1611','eyelashes01','blue');s.skin('middleage_lightskinned_male_diffuse',(1.05,.95,.88));s.body();tie(s,'#c01f2c',l=2.7)
    p=fr(s,-.95,s.H[IX['spine_03'],1]+1.55,.02);s.sdf('pin',lambda P:sBox(P,p,(.16,.10,.03),.02),p-.3,p+.3,.03,'#d8ab3a',mat='gold',tris=90,near=TORSO)
    e=s.ear;s.sdf('mic',lambda P:U(tubeP(P,[[e[0],e[1],e[2]+.2],[e[0]-.05,e[1]-.45,e[2]+.65],[s.mouth[0]+.42,s.mouth[1]-.02,s.mouth[2]+.10]],[.05,.03,.03]),sEll(P,np.array([s.mouth[0]+.40,s.mouth[1]-.02,s.mouth[2]+.12]),np.array([.10,.10,.10]))),[-.1,s.chin[1]-.2,e[2]-.3],[e[0]+.4,e[1]+.4,s.nose[2]+.5],.032,'#17171a',tris=460);return s
@reg
def c_omon():
    s=Char('omon',dict(gender=1,age=.52,weight=.66,muscle=1.0,height=.74,prop=.65),tall=1.92,det={'neck/neck-scale-horiz':.5})
    g='male_casualsuit01';s.garment(g);q=Paint(s,g);t=q.top();q.color(t,'#2b3645',flat=.1,gain=1.05);q.color(q.low,'#222c3a',flat=.1);q.grime(.10).save();s.shoes('shoes03','#15161a');H=s.H;yN,yP=H[IX['neck_01'],1],H[IX['pelvis'],1]
    lab=np.asarray(label('ОМОН','#e9eef2',size=130).resize((420,150)))
    def vest(P,N,mk):
        A=np.ones(P.shape)*hx('#1c232d');yv=P[...,1];g_=(np.abs(((yv-yP)/.42)%1-.5)<.10)|(np.abs(((np.arctan2(P[...,0],P[...,2])*2.6)/.42)%1-.5)<.06);A=np.where((g_&(yv<yN-2.6))[...,None],hx('#2d3743'),A)
        for z in(1,-1):
            u=(P[...,0]*z/2.0+.5);v=(yN-1.25-yv)/.72+.5;k=(u>=0)&(u<1)&(v>=0)&(v<1)&(P[...,2]*z>.2);x=np.clip((u*420).astype(int),0,419);y=np.clip((v*150).astype(int),0,149);a=lab[y,x,3]/255.*k;A=A*(1-a[...,None])+hx('#e9eef2')*a[...,None]
        return A
    shellc(s,'vest',torso(s,yP+.55,yN-.35,1.55),.34,vest,'robe',768,relax=2)
    y=yP+1.35
    for x in(-.85,-.28,.28,.85):
        p=fr(s,x,y,.0,names=('vest',));s.sdf('pou',lambda P:U(sBox(P,p,(.23,.40,.16),.06),sBox(P,p+[0,.34,.03],(.25,.10,.18),.04)),p-[.5,.7,.5],p+[.5,.8,.5],.055,'#232b36',tris=200,near=TORSO)
    s.hide|=(np.arange(len(s.V))<13380)&(s.V[:,1]<H[IX['calf_l'],1]-.6)&(np.abs(s.V[:,0])<3.2)
    pad=lambda V,N:np.tile(hx('#14171c'),(len(V),1));pad.__name__='pad';limbplates(s,pad,[('boot','calf','foot',.24,.40,1.02,.09),('elb','lowerarm','hand',.30,-.06,.34,.09)]);kneepads(s,'#14171c','gloss',r=.70,z=.20);belt(s,'#101216',buckle='#8d959d',y=yP+.45,h=.20,off=.05)
    def bal(s,A):P,N,mk=s.skinpos();k=(np.maximum(np.abs(P[...,0])-.72,np.abs(P[...,1]-s.eye[1])-.20)>0)&((P[...,1]>H[IX['neck_01'],1]-.9)&(np.abs(P[...,0])<2.0));return np.where(k[...,None],hx('#15171b')*(1+.12*np.sin(P[...,1]*70))[...,None],A)
    s.face('eyebrow001','#1c1512','eyelashes01','blue',teeth=False);s.skin('middleage_lightskinned_male_diffuse2',(.98,.92,.88),bal);s.body(gloves=1);wraps(s,'#101114');s.extras['gloveL']=1
    C=np.array([0,s.eye[1]+.10,s.cz-.02]);R=np.array([s.hw+.40,s.top-s.eye[1]+.26,s.hd2+.42])
    def hel(P):
        q=(P-C)/R;q[:,1]=np.maximum(q[:,1],0);r=np.linalg.norm(q,axis=1);cut=np.where(P[:,2]>s.cz+.35,(s.eye[1]+.46)-P[:,1],(s.eye[1]-.55)-P[:,1]);cut=np.maximum(cut,-9);k=smooth(s.cz+.1,s.cz+.7,P[:,2]);cut=(s.eye[1]-.62+1.08*k)-P[:,1];return SI(np.abs((r-1)*R[0])-.06,cut,.05)
    s.sdf('helm',hel,[-1.6,s.eye[1]-.9,s.cz-R[2]-.3],[1.6,s.top+.6,s.cz+R[2]+.3],.055,'#1d242e',mat='gloss',tris=1500)
    s.sdf('helr',lambda P:np.maximum(np.abs((np.hypot((P[:,0]-C[0])/R[0],(P[:,2]-C[2])/R[2])-1)*R[0]-.03)-.05,np.maximum(np.abs(P[:,1]-(s.eye[1]+.52))-.08,s.cz-P[:,2])),[-1.6,s.eye[1]+.3,s.cz-.1],[1.6,s.eye[1]+.8,s.cz+R[2]+.4],.05,'#3b4654',tris=420)
    s.sdf('lens',lambda P:np.maximum(np.abs((np.hypot((P[:,0])/(R[0]+.06),(P[:,2]-C[2])/(R[2]+.10))-1)*R[0])-.022,np.maximum(np.abs(P[:,1]-(s.eye[1]-.22))-.72,(s.cz+.55)-P[:,2])),[-1.6,s.eye[1]-1.1,s.cz+.3],[1.6,s.eye[1]+.7,s.cz+R[2]+.5],.05,'#9fc4dd',mat='glass',tris=520);s.extras['glassA']=.26
    s.sdf('sdsk',lambda P:U(*[sCyl(P,np.array([z*(R[0]+.02),s.eye[1]+.36,s.cz+.42]),.17,.07,ax=0,r=.03) for z in(1,-1)]),[-1.7,s.eye[1]+.1,s.cz+.1],[1.7,s.eye[1]+.7,s.cz+.8],.045,'#59636f',mat='metal',tris=360);return s
@reg
def c_sudya():
    s=Char('sudya',dict(gender=1,age=.86,weight=.68,muscle=.4,height=.58,prop=.4),tall=1.80,det={'neck/neck-double':.6,'nose/nose-scale-vert':.4,'nose/nose-hump':.5,'mouth/mouth-scale-vert':-.4,'ears/*-ear-scale':.4,'cheek/*-cheek-volume':.3})
    g='male_casualsuit03';s.garment(g,parts=('top',));q=Paint(s,g);q.clean(q.top(),14);q.color(q.top(),'#17171c',flat=.2,gain=1.1);q.save();H=s.H;yN,yP=H[IX['neck_01'],1],H[IX['pelvis'],1]
    def rb(P,N,mk):a=np.arctan2(P[...,0],P[...,2]);A=np.ones(P.shape)*hx('#1b1b21')*(1+.42*np.sin(a*24+.6*np.sin(P[...,1]*1.2)))[...,None];return np.where(((np.abs(np.abs(P[...,0])-.30)<.05)&(P[...,2]>0))[...,None],hx('#7a1420'),A)
    s.hide|=(np.arange(len(s.V))<13380)&(s.V[:,1]<yN-1.0)&(HANDW<.2)&(s.V[:,1]>H[IX['foot_l'],1]+.6)
    shellc(s,'robe_t',torso(s,yP-1.0,yN-.30,1.70),lambda V:.34+.16*smooth(yP+1.2,yP-1.0,V[:,1]),rb,'robe',512,relax=4);skirt(s,H[IX['foot_l'],1]+1.0,.40,rb,flare=.10,top=yP+.35,tuck=yP-.75)
    for sd in('l','r'):
        b,c=H[IX['lowerarm_'+sd]],H[IX['hand_'+sd]];a=H[IX['upperarm_'+sd]];d=(c-b)/np.linalg.norm(c-b);d1=(b-a)/np.linalg.norm(b-a)
        def slv(P,a=a,b=b,c=c,d=d,d1=d1):
            t=np.clip(((P-b)@d),0,np.linalg.norm(c-b)*.86);r=np.linalg.norm(P-b-t[:,None]*d,axis=1);R_=.60+.34*t/np.linalg.norm(c-b);A_=np.maximum(np.abs(r-R_)-.05,((P-b)@d)-np.linalg.norm(c-b)*.86);u=np.clip(((P-a)@d1),0,np.linalg.norm(b-a));B_=np.linalg.norm(P-a-u[:,None]*d1,axis=1)-.74;ins=np.linalg.norm(P-b-t[:,None]*d,axis=1)-(R_-.05);return np.maximum(SU(A_,B_,.2),-np.where((P-b)@d>.7,ins,9))
        lo=np.minimum.reduce([a,b,c])-1.3;hi=np.maximum.reduce([a,b,c])+1.3;ids=np.where((np.arange(len(s.V))<13380)&(Wb[:,[IX['upperarm_'+sd],IX['lowerarm_'+sd],IX['clavicle_'+sd]]].sum(1)>.4))[0];s.sdf('slv',slv,lo,hi,.09,lambda V,N:np.clip(hx('#1b1b21')*(1+.3*np.sin(V[:,2]*14))[:,None],0,1),tris=1000,near=ids)
    s.shoes('shoes03','#141416');s.hair('short04','#b9b7b2',keep=lambda c:(c[:,1]<s.eye[1]+.50)&(c[:,2]<s.cz+.35));s.extras['hairL']=.05;s.face('eyebrow012','#9b9892','eyelashes01','grey');s.skin('old_lightskinned_male_diffuse',(1.03,.95,.92));s.body();glasses(s,'#b08a3a',r=.27,mat='gold',th=.022)
    p=fr(s,0,yN-.75,.0,names=('robe_t',));s.sdf('jab',lambda P:U(*[(lambda q:SI(np.abs(q[:,2]-.05*np.sin(q[:,0]*16+k))-.045,np.maximum(np.abs(q[:,0])-(.18+.26*np.clip(-q[:,1]/.6,0,1)),np.abs(q[:,1]+.32)-.36),.03))(P-p-[0,.30-.42*k,.02+.05*k]) for k in range(3)]),p-[.7,1.6,.4],p+[.7,.5,.5],.040,'#f7f4ec',tris=900,near=TORSO)
    N0=H[IX['neck_01']];s.sdf('col',lambda P:SI(np.abs(np.hypot(P[:,0]/.92,(P[:,2]-N0[2]-.12)/1.0)-.80)-.05,np.abs(P[:,1]-N0[1]-.02+.30*(P[:,2]-N0[2]))-.20,.04),N0-[1.2,.8,1.1],N0+[1.2,.8,1.4],.05,'#f7f4ec',tris=520,near=1);return s
@reg
def c_avtozak():
    s=Char('avtozak',dict(gender=1,age=.66,weight=1.0,muscle=.72,height=.62,prop=.3),tall=1.82,det={'stomach/stomach-pregnant':.35,'stomach/stomach-tone':-.6,'neck/neck-double':.6,'nose/nose-scale-horiz':.6,'cheek/*-cheek-volume':.5,'head/head-fat':.4})
    g='male_worksuit01';s.garment(g);q=Paint(s,g);im=q.src;bl=(im[...,2]-im[...,0])>.10;import cv2;bl=cv2.morphologyEx(bl.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0;met=False
    L=q.L;q.A=np.where(bl[...,None],np.clip(hx('#4d5a38')*(L/max(np.median(L[bl&q.mk]),.05)).clip(.3,1.8)[...,None],0,1),q.A);w=~bl;st=(np.sin(q.P[...,1]*13.5)>.15);arm=q.arm>.45;st=np.where(arm,np.sin(q.at*62)>.15,st);q.A=np.where(w[...,None],np.where(st[...,None],hx('#1f3a5f'),hx('#eceae4'))*np.clip(L/max(np.median(L[w&q.mk]),.05),.5,1.25)[...,None],q.A);q.grime(.15).save()
    s.shoes('shoes02','#2a2724');s.face('eyebrow009','#2a1c12','eyelashes01','brown');s.hair('short02','#3a2a1a',keep=lambda c:c[:,1]<s.eye[1]+.40);s.extras['hairL']=.05;s.skin('middleage_lightskinned_male_diffuse',(1.02,.90,.84),lambda s,A:stubble(s,A,.65,'#2a1c12'));s.body(gloves=1);wraps(s,'#3a3128');s.extras['gloveL']=1;mustache(s,'#3a2616',w=.50,th=.15,droop=.26)
    ushanka(s,'#56523f','#8b8478');return s
def ushanka(s,c,fu):
    f=s.headD();y0=s.eye[1]+.46;fur=lambda V,N:np.clip(hx(fu)*(1+.35*noise(V,3.2,2)[:,None]),0,1)
    cap3(s,'ush',lambda V,N:np.clip(hx(c)*(1+.08*noise(V,1.2,2)[:,None]),0,1),y0,top=.30,off=.20,tris=900);nz=lambda P:.05*noise(P,2.6,5)
    s.sdf('ushf',lambda P:SI(SI(np.abs(f(P)-.24)-.13,np.abs(P[:,1]-y0-.22)-.34,.10),(s.cz+.30)-P[:,2],.10)+nz(P),[-1.7,y0-.6,s.cz-.1],[1.7,y0+.9,s.nose[2]+.8],.055,fur,mat='fur',tris=1500)
    for sg in(1,-1):
        c0=np.array([sg*(s.hw+.32),y0+.15,s.cz-.25]);s.sdf('ushe',lambda P:SI(np.abs(np.where(True,f(P)-.27,0))-.13,np.maximum(np.maximum(P[:,1]-(y0+.55),(y0-.95)-P[:,1]),np.maximum(np.abs(P[:,2]-c0[2]+.05)-(.52-.10*smooth(y0,y0-.9,P[:,1])),.25-sg*P[:,0])),.12)+nz(P),[min(sg*.2,sg*1.8),y0-1.3,s.cz-1.2],[max(sg*.2,sg*1.8),y0+.9,s.cz+.8],.06,fur,mat='fur',tris=900)
    s.sdf('badge',lambda P:sEll(P,np.array([0,y0+.30,s.nose[2]+.12]),np.array([.16,.18,.08])),[-.4,y0-.1,s.nose[2]-.2],[.4,y0+.7,s.nose[2]+.5],.03,'#d8ab3a',mat='gold',tris=160)
def uniform(s,c,shirt,pants,lamp=None,tiec='#2f3a24',g='male_casualsuit05'):
    s.garment(g);q=Paint(s,g);sh=shirtmask(q);t=q.top();q.clean(t&~sh,9);q.color(t&~sh,c,flat=.12);q.color(sh,shirt,flat=.65);q.color(q.low,pants,flat=.2)
    if lamp:q.flat(q.low&(np.abs(q.ld[...,2])<.12)&(q.ld[...,0]*q.sx>.1),lamp)
    return q
def baton_star(s,c,y,x):pass
@reg
def c_umka():
    s=Char('umka',dict(gender=1,age=.6,weight=.92,muscle=.95,height=.82,prop=.35),tall=1.98,det={'nose/nose-scale-horiz':.5,'cheek/*-cheek-volume':.5,'neck/neck-double':.4});H=s.H;yN,yP=H[IX['neck_01'],1],H[IX['pelvis'],1]
    s.hide|=(np.arange(len(s.V))<13380)&((HEADW+NECKW+HANDW)<.25);wf=lambda V,N:np.clip(hx('#e9edf0')*(.93+.10*noise(V,1.6,2)[:,None]),0,1)
    s.shell('furb',lambda c,F:np.ones(len(c),bool),lambda V:.34+.16*np.exp(-((V[:,1]-(yP+1.6))/1.8)**2)*(np.abs(V[:,0])<2.2),wf,mat='fur',src='helper-tights',relax=2,noiseA=.045,noiseF=.9)
    s.shoes('shoes02','#d9dde0');f=s.headD();oc=np.array([0,s.eye[1]-.22,s.nose[2]])
    for sd in('l','r'):
        k=H[IX['calf_'+sd]];e=H[IX['foot_'+sd]];fb=bodyD(s,['calf_'+sd]);tL=lambda P,k=k,e=e:((P-k)@(e-k))/((e-k)@(e-k));L=np.linalg.norm(e-k);s.sdf('cufb',lambda P,fb=fb,tL=tL:SI(np.abs(fb(P)-.40)-.14,np.maximum(.80-tL(P),tL(P)-1.04)*L,.12)+.05*noise(P,1.5,5),e-1.5,e+1.8,.10,wf,bone='calf_'+sd,mat='fur',tris=500)
        w=H[IX['hand_'+sd]];b=H[IX['lowerarm_'+sd]];fb=bodyD(s,['lowerarm_'+sd]);tL2=lambda P,b=b,w=w:((P-b)@(w-b))/((w-b)@(w-b));L2=np.linalg.norm(w-b);s.sdf('cufa',lambda P,fb=fb,tL2=tL2:SI(np.abs(fb(P)-.34)-.13,np.maximum(.74-tL2(P),tL2(P)-.98)*L2,.12)+.05*noise(P,1.5,6),w-1.4,w+1.4,.09,wf,bone='lowerarm_'+sd,mat='fur',tris=420)
    def hd(P):
        o=.34+.20*smooth(s.eye[1]+.2,s.top,P[:,1])+.10*smooth(s.chin[1]+.2,s.chin[1]-.8,P[:,1]);hole=np.maximum((np.hypot(P[:,0]/.80,(P[:,1]-oc[1])/.98)-1)*.8,(s.cz+.1)-P[:,2]);b=f(P)-o
        for sg in(1,-1):e=np.array([sg*(s.hw+.20),s.top+.38,s.cz-.05]);b=SU(b,np.maximum(np.linalg.norm((P-e)*[1,1,1.9],axis=1)-.42,-(np.linalg.norm((P-e-[0,.02,.30])*[1,1,1.4],axis=1)-.28)),.14)
        m_=np.array([0,s.eye[1]+.98,s.nose[2]+.05]);b=SU(b,sEll(P,m_,np.array([.52,.34,.50]))*1.0,.16);return SI(SI(b,-hole,.10),(s.chin[1]-.75)-P[:,1]-.4*np.maximum(0,s.cz-P[:,2]),.08)+.035*noise(P,2.0,7)
    s.sdf('hoodb',hd,[-2.0,s.chin[1]-1.6,s.back-1.0],[2.0,s.top+1.2,s.nose[2]+1.0],.060,wf,mat='fur',tris=3000,near=1);m_=np.array([0,s.eye[1]+.98,s.nose[2]+.05])
    s.sdf('snout',lambda P:sEll(P,m_+[0,.18,.44],np.array([.20,.15,.13])),m_-[.5,.3,.2],m_+[.5,.6,.9],.035,'#17171a',mat='gloss',tris=200)
    for sg in(1,-1):s.sdf('beye',lambda P:np.linalg.norm(P-(m_+[sg*.42,.42,.14]),axis=1)-.10,m_+[sg*.42-.2,.2,-.1],m_+[sg*.42+.2,.65,.4],.03,'#0c0c0e',mat='gloss',tris=90)
    s.face('eyebrow012','#4a3a2c','eyelashes01','blue');s.skin('middleage_lightskinned_male_diffuse',(1.04,.92,.88),lambda s,A:stubble(s,A,.7,'#6a5a48'));s.body(gloves=1);wraps(s,'#e4e8eb');mustache(s,'#8a7660',w=.44,th=.13,droop=.22);belt(s,'#6d1a20',y=yP+.75,h=.17,off=.06);return s
@reg
def c_general():
    s=Char('general',dict(gender=1,age=.80,weight=.98,muscle=.72,height=.62,prop=.3),tall=1.84,det={'stomach/stomach-pregnant':.55,'neck/neck-double':.8,'nose/nose-scale-horiz':.6,'nose/nose-scale-depth':.3,'cheek/*-cheek-volume':.6,'head/head-fat':.5})
    q=uniform(s,'#4b5c34','#d9dccb','#44542f',lamp='#b3101a');q.save();s.shoes('shoes03','#141416');s.face('eyebrow012','#6b6862','eyelashes01','brown');s.hair('short04','#8d8b86',keep=lambda c:c[:,1]<s.eye[1]+.55);s.extras['hairL']=.05
    s.skin('old_lightskinned_male_diffuse',(1.08,.90,.84),lambda s,A:stubble(s,A,.25,'#8d8b86'));s.body();tie(s,'#2b3420',l=2.0);furaga(s,'#4b5c34','#b3101a',big=1.10,piping='#d8ab3a');epaul(s,'#d8ab3a','#b3101a',stars=3);medals(s,('#c0392b','#2f6fd0','#2e8b57','#d8ab3a','#8e44ad'),x=-1.0,y=s.H[IX['spine_03'],1]+1.9,rows=2);medals(s,('#b3101a','#e0a32e','#3a7a3a'),x=1.05,y=s.H[IX['spine_03'],1]+1.9)
    mustache(s,'#7b7872',w=.50,th=.15,droop=.10);belt(s,'#2a1c12',y=s.H[IX['pelvis'],1]+1.0,h=.20,off=.05,bw=.28);return s
@reg
def c_batka():
    s=Char('batka',dict(gender=1,age=.78,weight=.94,muscle=1.0,height=.85,prop=.35),tall=2.02,det={'stomach/stomach-pregnant':.45,'neck/neck-scale-horiz':.6,'nose/nose-scale-horiz':.9,'nose/nose-scale-vert':.3,'nose/nose-scale-depth':.6,'nose/nose-point':-.5,'chin/chin-width':.8,'chin/chin-prominent':.5,'cheek/*-cheek-volume':.6,'cheek/*-cheek-bones':.5,'head/head-square':.6,'eyebrows/*-eyebrows-trans':0} if False else {'stomach/stomach-pregnant':.45,'neck/neck-scale-horiz':.6,'nose/nose-scale-horiz':.9,'nose/nose-scale-vert':.3,'nose/nose-scale-depth':.6,'chin/chin-width':.8,'chin/chin-prominent':.5,'cheek/*-cheek-volume':.6,'cheek/*-cheek-bones':.5,'head/head-square':.6})
    q=uniform(s,'#6f6034','#5a4d2a','#5f5230',lamp='#d8ab3a');q.save();s.shoes('shoes03','#1a1410');s.face('eyebrow012','#4a2c16','eyelashes01','deepblue');s.extras['browK']=1.5;s.hair('short02','#5a361c',keep=lambda c:c[:,1]<s.eye[1]+.55);s.extras['hairL']=.05
    s.skin('middleage_lightskinned_male_diffuse2',(1.10,.88,.80),lambda s,A:cheeks(s,stubble(s,A,.35,'#4a2c16')));s.body(gloves=1);wraps(s,'#1d1712');s.extras['gloveL']=1;H=s.H
    furaga(s,'#6f6034','#5a1218',big=1.30,piping='#d8ab3a',badge='#e6bf55',tilt=-12);epaul(s,'#d8ab3a','#7a1018',stars=4);big_mus(s,'#5a3216');buttons(s,'#e6bf55',n=5,y0=H[IX['spine_03'],1]+2.0,y1=H[IX['pelvis'],1]+1.35,two=.55,r=.115);belt(s,'#3a2414',y=H[IX['pelvis'],1]+.95,h=.24,off=.05,bw=.34)
    a,b=np.array([1.15,H[IX['neck_01'],1]-.55,0]),np.array([-1.5,H[IX['pelvis'],1]+1.05,0]);medals(s,('#c0392b','#e0a32e','#2e8b57','#2f6fd0'),x=-1.05,y=H[IX['spine_03'],1]+1.95,rows=3);p=fr(s,1.0,H[IX['spine_03'],1]+1.7,.03)
    s.sdf('star',lambda P:(lambda q,r,t:np.maximum(r*np.cos(np.abs((t/(2*np.pi/8))%1-.5)*2*.55)-.36+.10*np.abs(np.abs((t/(2*np.pi/8))%1-.5)*2),np.abs(q[:,2])-.05))(P-p,np.hypot(P[:,0]-p[0],P[:,1]-p[1]),np.arctan2(P[:,0]-p[0],P[:,1]-p[1])),p-.6,p+.6,.035,'#e6bf55',mat='gold',tris=420,near=TORSO);s.sdf('starc',lambda P:sEll(P,p+[0,0,.05],np.array([.13,.13,.06])),p-.3,p+.3,.03,'#b3101a',mat='gloss',tris=90,near=TORSO);return s
def cheeks(s,A):
    P,N,mk=s.skinpos();o=np.zeros(P.shape[:2])
    for x in(.42,-.42):o+=np.exp(-(((P[...,0]-x)/.26)**2+((P[...,1]-s.nose[1]-.05)/.22)**2))*(P[...,2]>s.cz+.3)
    o+=.9*np.exp(-((P[...,0]/.16)**2+((P[...,1]-s.nose[1])/.15)**2))*(P[...,2]>s.nose[2]-.35);return A*(1-o[...,None]*np.array([.02,.22,.18]))
def big_mus(s,c):
    """усы-подкова с закрученными концами — карикатурный знак Батьки"""
    M=s.mouth;y0=s.nose[1]*.60+M[1]*.40-.02;z0=M[2]+.08;c0=hx(c)
    def d(P):
        o=None
        for sg in(1,-1):
            pts=[[0,y0+.02,z0],[sg*.30,y0-.05,z0+.02],[sg*.62,y0-.14,z0-.12],[sg*.95,y0-.10,z0-.32],[sg*1.20,y0+.12,z0-.42],[sg*1.24,y0+.38,z0-.42],[sg*1.08,y0+.50,z0-.38],[sg*.98,y0+.40,z0-.35]];r=[.15,.20,.19,.14,.10,.07,.05,.03]
            for k in range(7):t=sCap(P,pts[k],pts[k+1],r[k],r[k+1]);o=t if o is None else SU(o,t,.07)
        return o+np.sin(P[:,1]*50+np.abs(P[:,0])*18)*.012
    s.sdf('mus',d,[-1.6,y0-.6,z0-.9],[1.6,y0+.9,z0+.5],.034,lambda V,N:np.clip(c0*(1+.30*np.sin(V[:,1]*50+np.abs(V[:,0])*18)[:,None]+.2*noise(V,3,1)[:,None]),0,1),mat='fur',tris=2600)
@reg
def c_doc():
    s=Char('doc',dict(gender=1,age=.60,weight=.52,muscle=.5,height=.62,prop=.55),tall=1.82,det={'nose/nose-scale-vert':.3,'head/head-oval':.3})
    H=s.H;yP=H[IX['pelvis'],1];q=uniform(s,'#eef2f5','#7fb6d6','#5b8fb0');q.save();wk=lambda P,N,mk:np.ones(P.shape)*hx('#e9eef2')*(1+.05*np.sin(np.arctan2(P[...,0],P[...,2])*16))[...,None]*np.where((np.abs(P[...,0])<.04)&(P[...,2]>0),.6,1)[...,None]
    skirt(s,H[IX['calf_l'],1]+.7,.17,wk,flare=-.02,tuck=yP-.55);s.shoes('shoes05','#ffffff');s.face('eyebrow009','#5a3c26','eyelashes01','green');s.hair('short02','#6b4a2b',keep=lambda c:c[:,1]<s.eye[1]+.50);s.extras['hairL']=.05;s.skin('middleage_lightskinned_male_diffuse',(1.03,.96,.92));s.body(gloves=1);wraps(s,'#cfe6f2')
    y0=s.eye[1]+.48;cap3(s,'mcap',lambda V,N:hx('#f6f9fb')[None]*np.ones((len(V),1)),y0,top=-.05,off=.12,tris=900);cuff(s,'mcapb','#ffffff',y0+.22,.27,o=.16,t=.05);zf=s.nose[2]
    f=s.headD();s.sdf('mcr',lambda P:np.maximum(np.abs(f(P)-.20)-.05,np.minimum(np.maximum(np.abs(P[:,0])-.20,np.abs(P[:,1]-y0-.22)-.065),np.maximum(np.abs(P[:,0])-.065,np.abs(P[:,1]-y0-.22)-.20))+9*(P[:,2]<s.cz)),[-.4,y0-.2,s.cz],[.4,y0+.6,zf+.6],.035,'#d81f2a',tris=260)
    glasses(s,'#22262c',r=.27,th=.026);mustache(s,'#6b4a2b',w=.42,th=.11,droop=.12);N0=H[IX['neck_01']]
    pts=[[.62,N0[1]+.05,N0[2]-.55],[.86,N0[1]-.15,N0[2]+.15]]+[fr(s,.72-.42*t,N0[1]-.7-1.7*t,.05).tolist() for t in(0,.5,1)];pt2=[[-p[0],p[1],p[2]] for p in pts[:3]]+[fr(s,-.45,N0[1]-1.7,.05).tolist(),pts[-1]]
    s.sdf('stet',lambda P:U(tubeP(P,pts,[.055]*5),tubeP(P,pt2,[.055]*5),tubeP(P,[pts[0],[0,N0[1]+.10,N0[2]-.78],pt2[0]],[.055]*3)),[-1.5,N0[1]-2.8,N0[2]-1.2],[1.5,N0[1]+.5,N0[2]+2.0],.05,'#23262c',tris=1300,near=TORSO);e=np.array(pts[-1]);s.sdf('steb',lambda P:sCyl(P,e+[0,-.12,.04],.17,.06,ax=2,r=.03),e-.5,e+.5,.035,'#c7d0d8',mat='metal',tris=200,near=TORSO);return s
@reg
def c_armor():
    """броня из магазина: жёсткие пластины на костях, масштабируются под бойца"""
    s=Char('armor',dict(gender=1,age=.5,weight=.5,muscle=.75,height=.62,prop=.7),tall=1.80);H=s.H;yN,yP=H[IX['neck_01'],1],H[IX['pelvis'],1];f=bodyD(s,['spine_01','spine_02','spine_03','pelvis','clavicle_l','clavicle_r'],key='tor');steel=steelc('#c4ccd3');ys=H[IX['spine_03'],1]
    arm=lambda P:np.maximum(np.abs(P[:,0])-1.62+.22*smooth(ys+.6,ys+1.9,P[:,1])*0,-9)
    hole=lambda P:np.maximum(*[np.where(sg*P[:,0]>.95,1.0-np.hypot((P[:,1]-(yN-1.05))/1.12,(P[:,2]-H[IX['upperarm_l'],2]-.05)/1.02),-9) for sg in(1,-1)])
    neck=lambda P:np.where(P[:,1]>yN-1.1,.92-np.hypot(P[:,0]/.95,(P[:,2]-H[IX['neck_01'],2]-.30)/1.10),-9)
    def shell_(P,o,t,y0,y1):return SI(SI(SI(np.abs(f(P)-o)-t,np.maximum(y0-P[:,1],P[:,1]-y1),.08),hole(P),.08),neck(P),.10)
    lo,hi=[-2.2,yP-.3,-2.1],[2.2,yN+.6,2.6]
    s.sdf('a_vest',lambda P:shell_(P,.46,.11,yP+1.0,yN+.15),lo,hi,.085,lambda V,N:hx('#3d4835')*(1+.10*np.sin(V[:,1]*15)*(V[:,1]<ys+1.2))[:,None],bone='spine_03',tris=2200)
    C=[]
    for x in(-.95,-.32,.32,.95):
        q=np.stack([np.full(80,x),np.full(80,yP+1.9),np.linspace(3,0,80)],1);z=q[np.where(f(q)-.57<0)[0][0],2];C.append(np.array([x,yP+1.9,z]))
    s.sdf('a_vest_p',lambda P:np.min([U(sBox(P,c,(.26,.44,.17),.06),sBox(P,c+[0,.36,.03],(.28,.11,.19),.04)) for c in C],0),[-1.5,yP+1.1,.4],[1.5,yP+2.8,2.6],.06,'#333d2c',bone='spine_03',tris=700)
    s.sdf('a_laty',lambda P:shell_(P,.44+.12*0,.07,yP+1.15,yN-.05)-.06*np.exp(-(P[:,0]/.10)**2)*(P[:,2]>0),lo,hi,.08,steel,bone='spine_03',mat='metal',tris=2400)
    yc=ys+1.35;s.sdf('a_laty_c',lambda P:np.maximum(np.maximum(np.minimum.reduce([np.maximum(np.abs(P[:,0])-.12,np.abs(P[:,1]-yc+.05)-1.0),np.maximum(np.abs(P[:,0])-.40,np.abs(P[:,1]-yc-.48)-.11),np.maximum(np.abs(P[:,0])-.62,np.abs(P[:,1]-yc-.02)-.11)]),np.abs(f(P)-.55)-.05),-P[:,2]),[-.9,yc-1.3,.2],[.9,yc+1.2,2.6],.05,'#c0182a',bone='spine_03',mat='gloss',tris=700)
    for sd,sg in(('l',1),('r',-1)):
        a,b=H[IX['upperarm_'+sd]],H[IX['lowerarm_'+sd]];d=(b-a)/np.linalg.norm(b-a)
        def pa(P,a=a,d=d):
            o=None
            for k in range(3):c=a+d*(.02+.42*k)+np.array([0,.05,0]);q=P-c;al=q@d;pr=q-al[:,None]*d;r=np.linalg.norm(pr,axis=1);R=1.02-.09*k;t=np.maximum(np.abs(np.hypot(r/R,np.minimum(al,0)/.55)-1)*R*.8-.045,al-.36);t=np.maximum(t,-(P[:,1]-a[1]+.75-.25*k));o=t if o is None else np.minimum(o,t)
            return o
        s.sdf('a_paul_'+sd,pa,a-[2,2,1.5],a+[2,1.8,1.5],.08,steel,bone='upperarm_'+sd,mat='metal',tris=1300)
    C0=np.array([0,s.eye[1]+.14,s.cz-.02]);R=np.array([s.hw+.27,s.top-s.eye[1]+.10,s.hd2+.30])
    def hel(P):
        q=(P-C0)/R;q[:,1]=np.maximum(q[:,1],0);r=np.linalg.norm(q,axis=1);fl=.22*smooth(s.eye[1]+.45,s.eye[1]+.05,P[:,1]);k=smooth(s.cz+.1,s.cz+.8,P[:,2]);return SI(np.abs((r-1)*R[0]-fl)-.055,(s.eye[1]-.15+.50*k)-P[:,1],.05)
    s.sdf('a_helm',hel,[-1.8,s.eye[1]-.6,s.cz-R[2]-.6],[1.8,s.top+.6,s.cz+R[2]+.6],.055,'#59656f',mat='metal',tris=1700)
    c=np.array([0,0,0.]);
    def sh(P):
        r=np.hypot(P[:,0],P[:,1]);z=P[:,2]-.55*(1-(r/3.0)**2);o=np.maximum(np.abs(z)-.10,r-2.75);rim=sTor(P,np.array([0,0,.10]),2.72,.12,ax=2);boss=sEll(P,np.array([0,0,.52]),np.array([.55,.55,.40]));return U(o,rim,boss)
    s.sdf('a_shield',sh,[-3.1,-3.1,-.5],[3.1,3.1,1.3],.10,lambda V,N:np.where((np.hypot(V[:,0],V[:,1])>2.55)[:,None]|(np.hypot(V[:,0],V[:,1])<.62)[:,None],hx('#d0a94a'),hx('#9aa6b2')),bone='lowerarm_l',mat='metal',tris=2200)
    s.sdf('a_shield_c',lambda P:np.maximum(np.minimum.reduce([np.maximum(np.abs(P[:,0])-.17,np.abs(P[:,1])-1.9),np.maximum(np.abs(P[:,0])-.62,np.abs(P[:,1]-1.0)-.16),np.maximum(np.abs(P[:,0])-.95,np.abs(P[:,1]-.1)-.16)]),np.abs(P[:,2]-.55*(1-((P[:,0]**2+P[:,1]**2)/9))-.10)-.07),[-1.3,-2.2,-.2],[1.3,2.2,1.0],.08,'#c0182a',bone='lowerarm_l',mat='gloss',tris=600)
    s.extras['H']={k:(H[IX[k]]*.1*s.scale).round(4).tolist() for k in('spine_03','upperarm_l','upperarm_r','head','lowerarm_l')};return s
