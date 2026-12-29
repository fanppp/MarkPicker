# MarkPicker

完整下载仓库并解压，双击 [research/index.html](research/index.html) 离线浏览。 [PPT](research/MarkPicker.pptx) · [PDF](research/MarkPicker.pdf) · [实验说明](research/)

使用 Node 22.23 执行 `node scripts/setup.mjs` 初始化本机配置并运行回归测试。

MarkPicker 是一款面向 HarmonyOS 手机的水印复刻应用。选一张带水印的参考图，提取可编辑的图层和排版参数，再将模板应用到自己的照片。已保存的结果可以离线换图和导出。

- [第一版项目总结](docs/第一版项目总结.md) 涵盖项目背景、方案选型、系统架构、真机复盘、模型测速与下一阶段计划。
- [开发与验证](docs/开发与验证.md) 包含网关配置、真机验收和回归测试。
- [产品需求文档](docs/PRD.md) 记录完整目标，部分能力仍在规划中。

## 首次运行

使用 DevEco Studio，目标 SDK 为 26.0.1，兼容版本为 6.1.1（API 24）。在新检出的仓库根目录运行以下 PowerShell 命令，已有本地配置时不会覆盖。

```powershell
if (!(Test-Path -LiteralPath build-profile.json5)) {
  Copy-Item -LiteralPath build-profile.example.json5 -Destination build-profile.json5
}
```

打开工程，同步依赖，配置本机调试签名，运行 entry 模块。根目录的 build-profile.json5 由本机维护，修改 SDK 或模块配置时请同步更新不含签名材料的样例。

首次体验可在右上角「设置」中选择 Mock。真实识别需要配置火山网关，按[调试配置](docs/开发与验证.md#火山网关调试配置)同步到手机。请勿提交密钥、证书或用户图片。

## 本地测试

使用 Node.js 22.23 或兼容版本运行，无需手机或云端凭据。

```powershell
foreach ($suite in 'analysis','template','workflow','gestures','history','upload') {
  node --no-warnings "tests/$suite.mjs"
  if ($LASTEXITCODE -ne 0) { throw "$suite failed" }
}
```
