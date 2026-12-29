from pathlib import Path
p=Path('fonts.py')
s=p.read_text(encoding='utf-8-sig').replace("list(Path('.').glob('Harmony*.ttf'))","[q for q in Path('.').glob('Harmony*.ttf') if 25<int(q.stem[7:])<50]")
s=s.replace("  tags=[]","  tags=[]").replace(" for rank,(v,p,", " plain=next(row[1] for row in matches if not row[1].stem.startswith(('Harmony','OPPO')) )\n for rank,(v,p,")
s=s.replace("  if rank<3:","  if p==plain:tags+=['plain']\n  if rank<3:").replace("  if tags:print(rec,flush=True)","  if rank==0:print(rec,flush=True)")
s=s.replace("  for tag in tags:\n   save", """  for tag in tags:
   if k=='OP':
    for id,txt in [('2','65mm f/4.5 1/100 ISO752'),('4','72mm f/2.6 1/201 ISO134')]:
     m=draw(p,src,sp);n=draw(p,txt,sp)
     alt=edit(resize(n,round(n.shape[1]*w/m.shape[1]),round(n.shape[0]*h/m.shape[0])),d,s)
     save('OPalt'+id+tag,alt)
     save('OPalt'+id+'gt',mask(image('op'+id,(437,50,602,73))))
   save""")
p.write_text(s,encoding='utf8')
