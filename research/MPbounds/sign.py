from pathlib import Path
import fitz
s=Path('matte.py').read_text()
exec(s[:s.index('s=Image.new')])
doc=fitz.open('historic.svg')
pix=doc[0].get_pixmap(matrix=fitz.Matrix(3,3),alpha=True)
m=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,4)[:,:,3]
xx,yy,w,h=cv.boundingRect(m);m=m[yy:yy+h,xx:xx+w]
r=min(348/w,192/h);w,h=round(w*r),round(h*r)
mask=np.zeros((H,W));mask[(H-h)//2:(H-h)//2+h,(W-w)//2:(W-w)//2+w]=cv.resize(m,(w,h),interpolation=cv.INTER_AREA)/255
print(w,h,mask.mean())
exec(Path('hi.py').read_text().split("'''")[1].split("def cf")[0])
for name,b in [('leaf',plant[340:596,224:608]),('grass',reed[938:1194,128:512]),('sky',reed[5:261,5:389])]:
 a=mask*.55;f=np.ones_like(b)
 i=jpeg(mix(f,a,b),90);t=trim(a);t[(mask>.9)&(np.indices(a.shape)[1]%8==0)&(np.indices(a.shape)[0]%4==0)]=1
 k=name+'historical'
 process(k,i,t,a,f)
 A,F=hi(i,t)
 np.savez_compressed('out/'+k+'-hi',a=A.astype('f'),f=F.astype('f'))
 for nm,v in [('dark',0.),('white',1.),('pink',np.array([1,0,1])),('lake',cv.resize(lake,(W,H)))]:save(k+'-hi-'+nm,mix(F,A,v))
with open('out/sign.csv','w',newline='') as h:
 w=csv.writer(h);w.writerow(['case','method','alpha_mae','worst_rgb_mae','worst_rgb_p95','outside_alpha']);w.writerows(rows)


