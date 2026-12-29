exec(open('fonts.py',encoding='utf8').read().split('rows=[]')[0])
def fields(num):
 t=[[0,43,76,115,167],[0,45,79,117,167],[0,45,79,111,167],[0,45,79,116,167]][num-1]
 return [mask(image('op'+str(num),(435+x,50,435+y,73))) for x,y in zip(t,t[1:])]
def concat(li):
 return np.concatenate([np.pad(a,((1,16-a.shape[0]),(1,5))) for a in li],axis=1)
def render(font,txt):
 im=Image.new('L',(800,138));ImageDraw.Draw(im).text((21,10),txt,font=font,fill=255)
 return tight(np.asarray(im).astype('f')/255)
gt=fields(1)
texts=['65mm f/4.5 1/164 ISO400','65mm f/4.5 1/100 ISO752','72mm f/2.6 1/89 ISO1166','72mm f/2.6 1/201 ISO134']
results=[]
for p in fonts:
 try:
  font=ImageFont.truetype(str(p),84)
  m=[render(font,t) for t in texts[0].split()]
  scaled=[resize(g,q.shape[1],q.shape[0]) for g,q in zip(m,gt)]
  def calc(d,s):
   r=[edit(g,d,s) for g in scaled]
   return np.mean([iou(x,y) for x,y in zip(r,gt)]),d,s
  score,d,s=max(calc(d,s) for d in [-.2,0,.22,.44] for s in [0,.55])
  results.append((score,p,d,s))
 except Exception:pass
results.sort(reverse=True)
print(len(results))
log=[]
for idx,(score,p,d,s) in enumerate(results):
 if idx>2 and p.stem not in ('OPPOSans','ComicNeue-Bold'):continue
 font=ImageFont.truetype(str(p),84)
 m=[render(font,t) for t in texts[0].split()]
 for j,txt in enumerate(texts,1):
  truth=fields(j)
  preds=[]
  for g,q,t in zip(m,gt,txt.split()):
   a=render(font,t);preds.append(edit(resize(a,round(q.shape[1]*a.shape[1]/g.shape[1]),round(q.shape[0]*a.shape[0]/g.shape[0])),d,s))
  key='field'+str(j)
  save(key+'gt',concat(truth));save(key+str(idx),concat(preds))
  if p.stem=='OPPOSans':save(key+'oppo',concat(preds))
  vals=[compare(x,y) for x,y in zip(truth,preds)]
  log.append([j,p.name,*vals,round(np.mean(vals),4)])
  print(log[-1])
with open(out/'field.csv','w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h);w.writerow(['sample','font','focal','aperture','shutter','ISO','mean']);w.writerows(log)
