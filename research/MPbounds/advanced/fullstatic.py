from wholepage import *
import fitz
doc=fitz.open()
def page():
 global a
 a=doc.new_page(width=1440,height=970)
 a.insert_font(fontname='ms',fontfile='C:/Windows/Fonts/msyh.ttc')
def line(x,y,t,n=17,c=(.08,.16,.25)):
 a.insert_text((x,y),t,fontsize=n,fontname='ms',color=c)
def put(f,x,y,w,h):
 if f.is_file():a.insert_image(fitz.Rect(x,y,x+w,y+h),filename=str(f))
page();line(40,70,'MarkPicker   /   完整成片复刻实验',36)
line(40,126,'同一张参考图输入，换到同一张湖景底片，再检查一次文字替换。',24)
for i,(t,s) in enumerate([
('01   云侧参数重绘','复用 moving 中 12 张历史结果。未重跑，不含统一改字测试，输出比例不同。'),
('02   几何区域复用','8 张找到照片窗口，4 张叠加水印未提取。共用编辑器改字后 8/8 张 OCR 读回目标串。'),
('03   视觉素材提取','12 张产生候选前景。改字后 9/12 张读回目标串。画框、非文字图案和低对比细节可能丢失。'),
('04   生成式分层','Qwen 全图结果见动态网页。本快照没有该路线的成片，局部实验不计入。'),
('05   资源检索基线','7 张接受候选，5 张拒绝。7 张均错配或含其他照片的字段。5/7 张仍读得出改写文字。')]):
 line(44,202+i*109,t,21,(.62,.08,.14));line(44,238+i*109,s,18)
line(44,766,'验证口径',22)
for i,t in enumerate(['13 张包含一个阴性对照。未给人工位置、原文或蒙版。多张为同一场景变体，属于探索性实验。','改写第一个符合规则的含数字文本框，替换为 LUMEN 2026。PP-OCRv4 全图单框复读，不要求大小写或空格一致。','读回不代表选对字段或复刻了字体。路线五使用同批其他样本的静态素材，排除自身、相同文件和近重复背景。','每页上排为换图，下排为改字。右上角额外展示放入完整目标照片的结果，可能拉伸边框或水印。']):line(44,809+i*34,t)
for i,(k,z) in enumerate(data.items()):
 d=p/k;page();line(28,43,'MarkPicker    /    fixed/'+z['file'],25);line(28,80,notes[i],16)
 for j,(name,cap) in enumerate([('ref.jpg','完整参考图'),('cloud.jpg','云侧历史输出'),('geo-out.jpg','几何复用'),('vis-out.jpg','视觉提取'),('ret-out.jpg','检索结果'),('uncropped.jpg','保留整张底片')]):
  x=20+235*j
  file=d/name
  line(x,122,cap,16)
  if file.exists():put(file,x,135,222,331)
  else:line(x,280,'无输出',15)
 for j,(name,cap) in enumerate([('ref.jpg','目标底片'),('none','Qwen 全图'),('geo-edit.jpg','几何改字'),('vis-edit.jpg','视觉改字'),('ret-edit.jpg','检索改字'),('uncropped.jpg','跨比例影响')]):
  x=20+235*j
  line(x,517,cap,16)
  file=d/name
  if j==0:file=Path('../../MarkerPictures/moving/0.jpg')
  if j==5:
   if z['aspect']:line(x,605,'固定窗口保留 %.1f%%'%(z['aspect']['crop_retained']*100),15);line(x,644,'纵向缩放 %.2f 倍'%z['aspect']['scale_y'],15)
  elif file.exists():put(file,x,531,222,315)
  else:line(x,680,'见网页进度' if j==1 else '无输出',15)
  if 2<=j<=4:line(x,879,ok(d,['geo','vis','ret'][j-2]),15)
 line(28,936,'候选来源　'+(z['match']['source'] if z['match'] else '未接受候选')+'    /    全图显示 · 未裁取局部放大',15)
doc.subset_fonts();doc.save('Whole/Whole.pdf',garbage=4,deflate=True)
print(len(doc))
doc[9].get_pixmap(matrix=fitz.Matrix(.50,.50)).save('inspectfull.png')
