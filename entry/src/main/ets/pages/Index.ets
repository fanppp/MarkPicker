import { Volcano } from '../analysis/Volcano'
import { layoutPhoto } from '../domain/PhotoLayout'
import { AnalysisSettings } from './AnalysisSettings'
import { INK, MINT, MUTED } from './Theme'
import { Session } from '../analysis/Session'
import { image } from '@kit.ImageKit'
import { common } from '@kit.AbilityKit'
import { analyzer, CLOUD, Config, DEADLINE_SECONDS, decode, MODES, REVIEW, SCENARIOS } from '../analysis/Analyzer'
import { Entry, Library } from '../domain/Library'
import { Box, conflictingFooter, Layer, positionLabel, styleLabel, Template } from '../domain/Template'
import { encodeReference, EXPORT_EDGE, Photo, pick, save } from '../media/Photos'
import { render, verifyFooter } from '../media/Renderer'

import { History } from '../media/History'
import { HistoryItem, latestFor } from '../domain/Workflow'
import { HistoryView } from './HistoryView'
import { LiveEditor } from './LiveEditor'

const FRAME_MS = 32
const PREVIEW_EDGE = 960
const MOCK_DELAY = 600
const SECOND = 1000
enum Stage { Compress, Upload, Waiting, Validate, Preview }
const STEPS = ['压缩参考图', '发送请求', '等待云端响应', '校验水印模板', '生成预览']
const MAX_NAME = 36

@Entry
@Component
struct Index {
  @State private mode: number = 0
  @State private scenario: number = 0
  @State private models: string[] = []
  @State @Watch('rememberModel') private model: string = ''
  private volcano?: Volcano
  @State private consented: boolean = false
  @State private delay: number = MOCK_DELAY
  @State private busy: boolean = false
  @State private elapsed: number = 0
  @State private step: number = 0
  @State private detail: string = ''
  private timer: number = -1
  @State private exporting: boolean = false
  @State private note: string = '选择参考图，或从模板库开始。'
  @State private reference?: image.PixelMap = undefined
  private history?: History
  private referenceKey: string = ''
  private resultKey: string = ''
  @State private details: boolean = false
  private baseline: string = ''
  private layoutSource: string = ''
  private edited: boolean = false
  private redraw: number = -1
  @State private picking: boolean = false
  @State private editing: boolean = false
  @State private settings: boolean = false
  @State private naming: boolean = false
  @State private showHistory: boolean = false
  @State private references: HistoryItem[] = []
  @State private results: HistoryItem[] = []
  @State private comparison?: image.PixelMap = undefined
  @State private original?: image.PixelMap = undefined
  @State private boxes: Box[] = []
  @State private preview?: image.PixelMap = undefined
  @State private current?: Template = undefined
  @State private origin: string = CLOUD
  @State private names: string[] = []
  @State private name: string = ''
  private library?: Library
  private photo?: Photo

  private session: Session = new Session()


  private async rememberModel(): Promise<void> {
    try {
      await this.volcano?.remember(this.model)
    } catch {
      this.note = '模型仅在本次使用时生效。'
    }
  }

  aboutToAppear(): void {
    try {
      const context = this.getUIContext().getHostContext() as common.Context
      this.volcano = new Volcano(context.getApplicationContext())
      const profile = this.volcano.read()
      this.models = profile.models
      this.consented = this.volcano.hasConsent(profile.endpoint)
      this.model = this.volcano.selected(this.models)
    } catch {
      this.note = '未加载火山配置，仍可使用模拟解析和本机模板。'
    }
    try {
      this.history = new History(this.getUIContext().getHostContext() as common.Context)
      this.reloadHistory()
      this.library = new Library(this.getUIContext().getHostContext() as common.Context)
      this.names = this.library.names()
    } catch {
      this.note = '本机模板库暂不可用。'
    }
  }

  aboutToDisappear(): void {
    this.cancel()
    this.clearTarget()
    this.volcano = undefined
  }

  private cancel(): void {
    clearInterval(this.timer)
    this.session.cancel()
    this.busy = false
  }

  private reloadHistory(): void {
    this.references = this.history?.list(false) ?? []
    this.results = this.history?.list(true) ?? []
  }

