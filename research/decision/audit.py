import json,csv,collections
from pathlib import Path
def rows(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
grade=rows('水印复刻逐图初评.csv');src=rows('MP_GT/整图结果.csv');sets={x['样本']:x for x in src if not x['来源'].startswith('负')};ops=rows('MP_GT/分流明细.csv')
assert len(sets)==len(grade)==len(set(x['追溯编号'] for x in grade))==148
assert all(sets[x['追溯编号']]['场景']==x['场景'] for x in grade)
d={x['id']:x for x in json.load(open('MP_GT/data.json',encoding='utf8'))}
adv={'B07H':'建议降至部分还原。纬度 15 后的分符号丢失，不能只按字距变化处理。','C07M':'建议降至部分还原。期号与日期之间的斜杠缺失。','A08L':'只验证了版式。两个窗口重复使用同一张照片，多图能力未验证。','A08M':'只验证了版式。多个窗口重复使用同一张照片，多图能力未验证。','E03H':'只验证了版式。切片重复取自同一张照片。','C01M':'复核英文单词粘连，不能仅凭可辨认判合格。','C02L':'复核英文单词边界。','C02M':'复核英文单词边界及字重。','C02H':'复核英文单词边界。','D06M':'检查印章内圈与字形，单层低重叠不代表整张印章消失。','F01H':'放大福字边缘，确认杂色是否需要手工修复。'}
for x in grade:
 k=x['追溯编号'];x['提示']=adv.get(k,'');x['结果']=sets[k]['最终图'];x['分支']='含图内处理' if any(a['样本']==k and a['算法'] in ('OCR 与字体匹配','ViTMatte 前景分离') for a in ops) else '仅画框复用'
 x['文字']=[(d[k]['regions'][int(a['区域'])-1]['detail'],a['OCR']) for a in ops if a['样本']==k and a['算法'].startswith('OCR') and x['来源']=='合成示意']
print(collections.Counter((x['整图初评'],x['分支']) for x in grade))
s=Path('decision/audit.html.in').read_text('utf-8-sig')
Path('水印复刻评级复核.html').write_text(s.replace('ALLDATA',json.dumps(grade,ensure_ascii=False)),'utf8')

