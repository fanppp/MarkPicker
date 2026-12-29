from pathlib import Path
import base64
r=Path('runs')
def img(n):return '<img src="data:image/png;base64,'+base64.b64encode((r/(n+'.png')).read_bytes()).decode()+'">'
h="""<!doctype html><meta charset=utf-8><title>MarkPicker · 字形与分层误差分析</title>
<style>body{margin:44px auto;max-width:1160px;color:#202e3c;font:18px/1.7 Microsoft YaHei}h2{border-left:5px solid #bd1726;padding-left:12px;margin-top:48px}img{width:100%;margin:12px 0}table{border-collapse:collapse;width:100%}td,th{text-align:left;border-bottom:1px solid #dae1e7;padding:10px}th{background:#edf0f4}a{color:#075789}small{color:#526779}</style>
<h1>MarkPicker　｜　哪些内容能从成片中拿回来？</h1><small>阶段记录 · <a href="index.html">查看后续推理结果</a>　<a href="DiffMatte.html">14 张抠图对照</a></small>
<h2>1　给定文字和位置，仍然出现错字</h2><p>华为一组日期改时间，OPPO 一组四个拍摄字段。原文、目标文字、原始裁片和目标框宽度均已给定。TextCtrl 采用作者的 256 × 256 预处理、50 步反演与 50 步编辑，CFG 2，种子 42。CPU 浮点推理使用适配加载代码。此处仅评价图像里的字符，未衡量自动定位和排版。</p>"""+img('TextCtrl')+"""
<h2>2　已有字形能复用，缺字需要额外字体信息</h2><p>手工按字符边界裁切。快门的 1/1 和感光度的 00 能拼成正确内容。原图中没有的数字用 OPPOSans 近似绘制，无法据此确认原字体。图中真实目标来自同批其他成片，实际机型、字号、渲染和压缩差异都可能影响像素一致性。</p>"""+img('glyph')+"""
<h2>3　抠图时，透明度和前景颜色各占多少误差？</h2>
<p>3 个真实照片背景 × 4 种已知水印。JPEG 质量 90。合成样本从真值轮廓构造三值提示，难度低于自动提取。用 DiffMatte ViT-S 10 步预测透明度，PyMatting 估前景色。黑、白、绿、品红四底分别计算水印区域逐像素 RGB 平均绝对误差，均值和第 95 百分位分别取最差底色。要求均值 ≤ 8 且第 95 百分位 ≤ 20，属内部诊断线。下表中位数为 12 张最差底色均值的中位数。</p>
<table><tr><th>实验条件</th><th>误差中位数 ↓</th><th>过线</th></tr>"""
for l,e,n in [('ViTMatte ×2，上一轮',22.65,0),('DiffMatte 原尺寸',28.37,0),('DiffMatte ×2',26.64,0),('DiffMatte ×2，移除硬前景点',28.81,0),('×2 输出仅改用真实前景色',25.32,0),('×2 输出仅改用真实透明度',8.83,6),('额外给干净背景和真实前景色，逐像素反推透明度',6.20,7),('额外给干净背景和真实透明度，逐像素反推前景色',2.56,12)]:
 h+='<tr><td>%s</td><td>%.2f</td><td>%d / 12</td></tr>'%(l,e,n)
h+='</table><p>后四项使用了正常单图输入拿不到的真值，只用于定位误差。单项替换以导出层的 8 位颜色为准，完全透明处的颜色已清零。最后两项使用合成前未压缩的干净背景，按标准透明度混合公式求解，受 JPEG 压缩影响。这些结果不能当作算法上限。</p>'
h+='<p>换用真实透明度后，渐变图案 3/3 过线，历史签名 0/3 过线。即使透明度准确，原先估错的笔画颜色也不会自动恢复。图中第一格是输入，真值用于比对。</p>'
for k in ('grasshistorical','leafbird','skyhistorical'):h+=img(k+'-exported')
h+='<p>数据与代码　<a href="scores.csv">四底评分</a>　<a href="exported.csv">单项替换</a>　<a href="oracle.csv">已知背景对照</a>　<a href="https://github.com/YihanHu-2022/DiffMatte">DiffMatte</a>　<a href="https://github.com/weichaozeng/TextCtrl">TextCtrl</a></p>'
Path('brief.html').write_text(h,encoding='utf8')
