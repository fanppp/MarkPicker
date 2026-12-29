from pathlib import Path
p=Path('gallery.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('Cal​​ibri','Calibri').replace('没有真实手写签名配对数据，不能把该项结果外推为真实签名成功率。','下一页另测真实历史手签的矢量摹本。三者均不能外推为真实用户的成功率。')
idx=s.index("add('受控签名　01'")
s=s[:idx]+"""add('手签　·　追加对照','真实历史笔迹叠在草叶上，末端连笔接近消失','采用 Wikimedia Commons 收录的 Charles Darwin 1865 年签名矢量摹本。保留笔迹形状，转为白色、55% 覆盖后叠入三处真实照片，按 JPEG 90 保存。属于受控合成。',grid(*[(k+'historical-'+m,t+' · '+name) for m,name in [('input','已合成输入'),('truth-dark','原始笔迹换黑底'),('white-dark','粗选区 + 白色投影'),('vit-dark','ViTMatte')] for k,t in [('sky','天空'),('grass','芦苇')]],h=137)+T('最差换底 MAE ↓|天空|绿叶|芦苇;白色先验 + 粗选区|7.04|17.51|25.18;ViTMatte|32.24|21.37|49.44')+P('<a href="https://commons.wikimedia.org/wiki/File:Charles_Darwin_1865_signature.svg">公开笔迹来源</a>　比较大写首笔和右端细线。白色投影在天空通过试验线，绿叶和芦苇下均失败。原笔迹本身已有断续，须与真值逐段核对。'))
""" +s[idx:]
s=s.replace("['ink','soft','bird']","['ink','soft','bird','historical']").replace("[' · 实色字',' · 半透字',' · 渐变鸟']","[' · 实色字',' · 半透字',' · 渐变鸟',' · 手签']").replace('九组输入','十二组输入').replace('只用两张背景原图、一个手写体和一个图案。9 个输入','只用两张背景原图、一个手写体、一份历史笔迹和一个图案。12 个输入').replace('用这套像素投影方法，无损','此项仅统计原九组，不含追加手签。用这套像素投影方法，无损').replace('href="#s10">图案','href="#s11">图案').replace('href="#s12">数据','href="#s13">数据').replace('原图局部与算法实际输出','实图与受控对照').replace('没有调用外部图片生成服务','历史签名测试使用笔迹覆盖率大于 0.9、每隔 8 列和 4 行的稀疏前景种子。没有调用外部图片生成服务')
p.write_text(s,encoding='utf8')
p=Path('print.py')
s=p.read_text(encoding='utf-8-sig').replace('len(doc)==15','len(doc)==16').replace('[2,6,8,10]','[2,6,8,11,13]').replace("a.emulate_media(media='print')","a.locator('#result').click();assert a.locator('dialog').is_visible();a.keyboard.press('Escape');a.emulate_media(media='print')")
p.write_text(s,encoding='utf8')