  private clearTarget(): void {
    this.photo = undefined
    this.original = undefined
    this.comparison = undefined
    this.boxes = []
    this.preview = undefined
    this.editing = false
    this.naming = false
    clearTimeout(this.redraw)
    this.redraw = -1
  }

  private selectReference(pixels: image.PixelMap | undefined, key: string, result?: HistoryItem): void {
    this.clearTarget()
    this.reference = pixels
    this.details = false
    this.resultKey = ''
    this.referenceKey = key
    this.current = undefined
    this.baseline = ''
    this.note = '点击解析，提取文字、位置与样式。'
    const cached = result ?? (key ? latestFor(this.results, key, MODES[this.mode]) : undefined)
    if (cached && this.history) {
      try {
        this.load({ name: '', mode: cached.mode, template: this.history.read(cached) })
        this.resultKey = cached.key
        this.note = '已复用提取结果 · ' + cached.model
      } catch {
        this.note = '历史参数不可用，请重新解析。'
      }
    }
  }

  private async choose(isReference: boolean): Promise<void> {
    if (this.picking || this.busy) {
      return
    }
    const id = this.session.start()
    this.picking = true
    try {
      const result = await pick(isReference)
      if (!result || !this.session.owns(id)) {
        return
      }
      if (isReference) {
        let key = ''
        try {
          key = await this.history?.remember(result.pixels) ?? ''
          this.reloadHistory()
        } catch {
          key = ''
        }
        if (this.session.owns(id)) {
          this.selectReference(result.pixels, key)
          if (!key) {
            this.note = '参考图已加载，未能保存选择历史。'
          }
        }
      } else if (this.current) {
        const source = this.edited ? JSON.stringify(this.current) : this.layoutSource
        const size = result.pixels.getImageInfoSync().size
        this.current = layoutPhoto(source, size.width, size.height)
        this.layoutSource = source
        this.edited = false
        this.photo = result
        this.original = result.pixels
        this.note = ''
        if (!this.editing) {
          this.comparison = this.reference
        }
        this.editing = true
        this.refresh()
      }
    } catch {
      this.note = '读取失败，请选择可用的本地照片。'
    } finally {
      this.picking = false
    }
  }

  private async openHistory(item: HistoryItem): Promise<void> {
    if (!this.history || this.picking) {
      return
    }
    this.picking = true
    try {
      const pixels = item.thumbnail ? await this.history.photo(item.reference) : undefined
      this.selectReference(pixels, item.reference, item.mode ? item : undefined)
      this.showHistory = false
    } catch {
      if (item.mode) {
        this.selectReference(undefined, item.reference, item)
        this.showHistory = false
      } else {
        this.toast('参考图暂不可用。')
      }
    } finally {
      this.picking = false
    }
  }

  private deleteHistory(item: HistoryItem): void {
    try {
      this.history?.remove(item)
      this.reloadHistory()
      if (!item.mode && item.reference === this.referenceKey) {
        this.reference = undefined
        this.referenceKey = ''
      }
      if (item.key === this.resultKey || (!this.reference && !this.current)) {
        this.current = undefined
        this.note = '已删除历史记录。'
      }
    } catch {
      this.toast('删除失败。')
    }
  }

  private toast(text: string): void {
    this.getUIContext().getPromptAction().showToast({ message: text })
  }

  private schedule(): void {
    this.edited = true
    if (this.redraw < 0) {
      this.redraw = setTimeout(() => {
        this.redraw = -1
        this.refresh()
      }, FRAME_MS)
    }
  }

  private refresh(): void {
    if (this.current && this.photo) {
      try {
        const boxes: Box[] = []
        this.preview = render(this.current, this.photo, PREVIEW_EDGE, boxes)
        this.boxes = boxes
      } catch {
        this.preview = undefined
        this.note = '无法绘制，请检查模板。'
      }
    }
  }

