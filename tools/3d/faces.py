import asyncio,json,base64,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
H='iskra tihiy barb babulya tapki it knight admin roza student'.split();E='vahter izb tihar diktor omon sudya avtozak umka general batka'.split();O='/home/claude/kulak-kombat/assets/p/';os.makedirs(O,exist_ok=True)
async def main():
  L=sys.argv[1:] or H+[e+':1' for e in E]+['doc']
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':600,'height':600});pg.on('pageerror',lambda e:print('ERR',str(e)[:400]))
    await pg.goto('http://localhost:8790/faces.html');T=0
    for i in range(0,len(L),5):
      r=await pg.evaluate("o=>faces(o)",{'list':L[i:i+5],'size':512})
      for k,v in r.items():im=Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).resize((256,256),Image.LANCZOS);im.save(O+k+'.webp',quality=82,method=6);T+=os.path.getsize(O+k+'.webp')
    I=[['bat','w:bat'],['katana','w:katana'],['mech','w:mech'],['kuvalda','w:kuvalda'],['skovoroda','w:skovoroda'],['klyushka','w:klyushka'],['shoker','w:shoker'],['knuck','w:knuck'],['vest','a:a_vest+a_vest_p'],['laty','a:a_laty+a_laty_c+a_paul_l+a_paul_r'],['zlaty','a:a_laty+a_laty_c+a_paul_l+a_paul_r'],['helm','a:a_helm'],['shield','a:a_shield+a_shield_c']]
    r=await pg.evaluate("o=>icons(o)",{'list':I,'size':384});O2=O.replace('/p/','/i/');os.makedirs(O2,exist_ok=True)
    for k,v in r.items():im=Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).resize((192,192),Image.LANCZOS);im.save(O2+k+'.webp',quality=84,method=6);T+=os.path.getsize(O2+k+'.webp')
    S=Image.new('RGB',(7*150,300),'#2a2420')
    for i,(k,_) in enumerate(I):im=Image.open(O2+k+'.webp').convert('RGBA').resize((150,150));S.paste(im,(i%7*150,i//7*150),im)
    S.save('/home/claude/t/ic.jpg',quality=86);print('КБ',T//1024);await b.close()
  S=Image.new('RGB',(7*200,3*200));
  for i,l in enumerate([x.split(':')[0] for x in H+E+['doc']]):
    im=Image.open(O+l+'.webp').convert('RGBA').resize((200,200));bg=Image.new('RGBA',(200,200),'#8E0A1F' if i<10 else '#4a5038');bg.alpha_composite(im);S.paste(bg.convert('RGB'),(i%7*200,i//7*200))
  S.save('/home/claude/t/faces.jpg',quality=86)
asyncio.run(main())
