# общие текстуры (WebP): нормали одежды, обувь, волосы, брови, ресницы, глаза, фактуры
import os,numpy as np
from PIL import Image
D='/home/claude/src/mhd/usr/share/makehuman/data/';O='/home/claude/k3/build/t/';os.makedirs(O,exist_ok=True)
def bleed(im):
    from scipy.ndimage import distance_transform_edt as edt
    a=np.asarray(im).copy();k=a[...,3]>150
    if k.all() or not k.any():return im
    _,i=edt(~k,return_indices=True);a[...,:3]=np.where(k[...,None],a[...,:3],a[i[0],i[1],:3]);return Image.fromarray(a)
def sv(im,n,q=78,**k):im.save(O+n+'.webp',quality=q,method=6,**k);print(n,os.path.getsize(O+n+'.webp')//1024,'КБ',im.size)
for g in('male_casualsuit01','male_casualsuit02','male_casualsuit03','male_casualsuit04','male_casualsuit05','male_casualsuit06','male_worksuit01','female_casualsuit01','female_elegantsuit01','female_sportsuit01','male_elegantsuit01'):
    f=f'{D}clothes/{g}/{g}_normal.png'
    if os.path.exists(f):sv(Image.open(f).convert('RGB').resize((768,768),Image.LANCZOS),'n_'+g,72)
    else:print('нет нормалей',g)
for i in range(1,7):
    f=f'{D}clothes/shoes0{i}/';p=[x for x in os.listdir(f) if x.endswith('diffuse.png')];sv(Image.open(f+p[0]).convert('RGB').resize((512,512),Image.LANCZOS),f'shoes0{i}',74)
for h in('afro01','bob01','bob02','braid01','long01','ponytail01','short01','short02','short03','short04'):
    p=[x for x in os.listdir(D+'hair/'+h) if x.endswith('diffuse.png')][0];im=bleed(Image.open(f'{D}hair/{h}/{p}').convert('RGBA'));im=im.resize((768,768) if im.size[0]>1024 else (512,512),Image.LANCZOS);sv(im,h,72,exact=True)
for k in('eyebrow001','eyebrow002','eyebrow004','eyebrow006','eyebrow009','eyebrow010','eyebrow012'):
    d=f'{D}eyebrows/{k}/';p=[x for x in os.listdir(d) if x.endswith('.png')][0];sv(bleed(Image.open(d+p).convert('RGBA')).resize((256,256),Image.LANCZOS),k,70,exact=True)
for k in('eyelashes01','eyelashes02'):
    d=f'{D}eyelashes/{k}/';p=[x for x in os.listdir(d) if x.endswith('.png')][0];sv(bleed(Image.open(d+p).convert('RGBA')).resize((256,256),Image.LANCZOS),k,70,exact=True)
for k in('brown','blue','green','grey','deepblue','brownlight'):sv(Image.open(f'{D}eyes/materials/{k}_eye.png').convert('RGB').resize((256,256),Image.LANCZOS),'eye_'+k,80)