  private load(item: Entry): void {
    this.cancel()
    if (item.mode === CLOUD && !item.name) {
      try {
        if (this.reference) {
          verifyFooter(item.template, this.reference)
        } else {
          const conflict = conflictingFooter(item.template)
          if (conflict) {
            conflict.color = item.template.background
          }
        }
      } catch {
        // Keep the parsed template if the optional reference sample is unavailable.
      }
    }
    this.current = item.template
    this.baseline = JSON.stringify(item.template)
    this.layoutSource = this.baseline
    this.edited = false
    this.origin = item.mode
    this.name = ''
    this.note = '参数已就绪，选择照片即可应用。'
  }

  private async openSaved(name: string): Promise<void> {
    try {
      if (this.library) {
        const item = this.library.read(name)
        this.picking = true
        let pixels: image.PixelMap | undefined = undefined
        try {
          if (item.reference && this.history) {
            pixels = await this.history.photo(item.reference)
          }
        } catch {
          pixels = undefined
        }
        this.clearTarget()
        this.reference = pixels
        this.referenceKey = pixels ? item.reference ?? '' : ''
        this.resultKey = ''
        this.load(item)
        this.showHistory = false
      }
    } catch {
      this.toast('模板不可用。')
    } finally {
      this.picking = false
    }
  }

  onBackPress(): boolean {
    if (this.details) {
      this.details = false
    } else if (this.busy) {
      this.cancel()
      this.note = '已取消。'
    } else if (this.showHistory) {
      this.showHistory = false
    } else if (this.settings) {
      this.settings = false
    } else if (this.naming) {
      this.naming = false
    } else if (this.editing) {
      this.clearTarget()
    } else {
      return false
    }
    return true
  }

  private confirmAnalysis(): void {
    if (MODES[this.mode] !== CLOUD) {
      this.runAnalysis()
      return
    }
    if (!this.reference || !this.models.includes(this.model)) {
      this.note = this.reference ? '请先同步火山网关配置。' : '请选择参考图。'
      return
    }
    try {
      const endpoint = this.volcano?.read().endpoint ?? ''
      if (!endpoint) {
        this.note = '请先同步火山网关配置。'
        return
      }
      this.consented = this.volcano?.hasConsent(endpoint) ?? false
      if (this.consented) {
        this.runAnalysis(endpoint)
        return
      }
      this.getUIContext().showAlertDialog({
        title: '允许云端解析参考图？',
        message: '点击解析时，将向火山网关发送压缩后的参考图和识别指令。画面中的文字和人物仍可见。你的目标照片留在本机。\n\n同一网关只确认一次，可在设置中撤销。\n' + endpoint,
        primaryButton: { value: '取消', action: () => {} },
        secondaryButton: { value: '同意并记住', action: () => { this.authorize(endpoint) } }
      })
    } catch {
      this.note = '无法读取网关配置，请重新同步。'
    }
  }

  private async authorize(endpoint: string): Promise<void> {
    if (!this.volcano) {
      return
    }
    try {
      await this.volcano.setConsent(endpoint)
      this.consented = endpoint.length > 0
      if (this.consented) {
        this.runAnalysis(endpoint)
      } else {
        this.note = '已撤销授权，下次云端解析前将重新确认。'
      }
    } catch {
      this.note = '授权设置未保存，请重试。'
    }
  }

  private async pickComparison(): Promise<void> {
    this.picking = true
    try {
      const selected = await pick(true)
      if (selected && this.editing) {
        this.comparison = selected.pixels
      }
    } catch {
      this.note = '读取参考图失败。'
    } finally {
      this.picking = false
    }
  }

