import { image } from '@kit.ImageKit'
import { Box, Layer, MAX_TEXT, resizeText, Template } from '../domain/Template'
import { fit, textHit, move } from '../domain/Workflow'
import { INK, MINT, MUTED } from './Theme'

const PALETTE = ['#FFFFFF', '#111111', '#777777', '#D9C7AA', '#DA493E', '#FFC653', '#14816A', '#3577BF']
const HOLD_MS = 360
const TAP_SLOP = 7
const PICK_PADDING = 6
const BORDER_PAD = 4
const SLIDER_SCALE = 1000
const TABS = ['文字', '位置', '样式', '画布']

function label(l: Layer, index: number): string {
  const title = l.shape === 'text' ? l.text || '文字' :
    (l.shape === 'photo' || l.shape === 'ovalPhoto' ? '照片' : '图形')
  return (index + 1) + ' · ' + title.slice(0, 16)
}

@Component
export struct LiveEditor {
  @Link @Watch('onReset') draft: Template | undefined
  @Link @Watch('onPhotoChange') original: image.PixelMap | undefined
  @Link reference: image.PixelMap | undefined
  @State private comparingReference: boolean = false
  chooseReference: () => void = () => {}
  @Link boxes: Box[]
  @State private comparing: boolean = false
  @State private dragging: boolean = false
  private pointer: number = -1
  private downX: number = 0
  private downY: number = 0
  private candidate: number = -1
  private timer: number = -1
  @Link preview: image.PixelMap | undefined
  @State private selected: number = -1
  @State private tab: number = 0
  @State private active?: Layer = undefined
  @State private full: boolean = false
  changed: () => void = () => {}
  @State private areaWidth: number = 1
  @State private areaHeight: number = 1
  private startX: number = 0
  private startY: number = 0

  aboutToAppear(): void {
    this.onPhotoChange()
  }

  private onPhotoChange(): void {
    this.endGesture()
    this.comparing = false
    this.select(-1)
  }

  private onReset(): void {
    this.active = this.selected < 0 ? undefined : this.draft?.layers[this.selected]
  }

  private frame(): Box {
    return fit(this.areaWidth, this.areaHeight, this.draft?.aspect ?? 1)
  }

  private change(): void {
    if (this.draft && this.active) {
      this.draft.layers[this.selected] = this.active
    }
    this.changed()
  }

  private select(index: number): void {
    if (index < 0) {
      this.selected = -1
      this.active = undefined
      return
    }
    if (this.draft && index < this.draft.layers.length) {
      this.selected = index
      this.onReset()
      this.tab = this.draft.layers[index].shape === 'text' ? 0 : 1
    }
  }

  aboutToDisappear(): void {
    this.endGesture()
  }

  private endGesture(): void {
    clearTimeout(this.timer)
    this.pointer = -1
    this.dragging = false
  }

  private handleTouch(event: TouchEvent): void {
    if (this.full || this.comparing || event.type === TouchType.Cancel || event.touches.length > 1) {
      this.endGesture()
      return
    }
    const finger = event.changedTouches[0]
    if (!finger) {
      this.endGesture()
      return
    }
    const frame = this.frame()
    if (event.type === TouchType.Down) {
      this.endGesture()
      this.pointer = finger.id
      this.downX = finger.x
      this.downY = finger.y
      this.candidate = textHit(this.draft?.layers ?? [], this.boxes, frame, finger.x, finger.y, PICK_PADDING)
      if (this.candidate >= 0) {
        this.timer = setTimeout(() => {
          this.select(this.candidate)
          this.startX = this.active?.x ?? 0
          this.startY = this.active?.y ?? 0
          this.dragging = true
        }, HOLD_MS)
      }
      return
    }
    if (finger.id !== this.pointer) {
      return
    }
    const dx = finger.x - this.downX
    const dy = finger.y - this.downY
    if (event.type === TouchType.Up) {
      if (!this.dragging && Math.hypot(dx, dy) <= TAP_SLOP) {
        this.select(this.candidate)
      }
      this.endGesture()
    } else if (this.dragging && this.active && frame.width > 0 && frame.height > 0) {
      move(this.active, this.startX + dx / frame.width, this.startY + dy / frame.height)
      this.change()
    } else if (Math.hypot(dx, dy) > TAP_SLOP) {
      this.endGesture()
    }
  }

  private selectionFrame(): Box {
    const b = this.boxes[this.selected]
    const f = this.frame()
    if (!b) {
      return { x: 0, y: 0, width: 0, height: 0 }
    }
    return { x: f.x + b.x * f.width - BORDER_PAD, y: f.y + b.y * f.height - BORDER_PAD,
      width: b.width * f.width + BORDER_PAD * 2, height: b.height * f.height + BORDER_PAD * 2 }
  }
  private compare(event: TouchEvent, reference: boolean = false): void {
    if (event.type === TouchType.Down) {
      this.endGesture()
      this.comparingReference = reference
      this.comparing = true
    } else if (event.type === TouchType.Up || event.type === TouchType.Cancel) {
      this.comparing = false
    }
  }

