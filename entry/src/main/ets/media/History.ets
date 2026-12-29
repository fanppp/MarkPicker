import { common } from '@kit.AbilityKit'
import { fileIo as fs, fileUri } from '@kit.CoreFileKit'
import { cryptoFramework } from '@kit.CryptoArchitectureKit'
import { image } from '@kit.ImageKit'
import { HistoryItem } from '../domain/Workflow'
import { parseTemplate, Template } from '../domain/Template'

const PHOTO = 'ref-'
const RESULT = 'result-'
const RECORD = '.json'
const JPEG = '.jpg'
const QUALITY = 92

function commit(path: string, data: ArrayBuffer | string): void {
  const temp = path + '.part'
  const file = fs.openSync(temp, fs.OpenMode.CREATE | fs.OpenMode.WRITE_ONLY | fs.OpenMode.TRUNC)
  try {
    fs.writeSync(file.fd, data)
  } finally {
    fs.closeSync(file)
  }
  fs.renameSync(temp, path)
}

export class History {
  private readonly folder: string

  constructor(context: common.Context) {
    this.folder = context.filesDir + '/mark-history/'
    if (!fs.accessSync(this.folder)) {
      fs.mkdirSync(this.folder, true)
    }
  }

  private photoPath(key: string): string {
    if (!/^ref-[0-9a-f]{64}$/.test(key)) {
      throw new Error('无效的参考图编号')
    }
    return this.folder + key + JPEG
  }

  private recordPath(key: string): string {
    if (!/^(ref-[0-9a-f]{64}|result-[0-9]+)$/.test(key)) {
      throw new Error('无效的历史编号')
    }
    return this.folder + key + RECORD
  }

  list(results: boolean): HistoryItem[] {
    const items: HistoryItem[] = []
    const prefix = results ? RESULT : PHOTO
    for (const filename of fs.listFileSync(this.folder)) {
      if (!filename.startsWith(prefix) || !filename.endsWith(RECORD)) {
        continue
      }
      try {
        const item = JSON.parse(fs.readTextSync(this.folder + filename)) as HistoryItem
        if (item.key + RECORD !== filename) {
          continue
        }
        if (item.reference && fs.accessSync(this.photoPath(item.reference))) {
          item.thumbnail = fileUri.getUriFromPath(this.photoPath(item.reference))
        }
        items.push(item)
      } catch {
        // A damaged entry must not hide other history.
        continue
      }
    }
    return items.sort((a: HistoryItem, b: HistoryItem) => b.time - a.time)
  }

  async remember(pixels: image.PixelMap): Promise<string> {
    const packer = image.createImagePacker()
    try {
      const jpeg = await packer.packToData(pixels, { format: 'image/jpeg', quality: QUALITY, needsPackProperties: false })
      const md = cryptoFramework.createMd('SHA256')
      await md.update({ data: new Uint8Array(jpeg) })
      const digest = await md.digest()
      let key = PHOTO
      for (const b of digest.data) {
        key += b.toString(16).padStart(2, '0')
      }
      const path = this.photoPath(key)
      if (!fs.accessSync(path)) {
        commit(path, jpeg)
      }
      const size = pixels.getImageInfoSync().size
      const item: HistoryItem = { key, reference: key, time: Date.now(), mode: '', model: '',
        title: '参考图 · ' + size.width + ' × ' + size.height, thumbnail: '' }
      commit(this.recordPath(key), JSON.stringify(item))
      return key
    } finally {
      await packer.release()
    }
  }

  async photo(key: string): Promise<image.PixelMap> {
    const source = image.createImageSource(this.photoPath(key))
    try {
      return await source.createPixelMap()
    } finally {
      await source.release()
    }
  }

  add(reference: string, mode: string, model: string, template: Template): string {
    const time = Date.now()
    const key = RESULT + time
    const item: HistoryItem = { key, reference, time, mode, model, thumbnail: '',
      title: template.types?.join(' · ') || '水印模板', }
    const raw = JSON.stringify(template)
    parseTemplate(raw)
    commit(this.folder + key + '.template', raw)
    commit(this.recordPath(key), JSON.stringify(item))
    return key
  }

  read(item: HistoryItem): Template {
    this.recordPath(item.key)
    return parseTemplate(fs.readTextSync(this.folder + item.key + '.template'))
  }

  remove(item: HistoryItem): void {
    const record = this.recordPath(item.key)
    const asset = item.key.startsWith(PHOTO) ? this.photoPath(item.key) : this.folder + item.key + '.template'
    if (fs.accessSync(asset)) {
      fs.unlinkSync(asset)
    }
    fs.unlinkSync(record)
  }
}