  private async runAnalysis(approvedEndpoint: string = ''): Promise<void> {
    const id = this.session.start()
    const mode = MODES[this.mode]
    const config: Config = { endpoint: '', token: '', model: this.model,
      scenario: this.scenario, delay: this.delay }
    this.busy = true
    this.elapsed = 0
    this.step = Stage.Compress
    this.detail = ''
    const started = Date.now()
    this.timer = setInterval(() => {
      if (!this.session.owns(id)) {
        return
      }
      this.elapsed = Math.floor((Date.now() - started) / SECOND)
      if (this.elapsed >= DEADLINE_SECONDS) {
        this.note = STEPS[this.step] + '超时，请检查网络或换一个模型重试。'
        this.cancel()
      }
    }, SECOND)
    try {
      if (mode === CLOUD && this.volcano) {
        const profile = this.volcano.read()
        if (profile.endpoint !== approvedEndpoint || !this.volcano.hasConsent(profile.endpoint)) {
          this.note = '网关或授权已更改，请重新点击解析。'
          return
        }
        config.endpoint = profile.endpoint
        config.token = profile.token
      }
      const service = analyzer(mode, config)
      this.session.attach(service)
      let input = ''
      if (mode === CLOUD) {
        if (!this.reference) {
          throw new Error('请选择参考图。')
        }
        const upload = await encodeReference(this.reference)
        if (!this.session.owns(id)) {
          return
        }
        input = upload.base64
        this.detail = 'JPEG ' + Math.ceil(upload.bytes / 1024) + ' KiB'
      }
      this.step = Stage.Upload
      const summary = this.detail
      const requestStart = Date.now()
      const raw = await service.analyze(input, (percent: number) => {
        if (!this.session.owns(id) || this.step !== Stage.Upload) {
          return
        }
        this.detail = summary + ' · 上传 ' + percent + '%'
        if (percent === 100) {
          this.step = Stage.Waiting
        }
      })
      if (!this.session.owns(id)) {
        return
      }
      const requestSeconds = ((Date.now() - requestStart) / SECOND).toFixed(1)
      this.step = Stage.Validate
      const size = this.reference?.getImageInfoSync().size
      const result = decode(raw, mode === CLOUD && size ? size.width / size.height : undefined)
      this.step = Stage.Preview
      this.load({ name: '', mode, template: result })
      if (mode === CLOUD && (!this.photo || this.preview)) {
        this.note = '解析完成 · ' + summary + ' · ' + ((Date.now() - started) / SECOND).toFixed(1) + ' 秒（含网络请求 ' + requestSeconds + ' 秒）'
      }
      try {
        this.resultKey = this.history?.add(this.referenceKey, mode, mode === CLOUD ? this.model : '模拟 · ' + SCENARIOS[config.scenario], result) ?? ''
        this.reloadHistory()
      } catch {
        this.note = '已提取，未能保存历史。仍可直接应用。'
      }
      if (mode !== CLOUD && SCENARIOS[config.scenario] === REVIEW) {
        this.note = '模拟低置信度，请核对底栏文案。'
      }
    } catch (err) {
      if (this.session.owns(id)) {
        const message = (err as Error).message ?? ''
        this.note = /^(云侧请求失败|压缩后仍|模拟超时|未识别|模板|请填写)/.test(message) ?
          message : STEPS[this.step] + '失败。' + (this.step === Stage.Validate ? '模型未返回有效模板，请换模型重试。' : '请检查网络或重试。')
      }
    } finally {
      if (this.session.owns(id)) {
        this.cancel()
      }
    }
  }

  private async store(): Promise<void> {
    if (!this.current || !this.library) {
      return
    }
    try {
      await this.library.add({ name: this.name.trim(), mode: this.origin, template: this.current, reference: this.referenceKey })
      this.names = this.library.names()
      this.naming = false
      this.note = '已存入本机模板库。'
    } catch {
      this.note = '保存失败，请检查名称是否为空、重复或模板过大。'
    }
  }

  private async remove(name: string): Promise<void> {
    try {
      await this.library?.remove(name)
      this.names = this.library?.names() ?? []
    } catch {
      this.note = '删除失败。'
    }
  }

  private async output(): Promise<void> {
    if (!this.photo || !this.current || this.exporting) {
      return
    }
    this.exporting = true
    try {
      const pixels = render(this.current, this.photo, EXPORT_EDGE)
      try {
        await save(this.getUIContext().getHostContext() as common.Context, pixels)
        this.note = '已另存到相册。'
      } finally {
        await pixels.release()
      }
    } catch {
      this.note = '导出失败，请检查存储空间和权限。'
    } finally {
      this.exporting = false
    }
  }

