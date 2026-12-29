from pathlib import Path
s=Path('mp_steps.py').read_text('utf-8-sig')
s=s[:s.index("(r/'flow.js')")]
s=s.replace('for x in data:',"""dst=r/'trace';dst.mkdir(exist_ok=True)
trace={}
def emit(b,alpha,stage,method,smooth=None,dif=None):
 l,t,u,v=b['bbox_xyxy'];patch=ref[t:v,l:u]
 prefix=str(dst/f"{i}_{b['id']}")
 m=np.rint(alpha*255).astype('uint8')
 cv.imwrite(prefix+'_m.png',m)
 rgba=cv.cvtColor(patch,cv.COLOR_BGR2BGRA);rgba[:,:,3]=m;rgba[m==0]=0
 cv.imwrite(prefix+'_a.png',rgba)
 if smooth is not None:
  cv.imwrite(prefix+'_b.jpg',np.rint(smooth).astype('uint8'))
  cv.imwrite(prefix+'_d.png',np.rint(dif).astype('uint8'))
 trace[i].append([b['id'],stage,method,int(np.count_nonzero(alpha))])
for x in data:""").replace('if not a:',"trace[i]=[]\n if not a:").replace("cv.imwrite(str(out/p),im,[cv.IMWRITE_WEBP_QUALITY,94]);","assert (out/p).exists();")
s=s.replace(' used=np.zeros_like(win)',"""  for b in a:
   if b['relation']=='Frame':
    l,t,u,v=b['bbox_xyxy'];emit(b,1-win[t:v,l:u],len(steps),'frame' if b['category']=='T02' else 'inside')
 used=np.zeros_like(win)""").replace('   count+=',"""   if b['category']=='T08':emit(b,alpha[:,:,0],len(steps)+1,'block')
   else:emit(b,alpha[:,:,0],len(steps)+1,'contrast',smooth,dif)
   count+=""")
exec(s)
assert flow==json.loads((r/'flow.js').read_text('utf8').split('=',1)[1])
print(sum(len(v) for v in trace.values()))
for x in data:
 if len(trace[x['id']])!=sum(b['category']!='T01' for b in x['regions']):print(x['id'])
(r/'trace.js').write_text('const traces='+json.dumps(trace),encoding='utf8')
