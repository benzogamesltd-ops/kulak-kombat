import asyncio,base64,io,os,re,json
from playwright.async_api import async_playwright
from PIL import Image
s=open('/home/claude/kulak-kombat/index.html').read();L=[]
for m in re.finditer(r"\{id:'(skin_\w+)',t:'s'.*?pal:(\{.*?\})",s):L.append([m.group(1),'student',json.loads(re.sub(r"(\w+):'",r'"\1":"',m.group(2)).replace("'",'"')),False])
L.append(['vatnik','avtozak' if 0 else 'it',None,True])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page();pg.on('pageerror',lambda e:print('ERR',str(e)[:400]));await pg.goto('http://localhost:8790/faces.html');r=await pg.evaluate("o=>skins(o)",L);O='/home/claude/kulak-kombat/assets/i/';S=Image.new('RGB',(len(L)*130,130),'#2a2420')
    for i,(k,v) in enumerate(r.items()):im=Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).resize((192,192),Image.LANCZOS);im.save(O+k+'.webp',quality=84,method=6);q=im.resize((130,130));S.paste(q,(i*130,0),q)
    S.save('/home/claude/t/sk.jpg',quality=86);print([x[0] for x in L]);await b.close()
asyncio.run(main())
