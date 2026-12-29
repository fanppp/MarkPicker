exec(open('fonts.py',encoding='utf8').read().split('rows=[]')[0])
a=mask(cases[0][3]);b=mask(cases[0][4])
def glyphs(path,edges):
 x=1-c.imread(path,0).astype('f')/255;x=x/np.percentile(x,99.4)
 return [tight(x[:,l:r]) for l,r in zip(edges,edges[1:])]
src=glyphs('HWinput.png',[4,46,75,104,132,155,178,210,232,261,292])
gt=glyphs('HWtarget.png',[5,45,75,86,116,153])
def paste(arr):
 p=np.zeros((52,32*len(arr)),np.float32)
 for j,x in enumerate(arr):
  w,h=x.shape[1],x.shape[0];p[26-h//2:26-h//2+h,j*32+16-w//2:j*32+16-w//2+w]=x
 return p
def ras(f,ch):
 b=Image.new('L',(152,170));ImageDraw.Draw(b).text((15,9),ch,font=f,fill=255)
 return tight(np.asarray(b).astype('f')/255)
R=[]
def fit(file):
 font=ImageFont.truetype(str(file),96)
 m={ch:ras(font,ch) for ch in '20615/94:'}
 def norm(text,pics):return [resize(m[ch],x.shape[1],x.shape[0]) for ch,x in zip(text,pics)]
 tr=norm('2026/12/25',src)
 best=(-1,)
 for d in [-.5,-.25,0,.25,.5,.75]:
  pred=[edit(x,d,0) for x in tr]
  val=np.mean([iou(x,y) for x,y in zip(pred,src)])
  if val>best[0]:best=val,d,pred
 v,d,trained=best
 y=[edit(x,d,0) for x in norm('09:44',gt)]
 scores=[round(iou(x,t),4) for x,t in zip(y,gt)]
 return [round(v,5),file.name,' '.join(font.getname()),d,*scores],trained,y
for p in fonts:
 try:R.append(fit(p))
 except Exception:pass
R.sort(key=lambda z:-z[0][0])
print(len(R))
save('digref',paste(src));save('diggt',paste(gt))
for j,(r,x,y) in enumerate(R):
 if j<3 or r[1] in ('Harmony44.ttf','Harmony42.ttf','RopaSans-Regular.ttf','tahoma.ttf','OPPOSans.ttf'):
  print(j,r)
  tag='dig'+str(j) if j<3 else 'dig'+Path(r[1]).stem
  save(tag+'src',paste(x));save(tag+'dst',paste(y))
with open('out/digits.csv','w',newline='',encoding='utf-8-sig') as h:
 z=csv.writer(h);z.writerow(['source_mean_iou','file','family','weight','0','9',':','4','4_repeat']);z.writerows(v[0] for v in R)
