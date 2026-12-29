import { HistoryItem } from '../domain/Workflow'
import { INK, MINT, MUTED } from './Theme'

const TABS = ['选择历史', '提取历史', '我的模板']

@Component
export struct HistoryView {
  @Link references: HistoryItem[]
  @Link results: HistoryItem[]
  @Link names: string[]
  @State private tab: number = 0
  openItem: (item: HistoryItem) => void = () => {}
  deleteItem: (item: HistoryItem) => void = () => {}
  openSaved: (name: string) => void = () => {}
  deleteSaved: (name: string) => void = () => {}
  back: () => void = () => {}

  private confirm(item: HistoryItem): void {
    this.getUIContext().showAlertDialog({
      title: '删除这条历史？',
      message: item.mode ? '仅删除这次提取的参数，参考图和另存的模板保留。' :
        '移除本机保存的参考图副本，提取参数和相册原图保留。',
      primaryButton: { value: '取消', action: () => {} },
      secondaryButton: { value: '删除', action: () => { this.deleteItem(item) } }
    })
  }

  build() {
    Column({ space: 14 }) {
      Row() {
        Button('返回').fontColor(INK).backgroundColor(MINT).onClick(this.back)
        Blank()
        Text('历史管理').fontSize(22).fontColor(INK).fontWeight(FontWeight.Bold)
      }.width('100%')
      Row({ space: 4 }) {
        ForEach(TABS, (title: string, i: number) => {
          Button(title).layoutWeight(1).fontSize(14).backgroundColor(this.tab === i ? INK : MINT)
            .fontColor(this.tab === i ? Color.White : INK).onClick(() => { this.tab = i })
        })
      }.width('100%')
      if (this.tab === 2) {
        if (!this.names.length) {
          Text('编辑后另存的模板会出现在这里').fontColor(MUTED)
        }
        List({ space: 10 }) {
          ForEach(this.names, (name: string) => {
            ListItem() {
              Row() {
                Text(name).fontColor(INK).layoutWeight(1).onClick(() => { this.openSaved(name) })
                Button('删除').backgroundColor(Color.White).fontColor('#AB4638').onClick(() => { this.deleteSaved(name) })
              }.width('100%').padding(12).backgroundColor(Color.White).borderRadius(14)
            }
          }, (name: string) => name)
        }.layoutWeight(1)
      } else {
        Text(this.tab === 0 ? '仅保存参考图缩略副本，不记录你的目标照片。' : '打开已提取的参数，无需重新解析。')
          .fontColor(MUTED).fontSize(13)
        if (!(this.tab === 0 ? this.references : this.results).length) {
          Text('暂无记录').fontColor(MUTED).margin({ top: 48 })
        }
        List({ space: 10 }) {
          ForEach(this.tab === 0 ? this.references : this.results, (item: HistoryItem) => {
            ListItem() {
              Row({ space: 8 }) {
                Row({ space: 12 }) {
                  if (item.thumbnail) {
                    Image(item.thumbnail).width(64).height(76).objectFit(ImageFit.Cover).borderRadius(8)
                  } else {
                    Text('参数').fontColor(INK).padding(10).backgroundColor(MINT).borderRadius(8)
                  }
                  Column({ space: 6 }) {
                    Text(item.title).fontSize(15).fontWeight(FontWeight.Medium).fontColor(INK).maxLines(2)
                    Text(item.mode ? item.model : (this.results.some((v: HistoryItem) => v.reference === item.key) ?
                      '已有提取记录' : '待解析')).fontSize(12).fontColor(MUTED)
                    Text(new Date(item.time).toLocaleString()).fontSize(11).fontColor(MUTED)
                  }.alignItems(HorizontalAlign.Start).layoutWeight(1)
                }.layoutWeight(1).onClick(() => { this.openItem(item) })
                Button('删除').fontColor('#AB4638').backgroundColor(Color.White).fontSize(13)
                  .onClick(() => { this.confirm(item) })
              }.width('100%').backgroundColor(Color.White).borderRadius(14).padding(10)
            }
          }, (item: HistoryItem) => item.key + item.thumbnail + this.results.length)
        }.layoutWeight(1).width('100%')
      }
    }.width('100%').height('100%')
  }
}
