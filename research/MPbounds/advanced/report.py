import csv,base64
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
rows={(x['case'],x['method']):x for x in csv.DictReader(open('scores.csv'))}
p=Path('../out');r=Path('runs')
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def card(k,bg):
 real=k in ('vivo','lion')
 names=[('参考成片',p/(k+'-input.png'),''),('三值提示图' if real else '真值',p/(k+('-trim.png' if real else '-truth-'+bg+'.png')),''),('ViTMatte ×2',p/(k+'-hi-'+bg+'.png'),'hi')]
 for m,l in [('dm1-42','DiffMatte ×1'),('dm2-42','DiffMatte ×2'),('free2-42','×2 去掉硬前景')]:
  names.append((l,r/(k+'-'+m+'-'+bg+'.png'),m))
 out=Image.new('RGB',(1200,680),'#edf0f4');d=ImageDraw.Draw(out)
 d.text((14,6),k+'   /   '+('黑底' if bg=='dark' else '白底')+('    真实裁片 · 无真值' if real else '    合成对照 · 数值为四底最差 MAE 和 P95'),font=font(21),fill='#172637')
 for j,(l,f,m) in enumerate(names):
  x=12+j%3*398;y=46+j//3*316
  a=Image.open(f).convert('RGB');a.thumbnail((384,256))
  out.paste(a,(x+(384-a.width)//2,y+(256-a.height)//2))
  if m and not real:
   z=rows[k,m];l+='   %.1f / %.1f'%(float(z['mae']),float(z['p95']))
  d.text((x,y+264),l,font=font(18),fill='#172637')
 out.save(r/(k+'-'+bg+'.png'))
 return '<img src="data:image/png;base64,'+base64.b64encode((r/(k+'-'+bg+'.png')).read_bytes()).decode()+'">'
html="""<!doctype html><meta charset=utf-8><title>MarkPicker | DiffMatte</title><style>body{margin:auto;max-width:1200px;font:18px/1.65 Microsoft YaHei;color:#172637}img{width:100%;display:block;margin:16px auto}body:not(.both) img:nth-child(2){display:none}body.white img:first-child{display:none}body.white img:nth-child(2){display:block}nav{position:sticky;top:0;background:white;padding:12px}button{padding:8px 22px;margin-right:12px}@media print{nav{display:none}section{break-after:page}body img{display:block!important;width:94%}}</style>
<h1>换底后，签名和图案还能保留多少？</h1>
<p>12 张 JPEG 合成成片及 2 张真实裁片。ink 为不透明手写体，soft 为 55% 手写体，historical 为 55% 历史签名，bird 为渐变透明图案。三种背景分别为草丛、绿叶和天空。</p>
<p>合成样本用真值轮廓生成三值提示，真实样本有人为提示。×2 先放大再推理并缩回。最后一列取消强制不透明点，仍保留背景提示。均用 PyMatting 估前景色。分数只覆盖真值透明度大于 3% 的区域，漏出面积另见 CSV。</p>
<p>黑、白、品红、绿四底分别求逐像素 RGB 平均绝对误差，再对区域均值和第 95 百分位各取最差值。内部诊断线为 8 和 20，越小越好。真实裁片不打分。</p>
<nav><button onclick="document.body.className=''">黑底</button><button onclick="document.body.className='white'">白底</button><button onclick="document.body.className='both'">同时看</button>点击图像可切换底色</nav>"""
for k in ['grasshistorical','leafbird','lion','vivo']+sorted(set(k for k,m in rows)-{'grasshistorical','leafbird'}):
 html+='<section onclick="document.body.classList.toggle(\'white\')">'+card(k,'dark')+card(k,'white')+'</section>'
Path('DiffMatte.html').write_text(html,encoding='utf8')
