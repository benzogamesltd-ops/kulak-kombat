import asyncio,sys,json
from playwright.async_api import async_playwright
async def main():
  o=json.loads(sys.argv[1]);cw,ch=o.get('cw',430),o.get('ch',620);V=o.get('views',['full','face']);h=sum(cw if v=='face' else ch for v in V)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':cw*len(o['list']),'height':h})
    pg.on('pageerror',lambda e:print('ERR',str(e)[:400]));pg.on('console',lambda m:print('LOG',m.text[:300]) if m.type=='error' and '404' not in m.text else None)
    await pg.goto('http://localhost:8790/look.html');await pg.evaluate("o=>look(o)",o);await pg.screenshot(path=o['out'],type='jpeg',quality=88);await b.close()
asyncio.run(main())