  private displayedImage(): image.PixelMap | undefined {
    if (!this.comparing) {
      return this.preview
    }
    return this.comparingReference ? this.reference : this.original
  }

  private layer(): Layer {
    return this.active as Layer
  }

  @Builder
  private controls() {
    Column({ space: 4 }) {
      if (this.tab === 0 && this.layer().shape === 'text') {
        TextInput({ text: this.layer().text, placeholder: '编辑文字' }).maxLength(MAX_TEXT).height(38)
          .onChange((v: string) => { this.layer().text = v; this.change() })
        Adjustment({ title: '字号', value: this.layer().size, minValue: 0.001, maxValue: Math.max(0.2, this.layer().size),
          update: (v: number) => {
            resizeText(this.layer(), v)
            this.change()
          } })
        Row({ space: 6 }) {
          Button('粗体').fontSize(13).backgroundColor(this.layer().bold ? INK : MUTED)
            .onClick(() => { this.layer().bold = !this.layer().bold; this.change() })
          Button('斜体').fontSize(13).backgroundColor(this.layer().italic ? INK : MUTED)
            .onClick(() => { this.layer().italic = !this.layer().italic; this.change() })
          Select([{ value: '左对齐' }, { value: '居中' }, { value: '右对齐' }])
            .value(this.layer().align === 'left' ? '左对齐' : (this.layer().align === 'right' ? '右对齐' : '居中'))
            .onSelect((i: number) => { this.layer().align = ['left', 'center', 'right'][i]; this.change() })
          Select([{ value: '无衬线' }, { value: '衬线' }, { value: '等宽' }])
            .value(this.layer().family === 'serif' ? '衬线' : (this.layer().family === 'monospace' ? '等宽' : '无衬线'))
            .onSelect((i: number) => { this.layer().family = ['sans-serif', 'serif', 'monospace'][i]; this.change() })
        }
        Adjustment({ title: '字距', value: this.layer().tracking ?? 0, minValue: -0.2, maxValue: 2,
          update: (v: number) => { this.layer().tracking = v
            this.change()
          } })
      } else if (this.tab === 1) {
        Adjustment({ title: '水平', value: this.layer().x, minValue: 0, maxValue: 1 - this.layer().width,
          update: (v: number) => { move(this.layer(), v, this.layer().y)
            this.change()
          } })
        Adjustment({ title: '垂直', value: this.layer().y, minValue: 0, maxValue: 1 - this.layer().height,
          update: (v: number) => { move(this.layer(), this.layer().x, v)
            this.change()
          } })
        Adjustment({ title: '宽度', value: this.layer().width, minValue: 0.001, maxValue: 1 - this.layer().x,
          update: (v: number) => { this.layer().width = v
            this.change()
          } })
        Adjustment({ title: '高度', value: this.layer().height, minValue: 0.001, maxValue: 1 - this.layer().y,
          update: (v: number) => { this.layer().height = v
            this.change()
          } })
      } else if (this.tab === 2) {
        if (this.layer().shape !== 'photo' && this.layer().shape !== 'ovalPhoto') {
          Palette({ value: this.layer().color, update: (v: string) => { this.layer().color = v
          this.change()
        } })
        }
        Adjustment({ title: '不透明', value: this.layer().opacity, minValue: 0, maxValue: 1,
          update: (v: number) => { this.layer().opacity = v
            this.change()
          } })
        if (this.layer().shape === 'photo' || this.layer().shape === 'rect') {
          Adjustment({ title: '圆角', value: this.layer().radius, minValue: 0, maxValue: 0.5,
          update: (v: number) => { this.layer().radius = v
            this.change()
          } })
        }
      } else if (this.tab === 3) {
        Text('画布底色').fontColor(MUTED).fontSize(13)
        Palette({ value: this.draft?.background ?? '#FFFFFF', update: (v: string) => {
          if (this.draft) {
            this.draft.background = v
          }
          this.change()
        } })
      } else {
        Text('请选择一个文字图层').fontColor(MUTED)
      }
    }.width('100%')
  }

