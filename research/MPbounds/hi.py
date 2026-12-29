from pathlib import Path
s=Path('matte.py').read_text()
s=s.replace('def cf(i,t):','''def hi(i,t):
 h,w=t.shape
 a,_=estimate(cv.resize(i,(w*2,h*2),interpolation=cv.INTER_CUBIC).clip(0,1),cv.resize(t,(w*2,h*2),interpolation=cv.INTER_NEAREST))
 a=cv.resize(a,(w,h),interpolation=cv.INTER_AREA)
 return a,pm.estimate_foreground_ml(i,a)
def cf(i,t):''').replace("['truth','white','cf','vit','loose','local']","['hi']").replace("else ['white','cf','vit']","else ['hi']").replace("{'local':local","{'hi':hi,'local':local").replace("out/metrics.csv","out/hi.csv")
exec(s)