  @Builder
  private home() {
    Column({ space: 14 }) {
      Row({ space: 6 }) {
        Text('MarkPicker').fontSize(25).fontColor(INK).fontWeight(FontWeight.Bold)
        Blank()
        Button('历史').fontSize(14).fontColor(INK).backgroundColor(MINT)
          .onClick(() => { this.settings = false; this.showHistory = true })
        Button(this.settings ? '完成' : '设置').fontSize(14).fontColor(INK).backgroundColor(MINT)
          .onClick(() => { this.settings = !this.settings })
      }.width('100%').enabled(!this.busy)
      if (this.settings) {
        AnalysisSettings({ mode: $mode, scenario: $scenario, models: $models, model: $model, delay: $delay,
          consented: $consented, revoke: () => { this.authorize('') } })
      }
      Stack({ alignContent: Alignment.BottomEnd }) {
        if (this.reference) {
          Image(this.reference).width('100%').height('100%').objectFit(ImageFit.Contain)
          Button('更换参考图').backgroundColor('#A021302C').fontSize(13).margin(10)
            .onClick(() => { this.choose(true) })
        } else {
          Column({ space: 14 }) {
            Text('＋').fontSize(42).fontColor(INK).backgroundColor(MINT).textAlign(TextAlign.Center)
              .width(72).height(72).borderRadius(36)
            Text(this.current ? '选择新的参考图' : '选择参考图').fontWeight(FontWeight.Medium).fontSize(22).fontColor(INK)
            Text(this.current ? '已读取本地参数，无需原图' : '先提取水印，再应用到你的照片').fontSize(14).fontColor(MUTED)
          }.width('100%').height('100%').justifyContent(FlexAlign.Center).onClick(() => { this.choose(true) })
        }
      }.layoutWeight(1).width('100%').borderRadius(18).clip(true).enabled(!this.busy)
        .backgroundColor(this.reference ? '#17211E' : Color.White)
      if (this.busy) {
        Row({ space: 8 }) {
          LoadingProgress().width(22).height(22).color(INK)
          Text(MODES[this.mode] === CLOUD ? STEPS[this.step] : '正在模拟解析').layoutWeight(1).fontColor(INK)
          Text(this.elapsed + ' / ' + DEADLINE_SECONDS + ' 秒').fontColor(MUTED)
        }.width('100%')
        Text(this.detail || '压缩 → 上传 → 云端响应 → 校验 → 预览').fontSize(13).fontColor(MUTED)
        Button('取消解析').width('100%').backgroundColor(INK).onClick(() => { this.onBackPress() })
      } else {
        if (this.current) {
          Row({ space: 6 }) {
          Text((this.origin === CLOUD ? '' : '模拟数据 · ') + (this.current.types?.join(' · ') || '水印模板') +
            '  /  ' + this.current.layers.length + ' 层').fontColor(INK).fontWeight(FontWeight.Medium).layoutWeight(1).maxLines(2)
            Button('查看参数').fontSize(13).backgroundColor(MINT).fontColor(INK)
              .onClick(() => { this.details = true })
          }.width('100%')
        }
        Text(this.note).fontSize(14).fontColor(MUTED).textAlign(TextAlign.Center)
        Row({ space: 8 }) {
          if (this.reference || (!this.current && MODES[this.mode] !== CLOUD)) {
            Button(this.current ? '重新解析' : '解析水印').height(48).layoutWeight(1)
              .fontColor(this.current ? INK : Color.White).backgroundColor(this.current ? MINT : INK)
              .onClick(() => { this.settings = false; this.confirmAnalysis() })
          }
          if (this.current) {
            Button('选照片并应用').height(48).layoutWeight(1.5).backgroundColor(INK).onClick(() => { this.choose(false) })
          } else if (!this.reference && MODES[this.mode] === CLOUD) {
            Button('从相册选择').height(48).layoutWeight(1).backgroundColor(INK).onClick(() => { this.choose(true) })
          }
        }.width('100%')
      }
    }.height('100%')
  }

