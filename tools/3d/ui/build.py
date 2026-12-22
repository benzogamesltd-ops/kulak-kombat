# собирает index.html: база из git (3D-версии ещё нет) + мост + интерфейс + переводы
import subprocess,re,json,sys
sys.path.insert(0,'/home/claude/k3/ui');from tr import TR
R='/home/claude/kulak-kombat/';BASE='638eea2'
s=subprocess.run(['git','-C',R,'show',BASE+':index.html'],capture_output=True,text=True,check=True).stdout
br=open('/home/claude/k3/bridge.js').read();ui=open('/home/claude/k3/ui/ui.js').read();css=open('/home/claude/k3/ui/ui.css').read()
def rep(a,b,n=1):
    global s
    if a not in s:raise SystemExit('НЕТ: '+a[:90])
    s=s.replace(a,b,n)
def rmfn(name):
    """убрать старую функцию целиком (по скобкам с учётом строк)"""
    global s
    m=re.search(r'(?m)^(async )?function '+re.escape(name)+r'\(',s)
    if not m:raise SystemExit('нет функции '+name)
    i=s.index('{',s.index(')',m.end()-1) if False else m.end());# тело
    # пропускаем параметры
    d=0;j=m.end()-1
    while True:
        c=s[j]
        if c=='(':d+=1
        elif c==')':
            d-=1
            if d==0:break
        j+=1
    i=s.index('{',j);d=0;q=None;j=i;esc=False;tpl=False
    while True:
        c=s[j]
        if q:
            if esc:esc=False
            elif c=='\\':esc=True
            elif c==q:q=None
        else:
            if c in '\'"`':q=c
            elif c=='/' and s[j+1]=='/':j=s.index('\n',j);continue
            elif c=='{':d+=1
            elif c=='}':
                d-=1
                if d==0:break
        j+=1
    e=j+1
    if s[e:e+1]=='\n':e+=1
    s=s[:m.start()]+s[e:]
