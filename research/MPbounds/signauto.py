from pathlib import Path
s=Path('sign.py').read_text()
exec(s[:s.index("exec(Path('hi.py')")])
opt.enable_cpu_mem_arena=False;opt.enable_mem_pattern=False
net=ort.InferenceSession('bir512.onnx',opt,providers=['CPUExecutionProvider'])
exec(Path('bir512.py').read_text().split("'''")[1].split('def cf')[0])
for k in ('leafhistorical','grasshistorical','skyhistorical'):
 i=load('out/'+k+'-input.png')
 A,F=auto(i,mask)
 np.savez_compressed('out/'+k+'-auto',a=A.astype('f'),f=F.astype('f'))
 for nm,v in [('dark',0.),('white',1.),('pink',np.array([1,0,1])),('lake',cv.resize(lake,(W,H)))]:save(k+'-auto-'+nm,mix(F,A,v))