  @Builder
  private workspace() {
    Column({ space: 8 }) {
      Row({ space: 6 }) {
        Button('返回').fontSize(14).backgroundColor(MINT).fontColor(INK).onClick(() => { this.onBackPress() })
        Button('换图').fontSize(14).backgroundColor(MINT).fontColor(INK).onClick(() => { this.choose(false) })
        Blank()
        Button('重置').fontSize(14).backgroundColor(MINT).fontColor(INK).onClick(() => {
          if (!this.photo) {
            return
          }
          const size = this.photo.pixels.getImageInfoSync().size
          this.current = layoutPhoto(this.baseline, size.width, size.height)
          this.layoutSource = this.baseline
          this.edited = false
          this.refresh()
        })
        Button('存模板').fontSize(14).backgroundColor(INK).onClick(() => { this.naming = !this.naming })
      }.width('100%')
      if (this.naming) {
        Row({ space: 6 }) {
          TextInput({ text: this.name, placeholder: '模板名称' }).maxLength(MAX_NAME).layoutWeight(1)
            .onChange((v: string) => { this.name = v })
          Button('另存').backgroundColor(INK).onClick(() => { this.store() })
        }
      }
      LiveEditor({ draft: $current, preview: $preview, original: $original, reference: $comparison, boxes: $boxes,
        chooseReference: () => { this.pickComparison() }, changed: () => { this.schedule() } }).layoutWeight(1)
      if (this.note || this.origin !== CLOUD) {
        Text((this.origin !== CLOUD ? '模拟数据  ' : '') + this.note).fontSize(12).fontColor(MUTED)
      }
      SaveButton({ icon: SaveIconStyle.FULL_FILLED, text: SaveDescription.SAVE_IMAGE,
        buttonType: ButtonType.Capsule }).backgroundColor(INK).height(44).width('100%')
        .onClick((event, result) => {
          if (result === SaveButtonOnClickResult.SUCCESS) {
            this.output()
          } else {
            this.note = '未获得保存授权。'
          }
        })
    }.height('100%')
  }

  @Builder
  private report() {
    Column({ space: 12 }) {
      Row() {
        Button('返回').backgroundColor(MINT).fontColor(INK).onClick(() => { this.details = false })
        Blank()
        Text('提取参数').fontSize(20).fontColor(INK).fontWeight(FontWeight.Bold)
      }.width('100%')
      Text('底色 ' + this.current?.background + ' · 坐标相对画布，字号按导出尺寸估算')
        .fontColor(MUTED).fontSize(13)
      List({ space: 10 }) {
        ForEach(this.current?.layers ?? [], (l: Layer, i: number) => {
          ListItem() {
            Column({ space: 6 }) {
              Text((i + 1) + '  ' + (l.shape === 'text' ? l.text :
                (l.shape === 'photo' || l.shape === 'ovalPhoto' ? '照片窗口' : '装饰 ' + l.color)))
                .fontWeight(FontWeight.Medium).fontColor(INK)
              Text(positionLabel(l)).fontSize(12).fontColor(MUTED)
              if (l.shape === 'text') {
                Text(styleLabel(l, Math.round(EXPORT_EDGE * Math.min(1, this.current?.aspect ?? 1,
                  1 / (this.current?.aspect ?? 1))))).fontColor(MUTED).fontSize(13)
              }
            }.alignItems(HorizontalAlign.Start).width('100%').padding(14).backgroundColor(Color.White).borderRadius(14)
          }
        }, (l: Layer, i: number) => i.toString())
      }.layoutWeight(1)
      Button('选照片并应用').width('100%').backgroundColor(INK)
        .onClick(() => { this.details = false; this.choose(false) })
    }.height('100%')
  }

  build() {
    Column() {
      if (this.details) {
        this.report()
      } else if (this.showHistory) {
        HistoryView({ references: $references, results: $results, names: $names,
          back: () => { this.showHistory = false },
          openItem: (item: HistoryItem) => { this.openHistory(item) },
          deleteItem: (item: HistoryItem) => { this.deleteHistory(item) },
          openSaved: (name: string) => { this.openSaved(name) },
          deleteSaved: (name: string) => {
            this.getUIContext().showAlertDialog({ title: '删除模板？', message: name,
              primaryButton: { value: '取消', action: () => {} },
              secondaryButton: { value: '删除', action: () => { this.remove(name) } } })
          }
        })
      } else if (this.editing) {
        this.workspace()
      } else {
        this.home()
      }
    }.width('100%').height('100%').padding({ top: 48, bottom: 30, left: 14, right: 14 })
      .backgroundColor('#F3F6F4').enabled(!this.exporting && !this.picking)
  }
}
