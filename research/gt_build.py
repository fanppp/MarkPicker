from PIL import Image as I, ImageDraw as D, ImageFont as F, ImageFilter as Fil,ImageOps as O,ImageColor
import numpy as np,random,math,json,shutil,hashlib,xlsxwriter
from pathlib import Path as P
R=P('MP_GT');S=R/'sources'
for n in 'images marked labels thumb'.split():(R/n).mkdir(exist_ok=True)
paths=json.load(open('gt_paths.json'))
for i in range(14):shutil.copyfile(paths[i],S/f'local{i}.jpg')
names='照片窗口 画框与底栏 普通文字 品牌字标 图形标识 艺术文字 几何图形 色彩组件 装饰素材 复杂纹理特效'.split()
routes='窗口定位与换图 保留原框并排除窗口 OCR与内置字体近似匹配 匹配字标资源或分离 图标前景分离 精细抠图保留笔画 轮廓拟合 色值与布局采样 提取装饰素材 专项处理或人工确认'.split()
colors='#147afb #9951dc #008c52 #cf1d42 #ef6500 #b58800 #009dab #d33495 #905932 #64748b'.split()
white='#ffffff';black='#152435';red='#bf243b';gold='#ffdb87';kai='STXINGKA';sig='BRUSHSCI'
def font(s,f='msyh'):
 return F.truetype('C:/Windows/Fonts/'+f+('.ttc' if f.startswith('msyh') else '.ttf'),s)
def src(n):
 if n not in sources:sources.append(n)
 return O.exif_transpose(I.open(S/n)).convert('RGB')
def add(t,b,r,label=''):
 x,y,u,v=map(round,b);b=[max(0,x),max(0,y),min(W,u),min(H,v)]
 if b[0]>=b[2] or b[1]>=b[3]:return
 items.append(dict(id=len(items)+1,category='T%02d'%t,name=names[t-1],bbox_xyxy=b,relation=r,detail=label,route='整块保留，需要编辑时再做'+routes[t-1] if r=='Frame' and t>2 else routes[t-1]))
def layer():return I.new('RGBA',(W,H))
def place(a,t,label='',alpha=1,rel=None):
 b=a.getbbox()
 if not b:return
 if alpha!=1:a.putalpha(a.getchannel(3).point(lambda v:int(v*alpha)))
 im.paste(a,(0,0),a)
 if t:
  m=np.array(a.getchannel(3))>0
  add(t,b,rel or ('Overlay' if win[m].all() else 'Frame' if not win[m].any() else 'Cross'),label)
def text(s,x,y,z=34,t=3,c=None,f='msyh',ang=0,alpha=1,fx='',occ=0):
 ft=font(z,f);b=ft.getbbox(s);q=I.new('RGBA',(b[2]-b[0]+40,b[3]-b[1]+40));d=D.Draw(q)
 if fx in ['glow','edge']:d.text((23-b[0],24-b[1]),s,font=ft,fill=gold if fx=='glow' else black,stroke_width=3);q=q.filter(Fil.GaussianBlur(6 if fx=='glow' else 2));d=D.Draw(q)
 d.text((20-b[0],20-b[1]),s,font=ft,fill=c or ink,stroke_width=int(fx=='edge'),stroke_fill=black)
 if fx in ('fade','dry','glow'):
  m=np.array(q);h,w=m.shape[:2];Y,X=np.mgrid[:h,:w];X=X/w;Y=Y/h
  if fx=='fade':m[:,:,3]=(m[:,:,3]*[1-X,4*X*(1-X),np.maximum(0,1-2*((X-.5)**2+(Y-.5)**2))][k])
  if fx=='dry':m[:,:,3][np.random.random((h,w))<.24]=0
  if fx=='glow':m[:,:,1]=255-X*160;m[:,:,2]=230-X*190
  q=I.fromarray(m)
 q=q.rotate(ang,expand=True,resample=2);a=layer();a.paste(q,(int(x-q.width/2),int(y-q.height/2)))
 if occ:
  m=a.getchannel(3);d=D.Draw(m);d.polygon([(846,80),(929,45),(986,50),(1030,120),(1025,255),(1079,327),(1079,896),(805,896),(834,604),(769,508),(743,410),(772,386),(821,408),(876,288),(914,267),(865,243),(826,193)],fill=0)
  if occ==2:d.ellipse((300,540,475,720),fill=0)
  a.putalpha(m)
 place(a,t,s,alpha)
