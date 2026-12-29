exec(open('gt_build.py',encoding='utf-8-sig').read().split('def font')[0])
from collections import Counter
import zipfile
db=json.loads((R/'data.json').read_text('utf8'))
(R/'db.js').write_text('const db='+json.dumps(db,ensure_ascii=False)+',names='+json.dumps(names)+',colors='+json.dumps(colors)+';',encoding='utf8')
used=set();hashes=set();a=[];b=[];c=[]
for x in db:
 i=x['id'];used.update(x['sources']);im=I.open(R/'images'/(i+'.jpg'));assert im.size==(x['width'],x['height']);hashes.add(hashlib.sha256(im.tobytes()).hexdigest());assert x==json.loads((R/'labels'/(i+'.json')).read_text('utf8'));I.open(R/'marked'/(i+'.jpg')).verify()
 a.append([i,x['scene'],x['difficulty'],x['case'],x['source_type'],len(x['regions']),', '.join(x['sources']),x['note'],'整图','标注'])
 for r in x['regions']:
  l,t,u,v=r['bbox_xyxy'];assert 0<=l<u<=im.width and 0<=t<v<=im.height
  b.append([i,r['id'],r['category'],r['name'],r['relation'],l,t,u,v,r['detail'],r['route']])
for s in sorted(used):
 url=paths[int(s[5:-4])] if s.startswith('local') else 'https://raw.githubusercontent.com/JaidedAI/EasyOCR/master/examples/'+s[5:] if s.startswith('easy_') else 'sklearn.datasets.load_sample_image("china.jpg")' if s=='china.jpg' else 'https://raw.githubusercontent.com/opencv/opencv/4.x/samples/data/'+s
 c.append([s,url,hashlib.sha256((S/s).read_bytes()).hexdigest(),sum(s in x['sources'] for x in db)])
print(len(a),len(b),len(c),len(hashes),Counter(x[2] for x in b))
assert len(a)==len(hashes)==162
w=xlsxwriter.Workbook(str(R/'清单.xlsx'));head=w.add_format({'bold':1,'bg_color':'#14283A','font_color':'white','valign':'vcenter'})
for title,h,rows,width in [('场景','编号 场景 难度 具体内容 来源类型 区域数 底图 备注 输入 GT',a,[10,20,8,34,21,10,40,52,10,10]),('区域','编号 序号 标签 类别 空间关系 左 上 右 下 细节 建议处理',b,[10,7,9,19,13,8,8,8,8,35,65]),('来源','文件 原始来源 SHA256 使用次数',c,[24,100,72,12]),('类别','编号 含义 处理参考',[['T%02d'%(n+1),x,routes[n]] for n,x in enumerate(names)],[10,22,44])]:
 sh=w.add_worksheet(title);sh.freeze_panes(1,1);sh.write_row(0,0,h.split(),head);sh.set_row(0,28);sh.autofilter(0,0,len(rows),len(width)-1)
 for n,z in enumerate(width):sh.set_column(n,n,z)
 for n,row in enumerate(rows,1):
  sh.write_row(n,0,row)
  if title=='场景':
   for j,d in enumerate(['images','marked']):sh.write_url(n,8+j,'external:'+d+'/'+row[0]+'.jpg',string=row[8+j])
w.close()
(R/'来源.tsv').write_text('\n'.join('\t'.join(map(str,row)) for row in c),encoding='utf-8-sig')
(R/'说明.txt').write_text("""MarkPicker 第一阶段 · 整图 GT 示意库 v1
本库用于评审区域分类和分流规则。没有训练模型，没有检测精度或后续分离效果结论。
打开 index.html 浏览。点选单项可独立看框。images 为整图输入，marked 为加标题的示意图，坐标只适用于 images。sources 是实际使用的源文件。详见清单.xlsx 与来源.tsv。
162 张整图，54 种主场景各低中高一张。难度是设计档位，非测量。7 张原成片人工近似框，14 张人工判读负样本，141 张程序合成。合成用照片裁切适配画布并添加模拟组件，标签按绘制时的图层范围计算，按组件或组合标注。品牌、参数、位置、签名和装饰为示意，并非厂商真实样式或真实 EXIF。没有将 OCR 或检测器输出作为 GT。
标签坐标为像素 [左,上,右,下)，右下不包含。Window 是照片窗口。Frame 在框上，Overlay 叠在照片上，Cross 横跨两者。T02 为外接范围，处理时需扣除 T01 对应的实际窗口。异形、旋转、遮挡、多层重叠时外接矩形无法表达精确轮廓。合成框按绘制时范围，后续可能被遮挡，特效可能是全图框。原成片人工框按缩略图估计，可能合并相邻小字。标注不含逐像素蒙版、透明度真值或逐字转写。负例不标窗口，实物标志不进正框。
H02M 以服装图案代替商标，H04L 以纸面数字代替签名，H05M 使用建筑轮廓。混合场景只标后加水印。G05、C07 的遮挡由手绘近似轮廓模拟。底图重复使用，不可按图片随机切分评估。来源只说明出处，未核定再分发或训练许可，仅供内部研究评审。
已检查输入尺寸、图像解码、文件对应、坐标合法性、输入去重。抽检视觉效果，未对全部框逐一复核。""",encoding='utf-8-sig')
with zipfile.ZipFile('MarkPicker_GT_v1.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in R.rglob('*'):
  if p.is_file() and (p.parent!=S or p.name in used):z.write(p)
print(zipfile.ZipFile('MarkPicker_GT_v1.zip').testzip())
