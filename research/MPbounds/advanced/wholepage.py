from pathlib import Path
import json,csv,html
from PIL import Image
p=Path('Whole')
read=lambda f:json.loads(f.read_text('utf8'))
data=read(p/'final.json')
notes=['目视无明显水印，作为负例。原始湖景仅作底片，未当成云侧输出。','时间在左下角。纯几何没有输出水印。检索错误借用摩天轮样本，文字位置相近并不代表内容相同。','检查白环中心和品牌字重。纯几何遗漏叠字，视觉路线保留部分环形但存在偏色。检索取错品牌。','几何路线保留下方白条。视觉路线留下散落在草丛上的黑字。检索把华为白条换成小米红条。','白框上下信息均需保留。视觉路线漏掉框体和模式装饰。改品牌行不能代表各参数均支持单独编辑。','白色留边和底部两行字可整体复制。无框的文字迁移使黑字直接落在照片上。','两行白字紧贴照片，几何框检测无输出。视觉路线把同一行拆成多个框，替换其中一框后仍有原文。','底栏同时有手写字和拍摄信息。几何路线保住整条装饰，改写年份后原有艺术字关系改变。检索返回另一款红框。','马纹、角标和偏右照片窗口共同构成设计。单独提字会丢失红色版面。保全湖景时左侧马纹被纵向拉伸。','祥云与底框整体保留。横向窗口容纳竖图时裁掉一半以上目标画面，扩框又会改变设计比例。','机型被拆成 iPhone 和 17Pro 两个框。仅替换后一个，前缀仍在。检索返回另一张红底栏，标识位置错了。','同为节庆底条，居中图标与右侧图标不能互换。检索带入另一张的参数和日期。','底部马头图案与文字直接叠在暗色照片上。整图看似有文字，原始马头仍然丢失。检索误用日期模板。']
routes=['云侧参数重绘','几何区域复用','视觉素材提取','Qwen 分层','资源检索']
def esc(s):return html.escape(str(s))
def ok(d,m):
 f=d/(m+'-edit.json')
 return ('读回指定串' if read(f)['ok'] else '未完整读回') if f.exists() else '无改字结果'
def fig(d,n,caption,missing='未输出'):
 f=d/n
 if not f.exists():return '<figure><div>'+missing+'</div><figcaption>'+caption+'</figcaption></figure>'
 th=d/('small-'+n+'.jpg')
 if not th.exists():
  im=Image.open(f);im.draft('RGB',(460,620));im.thumbnail((520,660))
  if im.mode=='RGBA':
   b=Image.new('RGB',im.size,'#8191a0');b.paste(im,mask=im.getchannel('A'));im=b
  im.convert('RGB').save(th,quality=94)
 return f'<figure><a href="{d.name}/{n}"><img loading="lazy" src="{d.name}/{th.name}"></a><figcaption>{caption}</figcaption></figure>'
