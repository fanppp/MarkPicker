import { recognize, RECOGNITION_PROMPT } from './Recognition'

import { http } from '@kit.NetworkKit'
import { sample, Template } from '../domain/Template'

export const decode = recognize
export const VOLCANO_DEEPSEEK_FLASH = 'volcengine/deepseek-v4.1-flash'
export const CLOUD = 'cloud_vlm'
export const DEVICE = 'device_vlm'
export const SMALL = 'small_model'
export const REVIEW = '待确认'
const OVAL = '椭圆窗口'
export const SCENARIOS = ['底栏', OVAL, '无水印', REVIEW, '超时', '非法输出']
export const DEADLINE_SECONDS = 60
const TIMEOUT_MS = DEADLINE_SECONDS * 1000
const CONNECT_MS = 10000
export interface Config {
  endpoint: string
  token: string
  model: string
  scenario: number
  delay: number
}

interface Message { content: string }
interface Choice { message: Message }
interface Reply { choices: Choice[] }

interface Picture { url: string }
interface Part { type: string; text?: string; image_url?: Picture }
interface UserMessage { role: string; content: Part[] }
interface Thinking { type: string }
interface RequestBody { model: string; messages: UserMessage[]; thinking?: Thinking }

export interface Analyzer {
  analyze(reference: string, progress?: (percent: number) => void): Promise<string>
  cancel(): void
}

class Gateway implements Analyzer {
  private client?: http.HttpRequest
  private config: Config

  constructor(config: Config) {
    this.config = config
  }

  async analyze(reference: string, progress?: (percent: number) => void): Promise<string> {
    const client = http.createHttp()
    this.client = client
    try {
      const parts: Part[] = [{ type: 'text', text: RECOGNITION_PROMPT },
        { type: 'image_url', image_url: { url: 'data:image/jpeg;base64,' + reference } }]
      const body: RequestBody = { model: this.config.model, messages: [{ role: 'user', content: parts }] }
      if (body.model === VOLCANO_DEEPSEEK_FLASH) {
        body.thinking = { type: 'disabled' }
      }
      const headers: Record<string, string> = { 'Content-Type': 'application/json' }
      if (this.config.token) {
        headers['Authorization'] = 'Bearer ' + this.config.token
      }
      if (progress) {
        client.on('dataSendProgress', (event: http.DataSendProgressInfo) => {
          if (event && event.totalSize > 0) {
            progress(Math.min(100, Math.floor(event.sendSize * 100 / event.totalSize)))
          }
        })
      }
      const response = await client.request(this.config.endpoint, {
        method: http.RequestMethod.POST, header: headers, extraData: JSON.stringify(body),
        connectTimeout: CONNECT_MS, readTimeout: TIMEOUT_MS, expectDataType: http.HttpDataType.STRING
      })
      if (response.responseCode !== 200) {
        throw new Error('云侧请求失败，HTTP ' + response.responseCode)
      }
      const result = JSON.parse(response.result as string) as Reply
      return result.choices[0].message.content
    } finally {
      this.cancel()
    }
  }

  cancel(): void {
    this.client?.destroy()
    this.client = undefined
  }
}

class FixtureAnalyzer implements Analyzer {
  private timer: number = -1
  private reject?: (reason: Error) => void
  private config: Config

  constructor(config: Config) {
    this.config = config
  }

  analyze(reference: string, progress?: (percent: number) => void): Promise<string> {
    return new Promise<string>((resolve, reject) => {
      this.reject = reject
      this.timer = setTimeout(() => {
        switch (SCENARIOS[this.config.scenario]) {
          case '无水印': resolve('{"empty":true}'); return
          case '超时': reject(new Error('模拟超时')); return
          case '非法输出': resolve('{}'); return
          default: resolve(JSON.stringify(sample(SCENARIOS[this.config.scenario] === OVAL ? 'ellipse' : 'rect')))
        }
      }, this.config.delay)
    })
  }

  cancel(): void {
    clearTimeout(this.timer)
    this.reject?.(new Error('已取消'))
  }
}

interface Provider {
  id: string
  label: string
  create: (config: Config) => Analyzer
}

function gateway(config: Config): Analyzer {
  if (!/^https:\/\/[^\s@?#]+$/i.test(config.endpoint) || !config.model.trim()) {
    throw new Error('请填写 HTTPS 接口完整地址与模型名')
  }
  return new Gateway(config)
}

const PROVIDERS: Provider[] = [
  { id: CLOUD, label: '云侧 VLM', create: gateway },
  { id: DEVICE, label: '端侧 VLM · Mock', create: (config: Config) => new FixtureAnalyzer(config) },
  { id: SMALL, label: '小模型 · Mock', create: (config: Config) => new FixtureAnalyzer(config) }
]
export const MODES = PROVIDERS.map((p: Provider) => p.id)
export const MODE_LABELS = PROVIDERS.map((p: Provider) => p.label)

export function analyzer(mode: string, config: Config): Analyzer {
  const provider = PROVIDERS.find((p: Provider) => p.id === mode)
  if (!provider) {
    throw new Error('未知解析方式')
  }
  return provider.create(config)
}
