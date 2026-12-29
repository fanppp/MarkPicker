from pathlib import Path
exec(Path('l3plus.py').read_text('utf-8-sig'))
p=Path('L3/index.html')
s=p.read_text('utf8')
s=s.replace('<dialog><img></dialog>',"""<dialog><div><button onclick="shade('#111')">黑底</button><button onclick="shade('#fff')">白底</button><button onclick="shade('#00ae85')">绿底</button><button onclick="box.close()">关闭</button>　透明层可切换底色 · 点图关闭 · 右键可另存</div><img></dialog>""").replace('box.onclick=()=>box.close()',"""function shade(c){box.querySelector('img').style.background=c}box.querySelector('img').onclick=()=>box.close()""")
s=s.replace('点击图片查看大图，再点关闭。','点击图片查看大图。RGBA 预览为灰底，打开后可切换黑白绿底。')
p.write_text(s,encoding='utf8')
exec(Path('l3verify.py').read_text('utf-8-sig'))