css="""body{font:16px/1.6 Microsoft YaHei,sans-serif;color:#142b3b;background:#f0f3f6;margin:0 auto;max-width:1580px}header,section{background:white;margin:18px;padding:22px}h1,h2,h3,p{margin:8px 0}h2{color:#9c1626}nav{background:#132f42;position:sticky;top:0;padding:12px;z-index:1}button,nav a{cursor:pointer;color:#fff;background:#234761;border:none;font:inherit;padding:6px 12px;display:inline-block;margin:2px}button.sel{background:#b42435}a{color:#236286}section{scroll-margin-top:122px}main{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px}figure{margin:0;background:#eef1f4;display:flex;flex-direction:column;justify-content:space-between}img,figure div{object-fit:contain;height:clamp(195px,21vw,360px);width:100%}figure div{display:grid;place-items:center;text-align:center;color:#647584;font-size:14px}figcaption{padding:8px;font-size:14px;text-align:center}summary{cursor:pointer;padding:12px;color:#265779}dialog{background:#131c25;border:none;color:white;max-height:95vh;max-width:96vw}dialog img{width:auto;height:auto;max-height:84vh;max-width:90vw}dialog img.zoom{max-height:none;max-width:none}table{width:100%;border-collapse:collapse}td,th{text-align:left;border-bottom:1px solid #ddd;padding:8px}small{color:#4b667f}article{padding:9px 0}body[data-mode="out"] .edit,body[data-mode="edit"] .out{display:none}@media(max-width:900px){main{grid-template-columns:repeat(3,1fr)}}@page{size:420mm 297mm;margin:10mm}@media print{body{background:white}header,section{margin:0;break-after:page;padding:0}section:last-of-type{break-after:auto}nav,details,dialog{display:none!important}body main.edit,body main.out{display:grid!important}main{grid-template-columns:repeat(6,1fr)}img,figure div{height:350px}figure{break-inside:avoid}figcaption{font-size:14px}header{font-size:19px}section p{font-size:17px}}"""
counts={m:sum(ok(p/k,m)=='读回指定串' for k in data) for m in ['geo','vis','ret']}
q=sum((p/k/'q.json').exists() for k in data)
h=f"""<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>MarkPicker · 整图复刻验证</title><style>{css}</style><body data-mode="both"><header><small>MARKPICKER　 /　 端到端验证　 /　 13 张完整输入</small>
<h1>整张照片换图后，原来的设计还剩多少？</h1>
<p>12 张带水印成片和 1 张目视无明显水印的对照。主表中的图均完整展示，空结果、错误匹配和未运行分开标注。无人工位置、图案类别、原文或蒙版。多张为同一绿植场景，算法已接触这批样本，不能据此推算泛化成功率。</p>
<table><tr><th>路线</th><th>本轮实际证据</th><th>发现与限制</th></tr>
<tr><td>一　云侧参数重绘</td><td>12 张既有整图，未重新上传</td><td>已有 moving 同名输出，不含同条件改字。画布比例与本地结果不同。</td></tr>
<tr><td>二　几何区域复用</td><td>8 张保留框外层，4 张叠加水印漏提</td><td>加共用文字编辑器后，{counts['geo']}/8 张读回目标串。原字形与底纹仍需目视检查。</td></tr>
<tr><td>三　视觉素材提取</td><td>12 张输出候选图层</td><td>{counts['vis']}/12 张读回目标串。底纹、非文字标识和复杂画框可能丢失。</td></tr>
<tr><td>四　生成式分层</td><td>已完成 {q}/13 张全图推理</td><td>量化版，不纳入局部预实验。尚无独立文字编辑器。</td></tr>
<tr><td>五　资源检索基线</td><td>7 张接受候选，5 张无合格匹配</td><td>7 张均有错配或带入其他样本内容。{counts['ret']}/7 张仍可读回新文字，说明读通新字不能证明复刻正确。</td></tr></table>
<h2>怎样读这份对照</h2>
<p>每组上排为换图，下排为改字。点击图片打开大图，再点击按原尺寸查看。以固定的 moving/0.jpg 为目标，改字只试一次，将自动选中的首个含数字字段替换为 LUMEN 2026。原片中没有这一测试串。用另一版 PP-OCRv4 重新读取完整结果，单框忽略空格和大小写查找。读回只验证文字可辨性，不验证选对字段、原字体或图案完整。</p>
<p>二、三和五都由固定的单图输入生成，工作图长边最多 1920。二使用统一的照片边界扫描规则，三使用水印 YOLO11、PP-OCRv5、自动三值图和 ViTMatte，不借用路线二的画框。二、五的框上改字会用图像修补填底，三从目标照片恢复底色，均用微软雅黑重排。未找到图层时展示未添加水印的底图。</p>
<p>五按文字布局、窗口边距和边框色检索其他样本形成的静态素材，排除自己、相同文件及照片区灰度相关度大于 0.8 的样本，距离小于 0.90 才采用。未使用 01/05 轻影模板，未接入原厂库或实现完整动态字段回填。这是小库检索实验，不能代表原厂资源齐备时的上限。</p>
<p>四使用 Qwen-Image-Layered Q3_K_M，完整视野、长边 512、20 步、固定通用提示 A photograph.。覆盖率介于 0.01% 和 85% 的图层依序叠加，透明度阈值 25/255。该规则可能选错图层，原始输出可展开查看。</p>
<a href="results.csv">逐图 CSV</a>　<a href="../../../MarkerPictures/moving/0.jpg">目标原片</a></header>"""
h+='<nav>'+''.join('<button onclick="mode(this)" data-key="'+k+'" class="'+('sel' if k=='both' else '')+'">'+t+'</button>' for k,t in [('both','全部'),('out','换图'),('edit','改字')])+'　'+''.join('<a href="#s'+k+'">'+k+'</a>' for k in data)+'</nav>'
rows=[]
for i,(k,z) in enumerate(data.items()):
 d=p/k;match=z['match'];f=z['file'];g=z['geom']['has_layer'];v=z['visual']['has_layer']
 qdone=(d/'q.json').exists();qstate='无可用前景' if qdone else ('推理中，尚无成片' if (d/'q.log').exists() else '等待推理')
 ret='取自 '+match['source'] if match else '无合格匹配'
 h+=f'<section id="s{k}"><h2>{i+1:02d}　fixed/{f}</h2><p>{notes[i]}</p><main class=out>'+fig(d,'ref.jpg','完整参考图')+fig(d,'cloud.jpg','一　云侧历史输出','无水印对照')+fig(d,'geo-out.jpg','二　几何复用' if g else '二　无框，仅底图')+fig(d,'vis-out.jpg','三　视觉提取' if v else '三　未提取，仅底图')+fig(d,'q-out.png','四　Qwen 分层',qstate)+fig(d,'ret-out.jpg','五　'+ret,ret)+'</main>'
 h+='<main class=edit>'+fig(d,'ref.jpg','改字任务 · LUMEN 2026')+fig(d,'none','一　云侧','未测同条件改字')+fig(d,'geo-edit.jpg','二　'+ok(d,'geo'),'没有可改框层')+fig(d,'vis-edit.jpg','三　'+ok(d,'vis'),'无可改字段')+fig(d,'none','四　Qwen','未测改字')+fig(d,'ret-edit.jpg','五　'+ok(d,'ret'),'无可改字段')+'</main>'
 a=z['aspect'];h+=('<article>保持窗口比例时，目标照片约保留 %.1f%% 画面。若完整放入，侧边或叠加层纵向缩放为 %.2f 倍。</article>'%(100*a['crop_retained'],a['scale_y'])) if a else '<article>阴性对照不计入 12 张带水印样本。</article>'
 h+='<details><summary>查看完整目标画面、原始图层、编辑框与读回记录</summary><main>'+fig(d,'uncropped.jpg','保全底片 · 附加实验')+''.join(fig(d,n+'.png',l) for n,l in [('geo','几何层'),('vis','视觉层'),('ret','检索层')])+''.join(fig(d,f'q_{j}.png',f'Qwen 输出 {j}',qstate) for j in range(3))+'</main>'
 for m in ['geo','vis','ret']:
  if (d/(m+'-edit.json')).exists():h+='<p>'+{'geo':'几何','vis':'视觉','ret':'检索'}[m]+' · 全图读回　'+esc(' / '.join(read(d/(m+'-edit.json'))['texts']))+'</p>'
 h+=f'<a href="{k}/result.json">配置及候选距离</a>　<a href="../../../MarkerPictures/fixed/{f}">原始参考图</a></details></section>'
 rows.append([f,'历史输出' if i else '对照',int(g),int(v),'有成片' if (d/'q-out.png').exists() else qstate,ret,ok(d,'geo'),ok(d,'vis'),ok(d,'ret'),a['crop_retained'] if a else '',notes[i]])
h+='<dialog><button onclick="this.parentNode.close()">关闭</button>　点击图像切换原尺寸<br><img></dialog><script>function mode(b){document.body.dataset.mode=b.dataset.key;document.querySelectorAll("nav button").forEach(x=>x.classList.toggle("sel",x==b))}let box=document.querySelector("dialog"),img=box.querySelector("img");document.querySelectorAll("figure a").forEach(a=>a.onclick=e=>{e.preventDefault();img.className="";img.src=a.href;box.showModal()});img.onclick=()=>img.classList.toggle("zoom")</script></body></html>'
(p/'index.html').write_text(h,encoding='utf8')
with open(p/'results.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['参考图','云侧','几何有层','视觉有层','Qwen','检索','几何改字','视觉改字','检索改字','固定窗口底片保留率','目视记录']);w.writerows(rows)