# ── стили и разметка ──
a=s.index('<style>');b=s.index('</style>');s=s[:a]+'<style>\n'+css+s[b:]
a=s.index('<div id="wrap">');b=s.index('<script>',a)
s=s[:a]+'''<div id="wrap"><canvas id="c"></canvas><button id="pz"></button><button id="mu"></button><div id="menu"></div><button id="lg"></button></div>
<div id="ctl"><div><button id="bl" data-k="A"></button><button id="br" data-k="D"></button><button id="bj" data-k="W"></button><button id="bgd" data-k="E" style="display:none"></button></div>
<div class="r"><button class="x" id="be" data-k="U"></button><button class="x" id="bn" data-k="I"></button><button id="bb" data-k="S"></button><button class="a" id="bh" data-k="J"></button><button class="a" id="bk" data-k="K"></button><button id="bs" data-k="L"></button></div></div>
<div id="sat" style="position:fixed;top:0;width:0;height:env(safe-area-inset-top,0px);visibility:hidden"></div>
<div id="spl"><div class="logo"><b>KULAK</b><b>KOMBAT</b></div><div class="lo"><i id="spb"></i></div></div>
'''+s[b:]
rep('manifest.webmanifest?v=3','manifest.webmanifest?v=4')
rep('<meta name="theme-color" content="#0f1a24">','<meta name="theme-color" content="#8a0c20">')
rep("</title>","</title>\n<meta name=\"claude:search\" content=\"Сатирический 3D-файтинг в духе классических боёв один на один: выбираешь бойца, проходишь лестницу из десяти соперников до Батьки Усача или мировой тур по десяти странам. Удары руками, ногами, локтями и коленями, блок со щитом, спецприёмы, серии с разворота. Есть магазин оружия, брони и образов, награды, девять языков. Яркие красно-льняные экраны с белорусским узором.\">")
# ── старые экраны долой ──
for f in ['drawLogo','menuHTML','pick','begin','startFight','next','vsHTML','nextScreen','lose','loseScreen','muPos','pzShow','selStart','renderSel','setSel','selLoop','portrait','wrapTxt','pauseGame','pauseScreen','resume','bubble','drawCameo','bar','pvLoop','photo','photoURL','face','openLang','langDone']:rmfn(f)
rep("document.getElementById('mu').onclick=()=>{muted=!muted;document.getElementById('mu').textContent=muted?'🔇':'🔊';if(!muted)ac()};",'')
s=re.sub(r"(?m)^document\.getElementById\('pz'\)\.onclick=.*\n",lambda m:m.group(0),s)
# ── мост и размеры ──
rep("function resize(){","/* 3D */\n"+br+"function resize(){")
rep("ctx.setTransform(d,0,0,d,0,0);G=H-34;","ctx.setTransform(d,0,0,d,0,0);{const c=$('ctl').offsetHeight;G=W<=700&&c?H-c-(G3on?20:14):H-Math.max(G3on?56:40,Math.min(130,H*.14),H<520&&c?c*.9:0)}")
rep("FS=Math.max(1.2,Math.min(3.2,H/300,W/300));SC=FS/2}","FS=G3on?Math.max(1.1,Math.min(3.5,H/262,W/236)):Math.max(1.2,Math.min(3.2,H/300,W/300));SC=FS/2}")
rep("let LQ=0,fA=1/60,fT=0;","let LQ=0,fA=1/60,fT=0,camCX=0,camCY=0;")
rep("if(!LQ&&fT>2.5&&fA>1/40){LQ=1;resize()} // слабое устройство: снижаем нагрузку","if(fT>2.6&&introT>1&&!g3Force){qTune();fT=0;fA=1/60}")
rep(" if(!run)return;const raw="," if(!run)return;if(g3Lost){last=t;requestAnimationFrame(loop);return}const raw=")
rep("msgT-=dt;shake=Math.max(0,shake-dt*30);draw();","for(const f of[P,E])f.x=Math.max(30*FS,Math.min(W-30*FS,f.x));msgT-=dt;shake=Math.max(0,shake-dt*30);g3Fr++;if(G3on)g3Tick(dt);draw();")
# бойцы не проходят друг сквозь друга
rep("  strike(P,E);strike(E,P);docUpdate(dt);","  {const q=E.x-P.x,m=52*FS;if(Math.abs(q)<m&&P.y<40&&E.y<40){const fw=P.y>0&&P.av&&P.av*q>0&&Math.abs(q)<27*FS?-1:1,o=Math.min((m-Math.abs(q)*fw)*.5,560*FS*dt)*(q<0?-1:1)*fw,cl=x=>Math.max(30*FS,Math.min(W-30*FS,x));P.x=cl(P.x-o);E.x=cl(E.x+o)}const a=P.y>=E.y?P:E,b=a===P?E:P,z=a.y>10&&Math.abs(q)<64*FS?.46:0;a.zo=(a.zo||0)+(z-(a.zo||0))*Math.min(1,dt*13);b.zo=(b.zo||0)*Math.max(0,1-dt*13)}\n  strike(P,E);strike(E,P);docUpdate(dt);")
rep("ctx.translate(W/2,cy);ctx.scale(camZ,camZ);ctx.translate(-cx,-cy)}","ctx.translate(W/2,cy);ctx.scale(camZ,camZ);ctx.translate(-cx,-cy);camCX=cx;camCY=cy}")
rep("ARB[ar](at,arenaPo());ARF[ar](at);drawSplats();drawDust();drawDoc();fighter(P);fighter(E);","const g3=g3ok()&&P._a&&E._a,ph=g3?phN:null;if(g3){const bk=ph&&g3Behind();if(!ph)bg3(ar,at,G-.27*75*FS);else if(bk)g3Back(camCX,camCY,ph);if(!ph||bk){fx3b(P);fx3b(E);if(doc)doc3(1)}g3Draw(camCX,camCY,ph,bk);drawSplats();drawDust();fx3f(P);fx3f(E);if(doc)doc3(2)}else{ARB[ar](at,arenaPo());ARF[ar](at);drawSplats();drawDust();drawDoc();fighter(P);fighter(E)}")
rep("drawShots();drawTosses();drawGadgets();ARX[ar](at);","if(g3){shots3();tosses3();gadgets3()}else{drawShots();drawTosses();drawGadgets()}(ph&&ARP[ar]||ARX[ar])(at);")
rep("ctx.globalCompositeOperation='soft-light';ctx.globalAlpha=.3;","ctx.globalCompositeOperation='soft-light';ctx.globalAlpha=ph?.1:.3;")
rep("{const now=performance.now(),cdt=","const phN=g3Plate();{const now=performance.now(),cdt=")
rep("tf=over&&winF?(P.x+E.x)/2:W/2;","tf=over&&winF?(P.x+E.x)/2:W/2+(phN?arenaPo()*W*.11:0);")
rep("cx=Math.max(hw2,Math.min(W-hw2,camX));","pd=phN?W*.05:0,cx=Math.max(hw2-pd,Math.min(W-hw2+pd,camX));")
rep("ctx.fillRect(-10,-10,W+20,H+20);ctx.restore()}vig();","ctx.fillRect(-10,-10,W+20,H+20);ctx.restore()}vig(ph?.34:.5);")
rep("function vig(){","function vig(a_=.5){")
rep("g.addColorStop(1,'rgba(0,0,0,.5)');ctx.fillStyle=g;ctx.fillRect(0,0,W,H)}","g.addColorStop(1,'rgba(0,0,0,'+a_+')');ctx.fillStyle=g;ctx.fillRect(0,0,W,H)}")
rep("function drawDoc(){if(!doc)return;const d=doc,f=d.f,t=performance.now()/1000;\n if(d.st=='fall')","function drawDoc(ph){if(!doc)return;const d=doc,f=d.f,t=performance.now()/1000;\n if(d.st=='fall'&&ph!=2)")
rep(" fighter(f);\n if(d.st=='wait'){"," if(!ph)fighter(f);if(ph==1)return;\n if(d.st=='wait'){")
# ── полосы и надписи ──
a=s.index(" const bw=W/2-48;bar(12,bw,P");b=s.index(" drawCameo();\n ctx.restore()}",a);s=s[:a]+" hud();fightText(ar);\n"+s[b:]
# шрифты рисованных надписей
s=s.replace("ctx.font='bold 22px sans-serif'","ctx.font=kf(34)")
s=s.replace("ctx.font='bold '+Math.round(13+3*p)+'px sans-serif'","ctx.font=kf(24+4*p)").replace("ctx.font='bold '+Math.round(16+4*pz)+'px sans-serif'","ctx.font=kf(28+5*pz)")
rep("function fitFont(txt,max,w,wt){let z=max;do{ctx.font=(wt||'bold ')+z+'px sans-serif'}","function fitFont(txt,max,w,wt){let z=max;do{ctx.font='800 '+z+'px KT,sans-serif'}")
# ── кровь, голос, вибрация ──
rep("function blood(x,h,n){","function blood(x,h,n){if(!OPT.blood){spark(x,h,'#ffe2b8',n>>1);return}")
rep("function speak(t){try{if(!window.speechSynthesis||muted)return;","function speak(t){try{if(!window.speechSynthesis||muted||!OPT.voice)return;")
rep("  if(a.p){coins+=cmul(1);combo++;","  buzz(a.p?(a.sp||fin?45:16):(a.sp||fin?90:34));\n  if(a.p){coins+=cmul(1);combo++;")
rep("for(const p of bl){ctx.beginPath();ctx.arc(p.x,G-p.y,p.r,0,7);ctx.fill()}","ctx.strokeStyle='#a00f1e';ctx.lineCap='round';for(const p of bl){ctx.lineWidth=p.r*1.25;ctx.beginPath();ctx.moveTo(p.x,G-p.y);ctx.lineTo(p.x-p.vx*.02,G-p.y+p.vy*.02);ctx.stroke()}drawHits();")
rep("ctx.globalAlpha=a;ctx.fillStyle=p.c;ctx.fillRect(p.x,G-p.y,5,5)}","ctx.globalAlpha=a;ctx.strokeStyle=p.c;ctx.lineWidth=2.6;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(p.x,G-p.y);ctx.lineTo(p.x-p.vx*.028,G-p.y+p.vy*.028);ctx.stroke()}")
rep("spark(d.x-a.dir*20,hy,'#cfe8ff',5);","spark(d.x-a.dir*20,hy,'#cfe8ff',5);impact(d.x-a.dir*34*FS,hy,.35,'190,220,255');")
rep("blood(d.x,hy,a.sp?28:(fin||a.kick||a.kne?14:10));","{const ih=(d.y+(a.kne||a.kick&&!a.spin&&a.v==0?62:a.elb||!a.kick?104:96))*FS;blood(d.x-a.dir*8*FS,ih,a.sp?28:(fin||a.kick||a.kne?14:10));impact(d.x-a.dir*14*FS,ih,a.sp?1.25:fin?1:.55,a.p&&item('fx').tr||(a.sp?'255,200,70':0))}")
rep("tosses.push({x0:W-90,y0:H*.46-70,","tosses.push({x0:W-camS()*.55,y0:camY()+camS()*.6,")
# ── гаджеты: фотографии на кнопке, аптечка всплывает над бойцом ──
rep("b.innerHTML=g.ic+'<small","b.innerHTML=(GIC[g.id]?'<img src=\"assets/s/'+GIC[g.id]+'.webp'+(AV?'?v='+AV:'')+'\" alt=\"\">':g.ic)+'<small")
rep("if(g.id=='g_medkit'){","if(g.id=='g_medkit'){medT=performance.now();")
# ── ошибки боя: после нокаута всё должно доиграть до конца ──
rep(" }\n for(const p of parts){p.x+=p.vx*dt;"," }else{for(const f of[P,E]){f.atk=Math.max(0,f.atk-dt);f.stun=Math.max(0,f.stun-dt);f.blk=false;if(f.kb){f.x+=f.kb*dt*SC;f.kb*=Math.pow(.02,dt);if(Math.abs(f.kb)<5)f.kb=0}f.x=Math.max(30*FS,Math.min(W-30*FS,f.x));if(f.y>0||f.vy>0){f.vy-=1500*dt;f.y+=f.vy*dt;if(f.y<=0){f.y=0;f.vy=0}}}docUpdate(dt);batUpdate(dt);gadgetUpdate(dt);bmsgT-=dt;if(cam.t>0)cam.t-=dt}\n for(const p of parts){p.x+=p.vx*dt;")
# прыжок: можно перелететь через соперника (иначе до врача в углу не добраться) и увернуться от снаряда
rep("if(f.y<=0&&f.stun<=0){f.vy=450;","if(f.y<=0&&f.stun<=0){f.vy=520;if(f.p)f.av=k.r-k.l;")
rep("P.x+=v*P.s.spd*dt*(P.blk?.5:1)*SC*tal('spd')*(P.bspd||1);","if(P.y>0){if(v)P.av=v}else P.av=0;P.x+=(P.y>0?(P.av||0)*Math.max(P.s.spd*1.5,300):v*P.s.spd*(P.blk?.5:1))*dt*SC*tal('spd')*(P.bspd||1);")
rep("  if(live&&P.stun<=0&&P.atk<=0){const v=","  if(live&&P.y>0&&P.atk>0&&P.av&&P.stun<=0&&!P.dk)P.x+=P.av*Math.max(P.s.spd*1.5,300)*.85*dt*SC;\n  if(live&&P.stun<=0&&P.atk<=0){const v=")
rep("<26*FS&&d.y<90){s.dead=1;","<26*FS&&d.y<58){s.dead=1;")
rep("Math.abs(P.x-f.x)<40*FS&&P.y<40)","Math.abs(P.x-f.x)<46*FS&&P.y<40)")
# снаряд, долетевший после нокаута, победителя не ранит
rep("&&d.y<58){s.dead=1;land(","&&d.y<58){s.dead=1;if(!over)land(")
# поворот телефона во время боя: бойцы остаются на своих местах
rep("function resize(){const d=","function resize(){const W0=W,d=")
rep("FS=G3on?Math.max(1.1,Math.min(3.5,H/262,W/236)):Math.max(1.2,Math.min(3.2,H/300,W/300));SC=FS/2}","FS=G3on?Math.max(1.1,Math.min(3.5,H/262,W/236)):Math.max(1.2,Math.min(3.2,H/300,W/300));SC=FS/2;if(W0&&W&&Math.abs(W0-W)>1&&P&&E){const q=W/W0;for(const o of[P,E,doc&&doc.f,drone,...shots,...splats])if(o)o.x*=q;for(const p of tosses)p.x0*=q;camX*=q}}")
rep("else if(d.st=='wait'){\n","else if(d.st=='wait'){f.x=Math.max(34*FS,Math.min(W-34*FS,f.x));\n")
# кнопки движения: палец можно вести с одной на другую, ничего не залипает
rep("function hold(id,key){const e=document.getElementById(id);e.onpointerdown=()=>k[key]=1;e.onpointerup=e.onpointerleave=e.onpointercancel=()=>k[key]=0}","function hold(id,key){const e=document.getElementById(id);e.onpointerdown=ev=>{try{e.releasePointerCapture(ev.pointerId)}catch(_){}k[key]=1};e.onpointerenter=ev=>{if(ev.buttons&1)k[key]=1};e.onpointerup=e.onpointerleave=e.onpointercancel=()=>k[key]=0}\naddEventListener('contextmenu',e=>e.preventDefault());")
# Enter и Пробел, которыми бил боец, не должны сразу закрыть итог боя
rep("if((e.code=='Enter'||e.code=='Space')&&!e.repeat){","if((e.code=='Enter'||e.code=='Space')&&!e.repeat&&performance.now()>noTap){")
# ── магазин и награды: цвета под новый стиль ──
rep('<h1>МАГАЗИН</h1>','<h1>Магазин</h1>');rep('<h1>ПРОГРЕСС</h1>','<h1>Награды</h1>')
s=re.sub(r' style="border-color:#(?:b05cff|ff8ab0|3ddc84|2f5677)"','',s)
s=s.replace(' style="border-radius:12px"','').replace('color:#cfe3f5','color:#e8dfd0').replace('color:#9fb6cc','color:#c0b2a2').replace(' style="background:linear-gradient(#ffb21a,#d6561a)"','').replace("background:linear-gradient(#3ddc84,#1b8a4b)","background:#eab043;color:#2a1606").replace('<button style="background:#2f6b45">','<button style="background:#5fa870">')
rep("""' style="border-color:'+(got?'#2f5677':done?'#7dff9a':'#2f5677')+(got?';opacity:.6':'')+'">""" if False else "style=\"border-color:'+(got?'#2f5677':done?'#7dff9a':'#2f5677')+(got?';opacity:.6':'')+'\"","style=\"'+(got?'opacity:.55':done?'box-shadow:inset 0 0 0 2px #eab043':'')+'\"")
s=re.sub(r"background:linear-gradient\(90deg,#b05cff,#[0-9a-f]+\)",'',s)
rep("d.className='toast';d.innerHTML=m;","d.className='toast';d.innerHTML=emo(m);")
rep("TABS.map(([k,l])=>'<button class=\"'+(k==shopTab?'on':'')+'\" onclick=\"setTab(\\''+k+'\\')\">'+T(l)+'</button>')","TABS.map(([k,l])=>'<button class=\"'+(k==shopTab?'on':'')+'\" onclick=\"setTab(\\''+k+'\\')\">'+tabH(k,T(l))+'</button>')")
rep("vfx(item('v').vk,W,H,performance.now()/1000,E.x,G-40*FS)","vfx(item('v').vk,W,H,performance.now()/1000,E.x,G-16*FS,{x:P.x-P.dir*34*FS,y:G+3*FS,h:265*FS,s:-P.dir})")
s=s.replace('<s style="color:#ffe">','<s>')
# ── клавиши и язык ──
rep("else if(menu.className=='shop'){progOn=0;shopRet()}e.preventDefault();return}","else if(menu.className=='shop'){progOn=0;shopRet()}else if(menu.className=='se')pick();else if(menu.className=='box'&&menu.querySelector('.cred'))setBk();e.preventDefault();return}")
rep(".forEach(([id,t])=>document.getElementById(id).textContent=T(t));",".forEach(([id,t])=>{const e=document.querySelector('#'+id+' span');if(e)e.textContent=T(t)});")
s=re.sub(r"\n document\.getElementById\('lg'\)\.textContent='🌐 '\+LANG\.toUpperCase\(\)\}","}",s)
rep("applyLang();resize();pick();\n</script>",ui+"\napplyLang();resize();bootUI();\n</script>")
# ── переводы ──
a=s.index("\nI18K=")+6;b=s.index(";\nI18N=",a);c=b+7;d=s.index(";KI=null;",c);K=json.loads(s[a:b]);N=json.loads(s[c:d]);L=['be','en','de','pl','uk','it','es','fr']
for k,v in TR.items():
    assert len(v)==8,k
    if k in K:continue
    K.append(k)
    for l,x in zip(L,v):N[l].append(x)
s=s[:a]+json.dumps(K,ensure_ascii=False)+";\nI18N="+json.dumps(N,ensure_ascii=False,separators=(',',':'))+s[d:]
import hashlib,os
h=hashlib.sha1()
fl=[]
for dp,_,fs in sorted(os.walk(R+'assets')):
    for f in sorted(fs):
        p=os.path.join(dp,f);q=os.path.relpath(p,R)
        if f in('files.json','LICENSES.txt','OFL.txt'):continue
        h.update(open(p,'rb').read());fl.append(q)
AV=h.hexdigest()[:7];s=s.replace('__AV__',AV)
VQ=[q+('?v='+AV if q.split('/')[1] in('m','t','a','s') or q.endswith(('kk3d.js','anim.json','crowd.json')) else '') for q in fl]
json.dump(VQ,open(R+'assets/files.json','w'),indent=0)
sw=open('/home/claude/k3/ui/sw.js').read().replace('__AV__',AV);open(R+'sw.js','w').write(sw);print('версия',AV,len(fl),'файлов')
open(R+'index.html','w').write(s);print('index.html',len(s.encode())//1024,'КБ',len(K),'строк')
