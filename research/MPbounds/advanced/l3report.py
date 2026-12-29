import html,json,csv
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path('L3')
notes=['画面未见明显水印。两路均无输出，作为目视阴性对照。','时间可见。换底后笔画加粗，改字后空格和日期格式失真。','白环在 OCR 框外，第二路漏掉。品牌字样被当作普通文字，数字 0 与字母 O 混淆。','下方白条整体保留。重绘不能保留原字重和间距。','四边外框可整块搬移。参数被拆成数字、单位等多段，缺乏字段语义。','白框能换图。参数与时间被识别为同一行，无法保证独立编辑。','第一路漏检。第二路读到两行文字，细字在亮背景上对比度不足。','第一路漏掉整条红色设计。第二路保留底条，书法装饰仍在位图内。','左侧马纹和右侧非居中照片窗口可整体复用。改字后字重变化，底纹也可能被覆盖。','四边照片窗口被找到，底部祥云直接沿用原像素，不能拆成独立素材。','节日底纹原样保留，改写时参数间隔与分隔符变化。','第一路误收暗天空。第二路保留下方红条，未分离内部图案。','第一路误收摩天轮和倒影。第二路丢掉马头标志，文字与亮背景混在一起。']
stages=[('input.png','完整输入预览'),('det.jpg','YOLO11 水印候选'),('saliency.png','BiRefNet 显著性对照'),('ocr.jpg','PP-OCRv4 全图'),('ocr5.jpg','PP-OCRv5 Server 全图'),('layout.png','A · 自动区域'),('layer.png','A · 前景 RGBA'),('transfer.png','A · 双色换底'),('edit.png','A · 数字改写'),('b-layout.jpg','B · 窗口与文字框'),('b-trim.png','B · 叠字三值图'),('b-layer.png','B · 原尺寸 RGBA'),('b-transfer.jpg','B · 实际换图'),('b-edit.jpg','B · 数字改写')]
head="""<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>MarkPicker | L3 全图实验</title>
<style>body{max-width:1360px;margin:24px auto;background:#f4f6f9;color:#172536;font:16px/1.65 Microsoft YaHei,sans-serif;padding:0 16px}h1{font-size:32px}h2{border-left:5px solid #b61d30;padding-left:12px}a{color:#145888}nav{position:sticky;top:0;background:#172536;padding:10px;z-index:2}nav a{display:inline-block;color:white;padding:2px 9px}section,header{padding:18px;background:white;margin:20px 0;scroll-margin-top:82px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}figure{margin:0;background:#edf1f6;text-align:center;padding:5px}img{width:100%;height:265px;object-fit:contain;display:block;background:repeating-conic-gradient(#ddd 0 25%,#fff 0 50%) 0/16px 16px}aside{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}aside img{height:300px}article{padding:12px;background:#f4f6fa;margin:10px 0;overflow-wrap:anywhere}small{color:#536174}strong{color:#ac172b}summary{cursor:pointer;padding:8px}figure div{height:265px;display:grid;place-items:center}dialog{max-width:96vw;max-height:95vh;padding:4px}dialog img{height:auto;width:auto;max-width:93vw;max-height:90vh}dialog::backdrop{background:#000b}button{font:inherit;margin-right:10px}details[open] summary{font-weight:bold}</style>
<header><small>MARKPICKER　/　L3　/　13 张完整原图</small><h1>边框可以整体搬移，叠加图案仍会丢失</h1>
<p>每次只读取一张参考图，无人工框选、文字、类别、示例或蒙版。保留完整视野，检测等比缩小。第二路在看过首轮结果和边界统计后设计，统一参数重跑，属于同批探索。无独立测试集。</p>
<p><b>4 / 13</b> 张达到水印检测阈值　　<b>8 / 13</b> 张找到矩形窗口　　<b>2 处明确漏标</b>　白环与马头　　<strong>不计算高保真成功率</strong></p>
<p>8 张的预测窗口外共 17,736,073 个像素，在改字前的 B 透明层中与原片解码 RGB 逐点相同且完全不透明。此项只验证复制，不能证明窗口正确、图案已分离或 JPEG 重编码无损。没有原始透明层和原字体真值。目录中多张是同一绿植照片的变体，0.jpg 目视无明显水印。窗口命中、生成文件和 OCR 读字均不等于复刻成功。</p>
<p>点击图片查看大图，再点关闭。每张卡片均可展开各阶段。<a href="summary.csv">汇总 CSV</a>　<a href="overview.jpg">换图总览</a>　<a href="../../../MarkerPictures/moving/0.jpg">独立换图底片</a>　<a href="pixelcheck.csv">像素核对</a></p>
<details><summary>推理口径、阈值和开源实现</summary>
<p>A　<a href="https://huggingface.co/ayan4m1/Watermark-Detection-YOLO11-ONNX">水印 YOLO11</a> 长边 640，右下补零，NMS 0.45。红框 ≥ 0.25，橙框 0.05 至 0.25。边缘连续近纯色带补充候选，白色表示色带，灰色表示检测框。<a href="https://github.com/RapidAI/RapidOCR">RapidOCR</a> 全图识别，绿色为采用的文字框，橙色未采用。色带按底色反推前景，框内按局部亮度差估算透明度。展示双色底残留。<a href="https://github.com/ZhengPeng7/BiRefNet">BiRefNet Lite</a> 512 仅作显著性对照，不参与融合。</p>
<p>B　完整图长边最多 1920。四侧扫描相邻像素最大通道差大于 16 的比例，峰值超过 50% 才设边界。映射回原尺寸后保留窗口外全部原始像素。无框时仅处理距任一边小于 16% 的 OCR 字段。在自动框内按亮度差生成三值图，以 <a href="https://github.com/hustvl/ViTMatte">ViTMatte</a> 估计透明度、强响应颜色中位数估计字色。框外图案没有恢复机制。<a href="https://huggingface.co/pitapo/rapidocr/tree/main/onnx/PP-OCRv5">PP-OCRv5 Server</a> 以 RapidOCR 适配，检测长边上限 1536，绿框均为识别结果。仅独立复核，A/B 使用 v4。</p>
<p>先冻结提取层再用 moving/0.jpg 居中裁切填入窗口。为检查可编辑性，识别出的阿拉伯数字逐位加一，9 回到 0。用微软雅黑填入原框，不校验日期，未恢复原字体。B 对底色复杂的框内文字跳过改写。展示的是图像替换能力。未执行图案矢量化、EXIF 绑定或可变版式。Qwen 局部实验、TextCtrl 手工裁片和 RenderMatte 均未计入。</p></details></header>"""
files=sorted(p.glob('*/raw.json'));assert len(files)==13
head+='<nav>'+''.join('<a href="#s%d">%s</a>'%(i,f.parent.name) for i,f in enumerate(files))+'</nav>'
rows=[];body=''
for i,f in enumerate(files):
 d=f.parent;k=d.name
 read=lambda n:json.loads((d/n).read_text('utf8'))
 a=read('raw.json');b=read('b-template.json');c=read('template.json');v=read('ocr5.json')
 def item(name,label,wide=False):
  file=d/name
  if not file.exists() or (name=='b-trim.png' and not any(z['location']=='overlay' for z in b['fields_1920'])):
   return '<figure><div>'+('未走叠字分支' if 'trim' in name else '无可改字段')+'</div>'+label+'</figure>'
  th=d/('preview-'+name+'.jpg')
  if not th.exists():
   im=Image.open(file);im.draft('RGB',(450,450));im.thumbnail((510,510))
   if im.mode=='RGBA':
    base=Image.new('RGB',im.size,'#8994a6');base.paste(im,mask=im.getchannel('A'));im=base
   im.convert('RGB').save(th,quality=92)
  return f'<figure><a href="{k}/{name}"><img loading="lazy" src="{k}/{th.name}"></a>{label}</figure>'
 def words(z):return html.escape('　·　'.join(t[1] for t in z) or '无输出')
 fields=b['fields_1920'];rows.append([a['file'],*a['original'],round(a['best'],4),len(c['detector']),len(a['ocr']),len(v),len(c['bands']),len(fields),b['edits'],str(b['photo_window']),notes[i]])
 body+=f"""<section id=s{i}><h2>{a['file']}　<small>{a['original'][0]} × {a['original'][1]}</small></h2><p>{notes[i]}</p><aside>"""+item('input.png','原图预览')+item('b-transfer.jpg','B · 换图结果')+item('b-edit.jpg','B · 改字结果')+'</aside>'
 body+=f"""<article>YOLO 最高分 {a['best']:.3f}　A 采用 {len(c['detector'])} 个框　B 照片窗口 {b['photo_window']}　B 改写 {b['edits']} 个字段<br>OCR v4　{words(a['ocr'])}<br>OCR v5　{words(v)}</article>"""
 body+='<details><summary>展开全部中间结果、蒙版及模板文件</summary><main>'+''.join(item(*z) for z in stages[1:-2])+'</main>'
 body+=f'<p><a href="../../../MarkerPictures/fixed/{a["file"]}">原始 JPEG</a>　'+''.join(f'<a href="{k}/{n}">{l}</a>　' for n,l in [('raw.json','检测及识别'),('ocr5.json','v5 字框'),('template.json','A 配置'),('b-template.json','B 配置'),('b-layer.png','B 透明层')])+'</p></details></section>'
with open(p/'summary.csv','w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h);w.writerow(['文件','宽','高','最高分','检测框','OCR4','OCR5','A色带','B字段','B改写','B窗口','目视评审']);w.writerows(rows)
(p/'index.html').write_text(head+body+"""<dialog><img></dialog><script>let box=document.querySelector('dialog');document.querySelectorAll('figure a').forEach(x=>x.onclick=e=>{e.preventDefault();box.querySelector('img').src=x.href;box.showModal()});box.onclick=()=>box.close()</script></html>""",encoding='utf8')
