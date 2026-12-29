import csv,collections,json,html
from pathlib import Path
p=Path('decision')
a=[x for x in csv.DictReader(open('MP_GT/整图结果.csv',encoding='utf-8-sig')) if not x['来源'].startswith('负')]
grades=[]
for ln in (p/'rating.txt').read_text('utf-8-sig').splitlines():
 g,reasons=ln.split(' ',1);assert len(g)==len(reasons.split('|'))
 grades+=list(zip(g,reasons.split('|')))
assert len(a)==len(grades)==148
names='画框与窗口 摄影参数与品牌 文字与排版 标识与签名 色彩与几何 主题与装饰 透明与特效 含水印的干扰场景'.split()
cat='高保真复刻 基本可用 部分还原 复刻失败'.split()
data={x['id']:x for x in json.load(open('MP_GT/data.json',encoding='utf8'))}
out=[];ht=[]
for x,(g,y) in zip(a,grades):
 k=x['样本'];title=names[ord(k[0])-65];grade=cat[ord(g)-65];item=data[k]['case']
 out.append([title,x['场景'],item,x['难度'],x['来源'],grade,y,k])
 ht.append(f'<article data-type="{title}" data-grade="{grade}" data-level="{x["难度"]}"><h3>{x["场景"]} · {item}</h3>{title}　{x["难度"]}复杂度　{x["来源"]}<div>'+''.join(f'<a href="MP_GT/{f}" target="_blank"><img loading="lazy" src="MP_GT/{f}"></a>' for f in ['images/'+k+'.jpg',x['最终图']])+f'</div><b>{grade}</b>　{y}</article>')
with open('水印复刻逐图初评.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('场景组 场景 具体设计 复杂度 来源 整图初评 观察依据 追溯编号'.split());w.writerows(out)
def count(a):return [sum(x[5]==v for x in a) for v in cat]
groups=[]
for nm in names+['合计','真实','合成']:
 b=[x for x in out if nm==x[0] or nm=='合计' or nm=='真实' and '原成片' in x[4] or nm=='合成' and '合成' in x[4]]
 t=[sum(count(b)[:2]),len(b)]
 v=[nm,count(b),[[sum(count([x for x in b if x[3]==j])[:2]),sum(x[3]==j for x in b)] for j in '低中高']]
 groups.append(v);print(v,t)
json.dump(groups,open(p/'stats.json','w',encoding='utf8'),ensure_ascii=False)
def sel(i,v):return '<select><option value="">'+i+'</option>'+''.join('<option>'+k+'</option>' for k in v)+'</select>'
Path('水印复刻逐图初评.html').write_text('<!doctype html><meta charset=utf-8><title>整图初评</title><style>body{background:#f5f6f8;color:#212933;font:16px/1.7 Microsoft YaHei;margin:2vw}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(440px,1fr));gap:18px}article{background:white;padding:18px}img{width:100%;height:250px;object-fit:contain}a{width:49%}article div{display:flex;gap:2%}b{color:#ae1424}select{padding:8px;margin:0 14px 16px 0}h3{margin:0}</style><h1>MarkPicker　整图复刻初评</h1><p>左侧为参考图，右侧为换图结果。点击图片查看原尺寸。已知区域与类别，由 AI 对照整图并结合局部记录初评，未经用户盲测。可用包含高保真复刻与基本可用。评价外观，不评价拍摄参数真实性或自动定位。</p>'+sel('全部场景',names)+sel('全部档位',cat)+sel('全部复杂度','低中高')+'<span id=num>148 张</span><main>'+''.join(ht)+'</main><script>let ss=[...document.querySelectorAll("select")];onchange=()=>{let n=0;for(let el of document.querySelectorAll("article")){el.hidden=ss.some((s,i)=>s.value&&s.value!=el.dataset[["type","grade","level"][i]]);if(!el.hidden)n++}num.textContent=n+" 张"}</script>','utf8')