  build() {
    Column({ space: 8 }) {
      Stack({ alignContent: Alignment.TopEnd }) {
        Image(this.displayedImage()).width('100%').height('100%').objectFit(ImageFit.Contain)
          .onAreaChange((oldArea, area) => {
            this.areaWidth = Number(area.width)
            this.areaHeight = Number(area.height)
          })
          .onTouch((event: TouchEvent) => { this.handleTouch(event) })
        if (!this.full && !this.comparing && this.selected >= 0 && this.boxes[this.selected]) {
          Row()
            .width(this.selectionFrame().width).height(this.selectionFrame().height)
            .position({ x: this.selectionFrame().x, y: this.selectionFrame().y })
            .border({ color: this.dragging ? '#FFB832' : '#00F5B0', width: 2, radius: 4 })
            .backgroundColor(this.dragging ? '#33FFB832' : '#1100F5B0')
            .shadow({ radius: 3, color: '#99000000' })
            .hitTestBehavior(HitTestMode.None)
        }
        Row({ space: 6 }) {
          Button(this.full ? '编辑' : '大图').fontSize(12).height(32).backgroundColor('#AD21302C')
            .onClick(() => { this.endGesture(); this.full = !this.full })
          if (this.reference) {
            Text(this.comparing && this.comparingReference ? '参考图' : '按住看参考图')
              .fontSize(13).fontColor(Color.White).textAlign(TextAlign.Center)
              .width(102).height(36).borderRadius(18)
              .backgroundColor(this.comparing && this.comparingReference ? INK : '#AD21302C')
              .onTouch((event: TouchEvent) => { this.compare(event, true) })
          } else {
            Button('补选参考图').fontSize(13).height(36).backgroundColor('#AD21302C')
              .onClick(() => { this.chooseReference() })
          }
          Text(this.comparing && !this.comparingReference ? '原图' : '按住看原图')
            .fontSize(13).fontColor(Color.White).textAlign(TextAlign.Center)
            .width(90).height(36).borderRadius(18)
            .backgroundColor(this.comparing && !this.comparingReference ? INK : '#AD21302C')
            .onTouch((event: TouchEvent) => { this.compare(event) })
        }.margin(8)
      }.width('100%').layoutWeight(1).backgroundColor('#161D1C').borderRadius(12).clip(true)
      if (!this.full && this.draft) {
        Row({ space: 10 }) {
          Select(this.draft.layers.map((l: Layer, i: number): SelectOption => ({ value: label(l, i) })))
            .value(this.selected < 0 ? '选择图层' : label(this.draft.layers[this.selected], this.selected)).selected(this.selected)
            .onSelect((i: number) => { this.select(i) }).layoutWeight(1)
          Text(this.dragging ? '拖动中 · 松开定位' : '轻点选字 · 长按拖动').fontSize(12).fontColor(MUTED)
        }.width('100%')
        if (this.active) {
        Row({ space: 4 }) {
          ForEach(TABS, (title: string, i: number) => {
            Button(title).fontSize(14).height(32).layoutWeight(1).fontColor(this.tab === i ? Color.White : INK)
              .backgroundColor(this.tab === i ? INK : MINT).onClick(() => { this.tab = i })
          })
        }.width('100%')
        Scroll() {
          this.controls()
        }.height(164).width('100%').align(Alignment.Top)
        } else {
          Text('点击图片中的文字或从列表选择图层').height(204).fontSize(14).fontColor(MUTED)
        }
      }
    }.width('100%').height('100%')
  }
}



@Component
struct Adjustment {
  title: string = ''
  @Prop value: number = 0
  @Prop minValue: number = 0
  @Prop maxValue: number = 1
  update: (v: number) => void = () => {}

  build() {
    Row({ space: 8 }) {
      Text(this.title).fontSize(13).fontColor(INK).width(48)
      Slider({ value: Math.round(this.value * SLIDER_SCALE), min: Math.round(this.minValue * SLIDER_SCALE),
        max: Math.max(Math.round(this.minValue * SLIDER_SCALE) + 1, Math.round(this.maxValue * SLIDER_SCALE)), step: 1 })
        .enabled(this.maxValue > this.minValue)
        .layoutWeight(1).selectedColor(INK).blockSize({ width: 18, height: 18 })
        .onChange((n: number) => { this.update(Math.max(this.minValue, Math.min(n / SLIDER_SCALE, this.maxValue))) })
      Text((this.value * 100).toFixed(1) + '%').width(52).fontSize(12).fontColor(MUTED)
    }.height(36)
  }
}

@Component
struct Palette {
  @Prop value: string = '#FFFFFF'
  update: (v: string) => void = () => {}

  build() {
    Row({ space: 6 }) {
      ForEach(PALETTE, (hex: string) => {
        Circle().width(22).height(22).fill(hex).stroke(this.value === hex ? '#64CEAC' : '#DDDDDD')
          .strokeWidth(this.value === hex ? 3 : 1).onClick(() => { this.update(hex) })
      })
      TextInput({ text: this.value }).layoutWeight(1).height(34).padding(4).maxLength(7).fontSize(12)
        .onChange((v: string) => {
          if (/^#[0-9A-Fa-f]{6}$/.test(v)) {
            this.update(v)
          }
        })
    }.width('100%')
  }
}