def draw(t,fn,label='',alpha=1,blur=0):
 a=layer();fn(D.Draw(a));place(a.filter(Fil.GaussianBlur(blur)) if blur else a,t,label,alpha)
def rect(b,c,t=7,al=1):draw(t,lambda d:d.rectangle(b,fill=c),'色块' if t==8 else '矩形',al)
def ring(x,y,r,c=white,t=7,al=1,w=4):draw(t,lambda d:d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=w),'圆环',al)
def logo(x,y,c=white,al=1,t=5):
 draw(t,lambda d:[d.polygon([(x-54,y+32),(x-14,y-35),(x+26,y+32)],fill=c),d.polygon([(x-4,y+32),(x+26,y-16),(x+56,y+32)],fill=gold if c==red else c)],'山峰图标',al)
def flower(x,y,c=gold,r=50,al=1):
 a=layer();d=D.Draw(a)
 for i in range(8):
  u=x+math.sin(i*math.pi/4)*r*.65;v=y+math.cos(i*math.pi/4)*r*.65;d.ellipse((u-r*.36,v-r*.36,u+r*.36,v+r*.36),c)
 d.ellipse((x-r*.25,y-r*.25,x+r*.25,y+r*.25),red);place(a,9,'花饰',al)
def window(b,n,ang=0,shape=0):
 global win
 x,y,u,v=b;w=u-x;h=v-y;q=O.fit(src(n),(w,h)).convert('RGBA');m=I.new('L',(w,h),255 if not shape else 0);d=D.Draw(m)
 if shape==1:d.rounded_rectangle((0,0,w-1,h-1),85,255)
 if shape==2:d.ellipse((0,0,w-1,h-1),255)
 if shape==3:d.polygon([(i,random.randint(0,40)) for i in range(0,w,10)]+[(w-1,h-1)]+[(i,h-1-random.randint(0,45)) for i in range(w-1,-1,-10)],255)
 q.putalpha(m);q=q.rotate(ang,expand=True,resample=2);a=layer();a.paste(q,((x+u-q.width)//2,(y+v-q.height)//2))
 if ang or code=='F06' and k==2:
  sh=layer();sh.paste('#161616',(0,0,W,H),a.getchannel(3));sh=sh.filter(Fil.GaussianBlur(14));im.paste(sh,(6,14),sh)
 place(a,1,'窗口 角度%d° %s'%(ang,['矩形','圆角','椭圆','撕纸'][shape]),rel='Window');win|=np.array(a.getchannel(3))>0
def manual(i,wh,boxes):
 global im,W,H
 im=src(i if isinstance(i,str) else 'local%d.jpg'%i);im.thumbnail((2000,2000));W,H=im.size
 for t,x,y,u,v in boxes:
  add(t,(x*W/wh[0],y*H/wh[1],u*W/wh[0],v*H/wh[1]),'Window' if t==1 else 'Frame' if any(j[0]==2 for j in boxes) else 'Overlay')
real={
'B01L':(3,(300,434),[(1,0,0,300,400),(2,0,400,300,434),(4,12,411,56,423),(3,57,411,129,423),(4,261,406,287,413),(3,222,414,288,428)]),
'B01M':(6,(300,400),[(1,0,0,300,400),(4,73,359,116,369),(3,116,359,184,369),(4,190,359,227,369),(3,117,371,184,379)]),
'B01H':(2,(300,400),[(1,0,0,300,400),(7,13,377,28,393),(4,31,380,68,390),(3,69,380,128,390),(4,134,380,169,390)]),
'B07L':(1,(300,400),[(1,0,0,300,400),(3,12,378,127,389)]),
'F01L':(7,(300,339),[(1,0,0,300,300),(2,0,300,300,339),(4,7,309,36,319),(3,37,309,67,319),(3,6,322,88,330),(6,121,304,178,338),(3,230,309,294,330)]),
'F01M':(8,(300,265),[(1,115,11,289,242),(2,0,0,300,265),(9,0,48,111,229),(5,50,113,65,131),(3,38,138,79,161),(3,155,249,245,257)])}
real['H06H']=('messi5.jpg',(548,342),[(1,0,0,548,342),(5,440,300,482,338),(4,481,306,538,317),(3,481,317,539,325)])
bg='local0.jpg local13.jpg butterfly.jpg home.jpg fruits.jpg building.jpg aloeL.jpg baboon.jpg chicky_512.png rubberwhale1.png stuff.jpg graf1.png'.split()
neg='local13.jpg home.jpg easy_french.jpg box.png basketball1.png ela_modified.jpg easy_chinese.jpg easy_korean.png easy_japanese.jpg sudoku.png graf1.png graf1.png building.jpg china.jpg left01.jpg easy_thai.jpg box_in_scene.png messi5.jpg'.split()
pal=['#f3ac64','#cd5654','#42374a','#20878a','#75bca7','#ffdf95']
records=[]
random.seed(42);np.random.seed(42)
for line in (R/'计划.txt').read_text(encoding='utf-8-sig').splitlines():
 code,name,*cases=line.split();g=code[0];j=int(code[1:])
 for k,level in enumerate('LMH'):
  key=code+level;items=[];sources=[];note='';kind='合成示意';W,H=1080,900;win=np.zeros((H,W),bool);ink=white
  photo=bg[(len(records)*5+j)%len(bg)]
  if key in real:manual(*real[key]);kind='原成片人工框'
  elif g=='H':
   photo=neg[(j-1)*3+k];im=src(photo);W,H=im.size;win=np.ones((H,W),bool);kind='负样本人工判读';note='忽略实物与环境中的文字、图形及边框'
   if j==4 and k==2 or j==6:
    kind='合成示意';add(1,(0,0,W,H),'Window');text('2026.06.18' if key=='H06L' else 'M. Taylor',W*.55,H*.86,max(12,W//10),3 if key=='H06L' else 6,white,sig if key!='H06L' else 'msyh')
  else:
   if code in ['C07','G05'] and (k==2 or g=='G'):photo='basketball1.png'
   if key in ['D03H','G02H','F07H']:photo='local0.jpg'
   if key=='A01H':photo='home.jpg'
   im=I.new('RGB',(W,H),white);b=(0,0,W,H);base=white;ang=shape=0
   if g=='A':
    b=(48,48,1032,852)
    if j==1:
     if k==1:base=black;b=(35,70,1045,760)
     if k==2:base=O.fit(src(photo),(W,H)).getpixel((540,20))
    if j==2:b=[(30,30,1050,680),(180,40,1040,800),(50,110,790,850)][k]
    if j==5:b=(140,95,940,700);ang=[0,-6,8][k]
    if j==6:base='#131416';b=(82,18,998,882)
    if j==7:shape=k+1;base='#e9d6ac'
   if g=='B' and (k<2 or j==2) or key in ('C01L','D01L','D03L') or g=='E' and j<4 and (k<2 or j==3):
    b=(0,0,W,718);base=black if key=='B02M' else white;ink=white if base==black else black
   if g=='F' and (j in [1,6] or key in ['F03L','F05H']):
    b=(75,60,1005,780);base=red if j==1 else '#114b3d' if j==3 else '#f8ead2'
   im.paste(base,(0,0,W,H))
   if code in ('A03','A04','F06'):
    Y,X=np.mgrid[:H,:W];a=X/W;v=Y/H;u=np.array([ImageColor.getrgb(c) for c in pal])
    if code=='A03':
     ar=u[0]+(u[3]-u[0])*a[:,:,None] if not k else np.stack([np.interp(a+v*.18,np.linspace(0,1.18,6),t) for t in u.T],2) if k==1 else np.array(O.fit(src(photo),(W,H)).filter(Fil.GaussianBlur(32)))
    if code=='A04':ar=u[((X//90) if not k else (X//137+Y//95) if k==1 else (X/55+3*np.sin(Y/45)+np.cos(X/58)*3)).astype(int)%6]
    if code=='F06':ar=np.array([[241,229,202],[160,96,54],[170,135,96]][k])+ (np.random.normal(0,8,a.shape)+(0 if not k else 19*np.sin(Y*.28+np.sin(X/73)+v*5))+(90*a-45*v if k==2 else 0))[:,:,None]
    im=I.fromarray(np.clip(ar,0,255).astype('uint8'))
   if b!=(0,0,W,H) or code=='A08':add(2,(0,718,W,H) if b[1]==0 and b[3]==718 else (0,0,W,H),'Frame','排除窗口')
   if code=='A08':
    for n,bb in enumerate([[(22,22,530,878),(550,22,1058,878)],[(20,20,620,880),(640,20,1060,440),(640,460,1060,880)],[(85,95,700,750),(475,230,982,805)]][k]):window(bb,bg[n+1],[-9,12][n] if k==2 else 0,1 if k==2 else 0)
   else:
    if key=='A05H':window((160,115,940,765),'local13.jpg',-8)
    window(b,photo,ang,shape)
   if code=='A02' and k==2:flower(920,160,red,87);text('BLOOM',923,560,51,3,black,ang=90)
   if key=='A05H':rect((390,35,690,105),gold,9,.74)
   if code=='A06':
    for x in [17,1014]:
     draw(7,lambda d:[d.rounded_rectangle((x,y,x+46,y+32),6,'#ededdd') for y in range(20,880,61)],'连续齿孔')
    if k:text('PORTRA 400   ▸   28   2026.05.06',73,452,15,3,gold,ang=90)
    if k==2:
     draw(10,lambda d:d.ellipse((-220,-120,244,690),'#ff5918'),'漏光',.66,68)
     draw(10,lambda d:[d.point((random.randrange(W),random.randrange(H)),white) for _ in range(13000)],'颗粒',.32)
     draw(9,lambda d:d.polygon([(998,0),(998,900)]+[(random.randint(964,1010),y) for y in range(900,0,-9)],black),'破损')
   if g=='B':
    y=810
    if j<=5:
     brand=['','','Xiaomi  14 Ultra','vivo  X100 Pro','OPPO Find X7','NIKON'][j];partner=['','','Leica','ZEISS','HASSELBLAD','NIKKOR'][j];al=.55 if key=='B03H' else 1
     text(brand,243,y,42,4,ink,'msyhbd',alpha=al)
     if j!=5 or k:
      if k:rect((452,y-29,454,y+30),ink)
      if j in [2,3]:rect((478,y-33,607,y+33),red if j==2 else '#1556be',5,al)
      text(partner,544 if j in [2,3] else 584,y,30 if j!=4 else 23,4,white if j in [2,3] else ink,sig if j==2 else 'msyhbd',alpha=al)
      text('50 mm   f/1.8   1/250 s',860,y-18*k,25,alpha=al)
      if k:text('ISO 100   ·   2026.05.06',860,y+28,21,alpha=al)
      if k==2:
       if j==2:flower(62,720,red)
       else:text('NIKON × NIKKOR' if j==5 else 'RAW    24 MP',200,70,24,4 if j==5 else 3,alpha=al)
     note='品牌排版模拟，未使用厂商模板'
    else:
     text('35mm   F2.8    1/125s   ISO 100' if j==6 else '18:45   杭州 · 西湖',402,y-23,36)
     if k:text('2026.06.18   THURSDAY',316,y+35,26)
     if k==2:text('30°15′N  120°08′E' if j==7 else 'RAW   4:3',810,92,30);ring(995,91,24,gold)
   if g=='C':
    if j==1:text('AFTER THE RAIN',540,808,[46,41,18][k],alpha=.24 if k==2 else 1)
    if j==2:
     text('山海之间',290,692,35+18*k,3,white,'msyhbd' if k else 'msyh');text('LAND AND SEA',290,781,35-k*6)
     if k==2:text('VOL. 27',902,90,43)
    if j==3:text(['SUMMER 2026','夏日 / SUMMER','Été · 夏の日 × 24°C  |  Ω'][k],540,790,46)
    if j==4:
     text('DAYLIGHT',263,535,60,ang=[9,90,43][k])
     if k==2:text('NIGHT',850,320,51,ang=-54)
    if j==5:
     if k<2:text(['MOTION','M   O   T   I   O   N'][k],540,448,69)
     else:
      for n,ch in enumerate('MOTION'):a=(n-2.5)*.4;text(ch,540+300*math.sin(a),520-300*math.cos(a),72,ang=-math.degrees(a))
    if j==6:text('GOLDEN',540,555,146,fx=['','edge','glow'][k])
    if j==7:
     text('FOCUS',540,214,235,3,white,'msyhbd',occ=k==2)
     if k:text('THE DAILY EDIT',290,680,46);text('ISSUE 08   /   JUNE 2026',290,746,25)
   if g=='D':
    if j==1:logo(540,804,[black,red,im.getpixel((540,804))][k],.42 if k==2 else 1)
    if j==2:
     text('Aurora',545,728,93,4,white,sig if k==2 else 'msyhbd',-14 if k==2 else 0)
     if k:logo(310,730,red)
    if j==3:text('M. Walker',540,803,111,6,ink,sig,alpha=.6 if k==2 else 1)
    if j in (4,5):text(('江南' if j==4 else '春' if not k else '山河入梦'),540,690,154,6,white,kai if k else 'simkai',k*6,.61 if k==2 else 1,'dry' if k==2 and j==4 else 'glow' if k==2 else '')
    if j==6:
     if not k:rect((740,570,950,780),red,5)
     else:ring(845,675,119,red,5,.68,15);ring(845,675,99,gold,7,.65)
     text('山印',845,675,78,6,white,kai,fx='dry' if k==2 else '')
    if j==7:
     text('Sky Lee',540,680,104,6,white,sig,alpha=.61 if k==2 else 1);text('PHOTOGRAPHY    /    2026',540,785-k*28,26)
     if k:logo(242+105*(k-1),670,red,.73)
   if g=='E':
    if j==1:
     for y in ([764,851] if k==1 else [803]):
      for x,c in zip(range(160,1030,150),pal):draw(8,lambda d:d.ellipse((x-32,y-32,x+32,y+32),im.getpixel((x,y)) if k==2 else c) if k!=1 else d.rectangle((x-54,y-25,x+54,y+25),c),'色卡')
    if j==2:
     if k==2:draw(8,lambda d:[d.line((x,734,x,885),(x//5,110,220-x//6)) for x in range(1080)],'渐变',.73)
     for i,c in enumerate(pal[:4]):
      x=140+i*264;rect((x-94,744,x+94,782),c,8);text(c.upper(),x,811,29)
      if k:text('RGB '+' '.join(map(str,ImageColor.getrgb(c))),x,856,20)
    if j==3:
     edges=[0,180,360,540,720,900,1080] if k==0 else [0,91,288,390,710,1000,1080]
     for i,(x,u) in enumerate(zip(edges,edges[1:])):
      if k==2 and i%2:window((x,718,u,900),bg[i])
      else:rect((x,718,u-1,899),pal[i],8)
    if j==4:
     for i in range([1,3,8][k]):ring(406+i*49,450,185+i*16,pal[i%6],7,.5 if k==2 else 1,9)
     if k:rect((70,450,1010,453),white)
    if j==5:
     draw(7,lambda d:[d.line(b,white,4) for b in [(499,450,581,450),(540,409,540,491)]],'中心十字')
     if k:draw(7,lambda d:[d.rectangle((360,310,720,590),outline=gold,width=4)]+[d.line((x,730,x,751),white,3) for x in range(240,850,20)],'测距')
     if k==2:draw(7,lambda d:d.rectangle((34,34,1046,866),outline=white,width=4),'取景框');text('REC   00:32',191,96,38,3,red);text('F2.0    ISO 200',850,808)
    if j==6:
     for i in range(3 if k==2 else 1):
      x=240+i*300;ring(x,690,115)
      if k==2:draw(7,lambda d:[d.arc((x-100,590,x+100,790),n,n+2,gold,13) for n in range(0,360,10)],'刻度')
      if k:text(['F 2.8','ISO 64','1/500'][i],x,690)
      else:ring(x,690,50,gold,5,1,23)
   if g=='F':
    if j==1:flower(109,686,gold,106);flower(969,95,red,78);text('新春如意',545,827,77,6,gold,kai);text('福',963,95,74,6,gold,kai)
    if j==2:
     text('立春',727,666,131,6,white,kai,fx='dry' if k==2 else '');text('02 / 04',740,788)
     if k:
      for i in range(5):flower(115+i*62,600+int(math.sin(i)*65),gold,47,.56 if k==2 else 1)
     if k==2:draw(10,lambda d:d.ellipse((-50,565,1050,853),black),'墨色',.4,54)
    if j==3:
     text('Merry Christmas',533,821,68,6,gold,sig)
     if k:
      draw(9,lambda d:[d.polygon([(128,y),(45,y+136),(211,y+136)],'#23874b') for y in [460,530,600]],'松树')
      draw(10,lambda d:[d.ellipse((x,y,x+8,y+8),white) for x,y in [(random.randrange(W),random.randrange(H)) for _ in range(45*k)]],'飘雪')
      if k==2:draw(10,lambda d:[d.ellipse((x,y,x+58,y+58),gold) for x,y in [(random.randrange(W),random.randrange(H)) for _ in range(25)]],'光斑',.64,12)
    if j==4:
     text('PARIS   /   06.18',460,740,59)
     if k:logo(830,729,red);ring(830,729,85)
     if k==2:draw(9,lambda d:d.line([(80,80),(234,198),(712,440),(830,670)],gold,7),'路线');ring(171,172,124,red,5,1,11);text('POST',171,172,64,6,red,sig,-25)
    if j==5:
     flower(160,160,gold,113)
     if k:rect((113,223,503,287),gold,9,.64);text('Sunday',326,260,80,6,black,sig,9)
     if k==2:flower(930,702,red,142);flower(796,780,gold,95)
    if j==7:
     for i in range([1,3,4][k]):
      x,y=[(136,730),(926,128),(946,757),(542,451)][i];logo(x,y,red,1,9);flower(x-37,y-72,gold,34)
   if g=='G':
    if j==1:text('© STUDIO   2026',540,615,92,alpha=[.78,.42,.085][k])
    if j==2:text('LUMINA',540,625,177,6,white,'msyhbd',fx='fade')
    if j==3:
     text('Sunset',542,566,169,6,white,sig,fx='glow')
     if k:draw(10,lambda d:d.ellipse((151,403,970,602),gold),'光晕',.47,75)
     if k==2:draw(10,lambda d:[d.ellipse((i,i*.7,i+137,i*.7+137),red if i<310 else gold) for i in range(-100,1090,198)],'光斑',.49,29)
    if j==4:
     if not k:logo(150,155);logo(920,782)
     else:
      for x in range(96,W,294 if k==1 else 181):
       for y in range(77,H,202 if k==1 else 126):text('© LENS',x,y,41 if k==1 else 29,4,white,'msyhbd',28,.38 if k==1 else .12)
    if j==5:
     text('FIELD',723,247,179,3,gold,'msyhbd',occ=1)
     if k:text('PLAY',769,512,193,3,white,'msyhbd',occ=1)
     if k==2:logo(824,501,red);text('No. 23',827,574,65,6,white,sig)
     note='人工近似人物遮挡，非真实深度'
    if j==6:
     logo(152,163);text('© STUDIO',851,771,51)
     if k:text('Michael',469+250*(k-1),750,111,6,gold,sig,8,.77);text('2026.06',867,130)
     if k==2:ring(805,735,135,red,5,.5,12)
  if key=='F01M':note='左侧节庆纹样按组合框标记'
  if key=='H06H':note='右下角媒体标识为正例，球衣广告和球徽为干扰'
  if key=='H02M':note='服装印花替代服装商标'
  if key=='H04L':note='纸面印刷数字替代手写签名'
  if key=='H05M':note='建筑外沿与窗框'
  if key=='C07H':note='模拟遮挡'
  rec=dict(id=key,scene=name,difficulty='低中高'[k],case=cases[k],source_type=kind,sources=sources,note=note,width=W,height=H,regions=items)
  records.append(rec);out=im.copy();d=D.Draw(out);ft=font(max(12,round(max(W,H)/ 60)))
  for a in items:
   x,y,u,v=a['bbox_xyxy'];t=int(a['category'][1:]);color=colors[t-1];d.rectangle((x,y,u-1,v-1),outline=color,width=max(2,W//380))
   s=str(a['id'])+' '+a['category'];tw=int(ft.getlength(s))+6;th=ft.size+6;x=min(x,W-tw);y=y-th if y>=th else min(H-th,y+2)
   if len(items)<24 and (u-x>tw or t<=2) and (v-y>th or t<=2):d.rectangle((x,y,x+tw,y+th),color);d.text((x+2,y+1),s,white,font=ft)
  for sub,pic in [('images',im),('marked',out)]:
   if sub=='marked':
    banner=I.new('RGB',(W,H+ft.size+14),black);banner.paste(pic,(0,ft.size+14));D.Draw(banner).text((4,2),key+'   GT 示意 · 非模型输出   '+('无水印' if not items else kind),font=ft,fill=white);pic=banner
   pic.save(R/sub/(key+'.jpg'),quality=96,subsampling=0)
  im.thumbnail((390,270));im.save(R/'thumb'/(key+'.jpg'),quality=88)
  (R/'labels'/(key+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8')
(R/'data.json').write_text(json.dumps(records,ensure_ascii=False),encoding='utf8')

