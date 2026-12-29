# 水印复刻实验
完整解压后双击 index.html，无需服务器、联网或密钥。GitHub 文件页仅展示源码。

MP_GT 包含 162 张样本（含 14 张负样本）、标注、过程图和结果。区域使用 GT，未训练检测器。148 张正样本的 AI 视觉初评可在复核页按等级筛选。合成样本的软掩膜重叠度与整图主观评级分别统计。

## 复算区域指标
在此目录使用 Python 3.11 创建独立环境，执行以下 PowerShell 命令。最后一步会更新 MP_GT/合成区域重叠度.csv。
```
python -m venv .venv
.venv/Scripts/python -m pip install numpy pillow
.venv/Scripts/python mp_routes_validate.py
```
## 实验源码
gt_build.py 与 gt_export.py 构建标注集。mp_routes_ocr、fonts、seg、compose、final、ui 分别处理文字识别、字体、分离、合成及展示。MP_TextEditResults 保存改字结果。MPbounds 保存局部和整图探索记录及脚本。

历史推理脚本为研究存档，完整重新推理另需本机字体、第三方源码和模型权重（包括 RapidOCR、BiRefNet、DiffMatte、Qwen、TextCtrl），按对应脚本中的相对路径放置。未打包模型环境。请在副本运行，避免覆盖归档结果。外部资料链接需联网。
