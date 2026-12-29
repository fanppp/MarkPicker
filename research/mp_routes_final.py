from pathlib import Path
import csv,json
r=Path('MP_GT');p=r/'next.html'
s=p.read_text('utf8')
scores={i+'_'+j:[float(a),float(b)] for i,j,branch,a,b in list(csv.reader((r/'合成区域重叠度.csv').open(encoding='utf-8-sig')))[1:]}
s=s.replace('GT 示意，非模型预测','第一阶段 GT 模拟 · 第二阶段实际运行').replace('未叠加任何素材</option>','未叠加任何素材</option><option value="weak">合成区域重叠度低于 0.1</option>')
s=s.replace('function refresh(){','const overlaps='+json.dumps(scores)+'\nfunction refresh(){').replace('empty:t.empty,blank:t.blank','weak:Object.keys(t.regions).some(j=>overlaps[x.id+"_"+j]?.[1]<.1),empty:t.empty,blank:t.blank')
s=s.replace('parts.innerHTML=html;methodInfo.textContent=msg',"""let pair=overlaps[x.id+'_'+id]
 if(pair&&neural){
 msg+='　合成原层对照 · 软 IoU '+pair[1].toFixed(3)+'，旧版 '+pair[0].toFixed(3)+'。仅衡量蒙版重叠，不评价颜色及文字正确性。'
 }
 parts.innerHTML=html;methodInfo.textContent=msg""")
s=s.replace("neural?' / '+z.state:''","neural?' / '+z.state+(overlaps[x.id+'_'+id]?.[1]<.1?' · 低重叠':''):''")
s=s.replace("let first=rows.findIndex", "let first=rows.findIndex").replace("z.seed+'生成三值图","z.seed+'生成三值图")
s=s.replace('查看最终整图</button>', '查看最终整图</button>').replace('onclick="step(routed[list[ix].id].steps.length)"','onclick="step(routed[list[ix].id].steps.length);trip.scrollIntoView({block:&#39;center&#39;})"')
s=s.replace("if(!keep){setupDetect(x);pendingSecond=true}","if(!keep){setupDetect(x);pendingSecond=true;picks.scrollLeft=0;strip.scrollLeft=0}")
p.write_text(s,'utf8')
f=r/'说明.txt'
pre="""【分类处理版 · 当前默认视图】
162 张整图与原版使用同一组 GT 区域、关系和浮动图。第一阶段无实际检测，第二阶段按类别运行。主页面展示左参考右结果，点击进入检测页，再选区域或进入第二阶段。底部步骤逐层切换，右侧整图可放大。旧版统一分割仅作对照。旧版说明与旧版统计列在本文后半部分。
窗口按 GT 外接矩形替换，异形、遮挡、旋转和多窗口仍有局限。框内子组件随框直接复制。无水印负例原样返回。
90 个图内普通文字区域运行 PP-OCRv5 识别。对竖向尝试旋转、低置信度尝试均衡化。在本机 21 份字体文件中按字形覆盖过滤，渲染候选，比较二值或灰度字形的软交并比，扣除宽高比偏差，测试多种内边距。按候选字形采样文字颜色，部分区域横向分段取色。候选分为启发式相似度，不代表字体身份概率。识别置信度低于 0.75 或匹配分低于 0.26 标记待核对。89 个重排，包括 24 个待核对。H06H 第 4 区没有识别出文字，保留空结果。字距、方向、发光及透明度有误差。
232 个非普通文字的图内或跨边区域重新运行 ViTMatte。使用本地 MPbounds/vit.onnx，按条件复用旧 BiRefNet 预测作为引导，或根据主色、亮度、形态学生成引导。阈值与腐蚀膨胀产生三值图，模型估计未知像素的透明度，明确前景与背景按引导保留，颜色直接沿用参考图。近纯色时三值图可能全为前景。9 个区域超过 94% 像素权重大于 220/255，标记近整框保留。跨界素材只在窗口内叠加。各层按类别依次合成，重叠可造成原图像素泄漏。
合成区域重叠度.csv 使用原图层透明度，只评估矩形窗口内部分，软 IoU 为逐像素最小值之和除以最大值之和。85 个合成普通文字区域和 225 个合成分离区域可评估，真实成片不打分。低于 0.1 仅作筛查，不能解释为整图成败。绘制顺序、遮挡和重复区域均影响统计。真实成片、无水印负例及框体未纳入。原图层只用于事后对照。分流明细.csv 与整图结果.csv 对应本次运行。所有页面离线可看，无需模型权重。

【旧版记录与数据说明】
"""
old=f.read_text('utf-8-sig')
if not old.startswith('【分类处理版'):f.write_text(pre+old,encoding='utf-8-sig')
