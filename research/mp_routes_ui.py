from pathlib import Path
p=Path('MP_GT/index.html')
base=Path('mp_before_routes.html')
if not base.exists():base.write_bytes(p.read_bytes())
s=base.read_text('utf8')
def cut(a,b,repl):
 global s
 i=s.index(a);j=s.index(b,i);s=s[:i]+repl+s[j:]
s=s.replace('<script src="empty.js">','<script src="routed.js"></script><script src="empty.js">')
s=s.replace('整图区域标注库','水印分流与整图复刻').replace('模型分支存在空蒙版','含空蒙版').replace('前景模型实测','含前景分离').replace('仅框体或色块复用','仅框体复用').replace('<option value="m">','<option value="ocr">含 OCR 重排</option><option value="review">需重点复核</option><option value="m">')
s=s.replace('>模型对照</button>','>旧版蒙版对照</button> <a href="分流明细.csv">分流明细</a>')
cut('function missing(id)', 'function paint()',"""function refresh(){
 list=db.filter(x=>{
 let t=routed[x.id]
 return (!compType.value||{empty:t.empty,blank:t.blank,m:t.seg,ocr:t.ocr,review:t.review,o:x.regions.length&&!t.seg&&!t.ocr,n:!x.regions.length}[compType.value])&&(!g.value||x.id[0]===g.value[0])&&(!dif.value||x.difficulty===dif.value)&&(!kind.value||x.source_type===kind.value)&&(!cat.value||x.regions.some(a=>a.category===cat.value.slice(0,3)))&&(x.id+x.scene+x.case+x.note).toLowerCase().includes(q.value.toLowerCase())
 })
 count.textContent=list.length+' 张'
 grid.innerHTML=list.map((x,i)=>{
 let t=routed[x.id],final=t.steps.at(-1)[2]
 return '<article onclick="show('+i+')"><div style="display:flex;gap:4px"><img style="width:49%;height:164px" loading=lazy src="thumb/'+x.id+'.jpg"><img style="width:49%;height:164px" loading=lazy src="'+final+'"></div><small>左 · 参考图　　右 · 最终整图</small><p><b>'+x.id+'　'+x.scene+'</b> · '+x.difficulty+'</p>'+x.case+'<p><small>'+x.source_type+' · '+(t.ocr||t.seg?'OCR '+t.ocr+' / 分离 '+t.seg:x.regions.length?'框体复用':'无水印')+'</small></p>'+(t.empty?' <b style="color:#ab3030">空蒙版 '+t.empty+'</b>':'')+(t.review?' · 需复核 '+t.review:'')+'</article>'
 }).join('')
}
""")
cut(' let how={frame:', ' let rel='," let how=routed[x.id].regions[a.id]?.title||'裁切适配浮动图'\n")
s=s.replace("step(arr[Math.max(first,0)]?.[1]||1,false)","step(routed[list[ix].id].steps.length,false)")
cut('<div id=compareBar','<div id=material>',"""<div id=compareBar style="margin-bottom:10px"><button class=on id=netBtn onclick="switchRun(true)">分类处理 · 本次结果</button> <button id=oldBtn onclick="switchRun(false)">对照 · 旧版统一分割</button> <button onclick="step(routed[list[ix].id].steps.length)">查看最终整图</button> <a id=finalLink target="_blank">打开本次整图 ↗</a></div>""")
cut('<small>实验基线','</small></div>','<small>第一阶段使用 GT。第二阶段使用 PP-OCRv5、候选字体渲染匹配和 ViTMatte。识别置信度与字形匹配分都不代表复刻准确率。点击图片可放大。')
cut('let neural=true','function origin(j',"""let neural=true
function stepURL(x,n){
 if(!n||!x.regions.length)return 'sources/'+flow[x.id].target
 if(neural)return routed[x.id].steps[n-1][2]
 let byModel=Object.values(modelRuns[x.id]||{}).some(d=>d.stage===n)
 return (byModel?'bir/':'steps/')+flow[x.id].steps[n-1][2]
}
function switchRun(on){
 let j=selected,n=currentStep;neural=on;pipeline(list[ix],true);origin(j,false);step(n,false)
}
""")
cut(' let run=modelRuns',' const loc=document',""" let z=routed[x.id].regions[id],isFrame=['frame','inside'].includes(z.kind),old=modelRuns[x.id]?.[id]
 let prefix=(isFrame?'trace/':neural?'routes/':old?'bir/':'trace/')+x.id+'_'+id+'_'
 let tile=(name,media,desc)=>'<button onclick="enlarge(this)">'+name+media+'<small>'+desc+'</small></button>'
 let img=(suffix,cls='')=>'<img class="'+cls+'" src="'+prefix+suffix+'">'
 let html=tile('① 参考图定位','<canvas id="locate"></canvas>','GT 提供位置和类别')+tile('② 参考区域','<canvas id="crop"></canvas>',w+' × '+h+' 像素')
 let msg=''
 if(isFrame){
  html+=tile('③ 窗口外蒙版',img('m.png'),'窗口内不复制')+tile('④ 保留素材',img('a.png','alpha'),'随框整体复用')
  msg=type==='inside'?'只展示框内局部。该区域已随底栏复制，不重复识别、提取或叠加。':'按矩形窗口扣除照片部分，保留框体、底纹和框内文字。旋转与异形边缘采用矩形近似。'
 }else if(!neural){
  if(type==='contrast')html+=tile('③ 旧模型预测',img('raw.png'),'BiRefNet Lite')
  html+=tile('旧版蒙版',img('m.png'),'窗口内可用像素')+tile('旧版素材',img('a.png','alpha'),'参考图颜色')
  msg=type==='contrast'?(old.pixels?'旧版以模型权重保留参考图像素。':'旧版空蒙版，未能提取。'):'旧版直接复制色块矩形。'
 }else if(z.kind==='ocr'){
  z.fonts.forEach(([name,score],n)=>html+=tile(n?'候选 '+(n+1):'③ 选中字体',img('f'+n+'.png'),name+' · '+score))
  html+=tile('④ 重排素材',img('asset.png','alpha'),z.effect||'识别失败')
  msg='PP-OCRv5 识别「'+z.txt+'」　置信度 '+z.conf+'　旋转校正 '+z.angle+'°　'+(z.fonts.length?'匹配 '+z.fonts[0][0]+'　取色 '+z.color:'无可用字形')+'　'+z.state+'。文字按区域重排，未重建原始字距、曲线路径和发光效果。'
 }else{
  html+=tile('③ 前景引导',img('seed.png'),z.seed)+tile('④ 三值图',img('tri.png'),'黑为背景，灰为待估，白为前景')+tile('⑤ 模型蒙版',img('matte.png'),'ViTMatte 估计透明度')+tile('⑥ 提取素材',img('asset.png','alpha'),'仅在窗口内叠加')
  msg=z.seed+'生成三值图，ViTMatte 估计边缘透明度。颜色沿用成片像素，可能残留原背景。'+(b.relation==='Cross'?'窗口外部分随框复制。':'')+'　'+z.state+' · '+z.cnt+' 个非零像素。'
 }
 parts.innerHTML=html;methodInfo.textContent=msg
 methodInfo.style.color=(neural?['极淡','待核对','空蒙版','近整框保留'].includes(z.state):old?.pixels===0)?'#a6331b':''
""")
cut(' let msg={frame:', ' if(sync)step(n,false)','')
cut('const testOCR=', 'function show(i)',"""function step(n,link=true){
 let x=list[ix],f=flow[x.id],arr=neural?routed[x.id].steps:f.steps,final=n===arr.length
 currentStep=n
 let rows=traces[x.id],match=rows.findIndex(r=>r[1]===n)
 if(link&&match>=0&&rows[selected]?.[1]!==n)origin(match,false)
 let blank=neural?routed[x.id].blank:!!x.regions.length&&rows.every(r=>r[2]==='contrast'&&!modelRuns[x.id][r[0]].pixels)
 stageInfo.textContent=final?(blank?'未叠加任何素材':'最终整图'):'第 '+n+' 步'
 let path=stepURL(x,n)
 trip.innerHTML=frame('参考图 · '+x.id,'images/'+x.id+'.jpg')+frame('浮动原图','sources/'+f.target)+frame((final?'最终结果 · ':'中间结果 · ')+(n?arr[n-1][0]:'原图'),path)
 detail.textContent=n?arr[n-1][1]:'浮动原图，尚未处理。'
 if(blank&&final)detail.textContent='本例未提取到有效素材。'
 Array.from(strip.children).forEach((b,j)=>b.classList.toggle('on',j===n))
}
function pipeline(x,keep=false){
 if(!keep)neural=true
 netBtn.classList.toggle('on',neural);oldBtn.classList.toggle('on',!neural)
 let f=flow[x.id],res=routed[x.id],arr=neural?res.steps:f.steps
 finalLink.href=res.steps.at(-1)[2]
 sampleTitle.textContent=x.id+'　'+x.scene+' · '+x.case
 summaryText.textContent=x.source_type+'　/　'+x.difficulty+'难度　/　'+(neural?'OCR '+res.ocr+' · 分离 '+res.seg+' · 空蒙版 '+res.empty+' · 需重点复核 '+res.review:'旧版 BiRefNet Lite 与矩形复制')+'　'+x.note
 strip.innerHTML=[['浮动原图'],...arr].map((a,n)=>'<button onclick="step('+n+')"><img src="'+stepURL(x,n)+'">'+(n===arr.length?'最终 · ':n+' · ')+a[0]+'</button>').join('')
 picks.innerHTML=traces[x.id].map(([id,n,type],j)=>{
 let z=res.regions[id]
 return '<button onclick="origin('+j+')">'+id+' · '+x.regions[id-1].name+(neural?' / '+z.state:'')+'</button>'
 }).join('')
 if(!keep){setupDetect(x);pendingSecond=true}
}
""")
s=s.replace("enterRegion(id)\n  }","enterRegion(id)\n  }").replace("enterRegion(id)\n}","enterRegion(id);switchRun(false)\n}")
s=s.replace("+'<br><small>'+a.route+", "+'<br><small>'+(routed[x.id].regions[a.id]?.title||a.route)+")
s=s.replace(';refresh()</script>',""";refresh()
let jump=db.findIndex(y=>y.id===location.hash.slice(1))
if(jump>=0){show(jump);tab(true)}</script>""")
Path('MP_GT/next.html').write_text(s,'utf8')
