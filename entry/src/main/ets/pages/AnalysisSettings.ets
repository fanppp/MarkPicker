import { CLOUD, MODE_LABELS, MODES, SCENARIOS } from '../analysis/Analyzer'
import { INK, MUTED } from './Theme'

@Component
export struct AnalysisSettings {
  @Link mode: number
  @Link scenario: number
  @Link models: string[]
  @Link model: string

  @Link delay: number
  @Link consented: boolean
  revoke: () => void = () => {}

  build() {
    Column({ space: 10 }) {
      Row() {
        Text('解析方式').fontWeight(FontWeight.Medium).fontColor(INK)
        Blank()
        Select(MODE_LABELS.map((s: string): SelectOption => ({ value: s })))
          .selected(this.mode).value(MODE_LABELS[this.mode])
          .onSelect((i: number) => { this.mode = i })
      }.width('100%')
      if (this.consented) {
        Row() {
          Text('已允许云端解析参考图').fontColor(MUTED).fontSize(13)
          Blank()
          Button('撤销授权').fontSize(13).backgroundColor(INK).onClick(() => { this.revoke() })
        }.width('100%')
      }
      if (MODES[this.mode] === CLOUD) {
        if (this.models.length > 0) {
          Text('火山网关 · 可选视觉模型 ' + this.models.length).width('100%').fontSize(13).fontColor(MUTED)
          Select(this.models.map((id: string): SelectOption => ({ value: id })))
            .width('100%').selected(this.models.indexOf(this.model)).value(this.model)
            .onSelect((i: number) => { this.model = this.models[i] })
        } else {
          Text('未同步火山配置，请连接开发机重新同步。').fontColor(MUTED).fontSize(14)
        }
      } else {
        Row() {
          Text('模拟数据 · 不联网').fontColor(MUTED).fontSize(13)
          Blank()
          Select(SCENARIOS.map((s: string): SelectOption => ({ value: s })))
            .selected(this.scenario).value(SCENARIOS[this.scenario]).onSelect((i: number) => { this.scenario = i })
        }.width('100%')
        Text('延迟 ' + this.delay + ' ms').fontSize(12).fontColor(MUTED)
        Slider({ value: this.delay, min: 0, max: 5000, step: 100 }).onChange((v: number) => { this.delay = v })
      }
    }.padding(16).backgroundColor(Color.White).borderRadius(18)
  }
}
