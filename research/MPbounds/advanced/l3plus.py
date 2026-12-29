from pathlib import Path
s=Path('l3report.py').read_text('utf-8-sig')
s=s.replace('2 处明确漏标','v4 两处漏标').replace('仅独立复核，A/B 使用 v4。','A/B 使用 v4。另将 v5 接入 B，除 OCR 外其余流程相同。字段放大图按 v5 检测框自动生成，只显示检出的字段。').replace('</details></header>',"""</details><h2>重点样本　/　同一白环，两版识别器</h2><a href="ring.jpg"><img style="height:auto;max-height:720px" src="ring.jpg"></a><p>v4 漏掉白环。v5 将它读成 O，置信度 0.861，误打误撞保住了形状。深浅换底可见米色残留。不能把这种结果当作通用图案识别。</p></header>""")
s=s.replace("body+='<details><summary>展开",'''z=read('v5-template.json')
 rows[-1]+=[len(z['fields_1920']),z['edits']]
 body+='<article>同一 B 流程换用 v5　/　'+str(len(z['fields_1920']))+' 个候选字段，'+str(z['edits'])+' 个数字改写框</article>'
 body+='<aside>'+item('v5-layout.jpg','v5 自动定位')+item('v5-transfer.jpg','v5 换图')+item('v5-edit.jpg','v5 改字')+'</aside>'
 if (d/'fields.jpg').exists():body+='<details><summary>展开 v5 字段局部对照</summary><a href="'+k+'/fields.jpg"><img loading="lazy" style="height:auto" src="'+k+'/fields.jpg"></a></details>'
 body+='<details><summary>展开''')
s=s.replace('for z in stages[1:-2]',"for z in stages[1:-2]+[('v5-layer.png','v5 原尺寸 RGBA'),('v5-trim.png','v5 叠字三值图')]").replace("name=='b-trim.png' and not any(z['location']=='overlay' for z in b['fields_1920'])","name.endswith('trim.png') and not any(t['location']=='overlay' for t in (read('v5-template.json') if name.startswith('v5') else b)['fields_1920'])")
s=s.replace("('b-layer.png','B 透明层')","('b-layer.png','B 透明层'),('v5-template.json','v5 配置'),('v5-layer.png','v5 透明层')").replace("'目视评审'","'目视评审','v5字段','v5改写'")
exec(s)
