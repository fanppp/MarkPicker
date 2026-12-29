exec(open('whole.py',encoding='utf-8-sig').read().split('data={}')[0])
data=read(out/'data.json')
target=Image.open(base/'moving/0.jpg').convert('RGB')
def rerender(k,z,method):
 o=out/k;frm=method=='geo';layer=Image.open(o/(method+'.png'));w,h=layer.size
 box=z['geom']['photo'] if frm else [0,0,w,h]
 x,y,r,b=box
 if not layer.getbbox():return None
 # target is shown in full. Same margins as source; frame strip is scaled, not redrawn.
 height=round((r-x)*target.height/target.width)
 size=(w,h+height-(b-y));full=Image.new('RGB',size);full.paste(target.resize((r-x,height),Image.Resampling.LANCZOS),(x,y))
 if frm:
  for s,t in [((0,0,w,y),(0,0,w,y)),((0,b,w,h),(0,y+height,w,size[1])),((0,y,x,b),(0,y,x,y+height)),((r,y,w,b),(r,y,w,y+height))]:
   sw,sh=s[2]-s[0],s[3]-s[1]
   if min(sw,sh)<1:continue
   full.paste(layer.crop(s).convert('RGB').resize((t[2]-t[0],t[3]-t[1])),t)
 else:
  patch=layer.resize(size,Image.Resampling.LANCZOS)
  full.paste(patch,mask=patch.getchannel('A'))
 jpg(full,o/'uncropped.jpg')
 return {'size':list(size),'scale_y':height/(b-y),'crop_retained':round(min(target.width/target.height/((r-x)/(b-y)),((r-x)/(b-y))/(target.width/target.height)),4)}
def change(o,method,candidate):
 z=data[candidate]
 layer=Image.open(o/(method+'.png'));w,h=layer.size
 x,y,r,b=z['geom']['photo'];raw=read(Path('L3')/candidate/'v5-template.json')
 for q in sorted(raw['fields_1920'],key=lambda q:(q['box'][1],q['box'][0])):
  if not re.search('[0-9]',q['text']):continue
  X,Y,W,H=q['box'];R=X+W;B=Y+H
  if not (R<=x or X>=r or B<=y or Y>=b):continue
  im=Image.open(o/(method+'-out.jpg')).convert('RGB')
  mask=np.zeros((h,w),'uint8');mask[Y:B,X:R]=255
  im=Image.fromarray(cv.inpaint(np.array(im),mask,4,cv.INPAINT_TELEA))
  label='LUMEN 2026';font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',max(24,H*2));bb=font.getbbox(label)
  g=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]));ImageDraw.Draw(g).text((-bb[0],-bb[1]),label,font=font,fill=255);g.thumbnail((W,H),Image.Resampling.LANCZOS)
  im.paste(tuple(q['color']),(X,Y+(H-g.height)//2,X+g.width,Y+(H-g.height)//2+g.height),g)
  jpg(im,o/(method+'-edit.jpg'));return q
for k,z in data.items():
 o=out/k;frame=z['geom']['has_layer']
 z['geoedit']=change(o,'geo',k) if frame else None
 z['hybrid']='geo' if frame else 'vis'
 z['aspect']=rerender(k,z,z['hybrid'])
 if z['match'] and data[z['match']['source']]['geom']['has_layer']:
  z['retedit']=change(o,'ret',z['match']['source'])
 dump(o/'result.json',z)
 print(k,z['hybrid'],z['geoedit'] and z['geoedit']['text'],z['aspect'],flush=True)
dump(out/'final.json',data)
