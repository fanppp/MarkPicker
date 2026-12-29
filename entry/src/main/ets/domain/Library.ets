import { preferences } from '@kit.ArkData'
import { common } from '@kit.AbilityKit'
import { parseTemplate, Template } from './Template'

export interface Entry {
  name: string
  mode: string
  template: Template
  reference?: string
}

export class Library {
  private db: preferences.Preferences

  constructor(context: common.Context) {
    this.db = preferences.getPreferencesSync(context, { name: 'markpicker_v1' })
  }

  names(): string[] {
    return Object.keys(this.db.getAllSync()).sort()
  }

  read(name: string): Entry {
    const item = JSON.parse(this.db.getSync(name, '') as string) as Entry
    item.template = parseTemplate(JSON.stringify(item.template))
    return item
  }

  async add(item: Entry): Promise<void> {
    if (!item.name.trim() || this.db.hasSync(item.name)) {
      throw new Error('请输入未使用的模板名')
    }
    parseTemplate(JSON.stringify(item.template))
    this.db.putSync(item.name, JSON.stringify(item))
    await this.db.flush()
  }

  async remove(name: string): Promise<void> {
    this.db.deleteSync(name)
    await this.db.flush()
  }
}
