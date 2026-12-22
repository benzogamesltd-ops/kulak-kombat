# толпа: силуэты настоящих бойцов, упрощённые до ~420 треугольников
import asyncio,numpy as np,trimesh,json,base64
from playwright.async_api import async_playwright
from skimage.measure import marching_cubes
import fast_simplification as fs
L=[['student','win',.3,False],['roza','stand',.2,False],['it','cheer',.3,False],['tapki','win',.7,True],['admin','stand',.6,True],['babulya','win',.1,False]]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page();pg.on('pageerror',lambda e:print('ERR',str(e)[:400]));await pg.goto('http://localhost:8790/faces.html');r=await pg.evaluate("o=>bakeP(o)",L);await b.close()
  out=[]
  for V,I in r:
    V=np.array(V).reshape(-1,3);I=np.array(I).reshape(-1,3);m=trimesh.Trimesh(V,I,process=False);q=.028;g=m.voxelized(q).fill();G=np.pad(g.matrix,3).astype(float)
    from scipy.ndimage import gaussian_filter as gf
    v,f,_,_=marching_cubes(gf(G,.8),.42);v=(v-3)*q+g.translation;v,f=fs.simplify(v.astype(np.float32),f[:,::-1].astype(np.int32),target_count=430);t=trimesh.Trimesh(v,f);
    if t.volume<0:f=f[:,::-1]
    v=v-[(v[:,0].min()+v[:,0].max())/2,v[:,1].min(),0];out.append({'v':base64.b64encode((np.clip(v,-3,3)*10000).astype('<i2').tobytes()).decode(),'i':base64.b64encode(f.astype('<u2').tobytes()).decode()});print(len(v),len(f),v.max(0).round(2))
  json.dump(out,open('build/crowd.json','w'));print(len(json.dumps(out))//1024,'КБ')
asyncio.run(main())
