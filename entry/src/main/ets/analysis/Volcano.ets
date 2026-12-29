import { VOLCANO_DEEPSEEK_FLASH } from './Analyzer'
import { fileIo as fs } from '@kit.CoreFileKit'
import { preferences } from '@kit.ArkData'
import { common } from '@kit.AbilityKit'

interface Profile {
  endpoint: string
  token: string
  models: string[]
}

const DEFAULT_MODEL = VOLCANO_DEEPSEEK_FLASH
// Start with the new default on upgrade, then remember subsequent manual choices.
const CONSENT_ENDPOINT = 'referenceUploadConsent.v1'
const LAST_MODEL = 'lastModel.v2'

export class Volcano {
  private readonly settings: preferences.Preferences
  private readonly path: string

  constructor(context: common.Context) {
    this.path = context.cacheDir + '/volcano.json'
    this.settings = preferences.getPreferencesSync(context, { name: 'volcano_settings' })
  }

  read(): Profile {
    const data = JSON.parse(fs.readTextSync(this.path)) as Profile
    if (!/^https:\/\/[a-zA-Z0-9.-]+\.(volceapi\.com|volces\.com)\/[a-zA-Z0-9/_-]+$/.test(data.endpoint) ||
      !data.token || !Array.isArray(data.models) || !data.models.length) {
      throw new Error('火山网关配置不可用')
    }
    return data
  }

  hasConsent(endpoint: string): boolean {
    return endpoint.length > 0 && this.settings.getSync(CONSENT_ENDPOINT, '') === endpoint
  }

  async setConsent(endpoint: string): Promise<void> {
    this.settings.putSync(CONSENT_ENDPOINT, endpoint)
    await this.settings.flush()
  }

  selected(models: string[]): string {
    const last = this.settings.getSync(LAST_MODEL, '') as string
    if (models.includes(last)) {
      return last
    }
    return models.includes(DEFAULT_MODEL) ? DEFAULT_MODEL : models[0]
  }

  async remember(model: string): Promise<void> {
    this.settings.putSync(LAST_MODEL, model)
    await this.settings.flush()
  }
}
