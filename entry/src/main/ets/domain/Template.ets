export interface Box {
  x: number
  y: number
  width: number
  height: number
}

export interface Layer extends Box {
  shape: string
  color: string
  opacity: number
  size: number
  anchorSize?: number
  text: string
  align: string
  bold: boolean
  family?: string
  italic?: boolean
  tracking?: number
  radius: number
}

export interface Template {
  types?: string[]
  version: number
  aspect: number
  background: string
  layers: Layer[]
}

export interface Metadata {
  model?: string
  iso?: string
  date?: string
  aperture?: string
  exposure?: string
  focal?: string
}

export const MAX_LAYERS = 48
export const MAX_TEXT = 200
const MAX_TEMPLATE_CHARS = 64000
const COLOR = /^#[0-9a-fA-F]{6}$/
const SHAPES = ['rect', 'ellipse', 'text', 'photo', 'ovalPhoto']
const ALIGNMENTS = ['left', 'center', 'right']

function within(n: number, min: number, max: number): boolean {
  return Number.isFinite(n) && n >= min && n <= max
}

function validLayer(l: Layer): boolean {
  if ((l.family !== undefined && !['sans-serif', 'serif', 'monospace'].includes(l.family)) ||
    (l.italic !== undefined && typeof l.italic !== 'boolean') ||
    (l.anchorSize !== undefined && !within(l.anchorSize, 0.001, 1)) ||
    (l.tracking !== undefined && !within(l.tracking, -0.2, 2))) {
    return false
  }
  return SHAPES.includes(l.shape) && ALIGNMENTS.includes(l.align) &&
    typeof l.color === 'string' && COLOR.test(l.color) &&
    typeof l.text === 'string' && l.text.length <= MAX_TEXT && typeof l.bold === 'boolean' &&
    within(l.width, 0.0001, 1) && within(l.height, 0.0001, 1) &&
    within(l.x, 0, 1 - l.width + Number.EPSILON) && within(l.y, 0, 1 - l.height + Number.EPSILON) &&
    within(l.opacity, 0, 1) && within(l.radius, 0, 0.5) && within(l.size, 0.001, 1)
}

const LARGE_WINDOW_SHARE = 0.6
const OCCLUSION_LIMIT = 0.95

// Model outputs sometimes label the photograph itself as a solid placeholder.
// Apply the same correction to incoming responses and previously stored templates.
function restoreWindow(layers: Layer[]): void {
  const photos = layers.filter((l: Layer) => l.shape === 'photo' || l.shape === 'ovalPhoto')
  if (photos.length !== 1 || photos[0].shape !== 'photo') {
    return
  }
  const photo = photos[0]
  const index = layers.indexOf(photo)
  for (let i = layers.length - 1; i > index; i--) {
    const rect = layers[i]
    if (rect.shape !== 'rect' || rect.opacity !== 1) {
      continue
    }
    const full = photo.x === 0 && photo.y === 0 && photo.width === 1 && photo.height === 1
    const hasFooter = layers.some((l: Layer) => l.shape === 'text' && l.y >= rect.y + rect.height - Number.EPSILON)
    if (full && rect.width * rect.height >= LARGE_WINDOW_SHARE && hasFooter) {
      photo.x = rect.x
      photo.y = rect.y
      photo.width = rect.width
      photo.height = rect.height
      photo.radius = rect.radius
      layers.splice(i, 1)
      continue
    }
    const w = Math.min(rect.x + rect.width, photo.x + photo.width) - Math.max(rect.x, photo.x)
    const h = Math.min(rect.y + rect.height, photo.y + photo.height) - Math.max(rect.y, photo.y)
    if (w > 0 && h > 0 && w * h >= photo.width * photo.height * OCCLUSION_LIMIT) {
      layers.splice(i, 1)
      layers.splice(index, 0, rect)
      break
    }
  }
}

export function parseTemplate(raw: string): Template {
  if (raw.length > MAX_TEMPLATE_CHARS) {
    throw new Error('模板过大')
  }
  const t = JSON.parse(raw) as Template
  if (t.version !== 1 || !within(t.aspect, 0.2, 5) || typeof t.background !== 'string' ||
    !COLOR.test(t.background) || !Array.isArray(t.layers) || t.layers.length > MAX_LAYERS ||
    !t.layers.every(validLayer) || !t.layers.some((l: Layer) => l.shape === 'photo' || l.shape === 'ovalPhoto')) {
    throw new Error('模板格式无效')
  }
  // Only persist the supported drawing fields. A provider may echo unrelated content.
  const layers = t.layers.map((l: Layer): Layer => ({
    x: l.x, y: l.y, width: l.width, height: l.height, shape: l.shape, color: l.color,
    opacity: l.opacity, size: l.size, text: l.text, align: l.align, bold: l.bold, radius: l.radius
  }))
  layers.forEach((layer: Layer, i: number) => {
    if (layer.shape === 'text') {
      const source = t.layers[i]
      if (source.anchorSize !== undefined) {
        layer.anchorSize = source.anchorSize
      }
      if (source.family !== undefined) {
        layer.family = source.family
      }
      if (source.italic !== undefined) {
        layer.italic = source.italic
      }
      if (source.tracking !== undefined) {
        layer.tracking = source.tracking
      }
    }
  })
  restoreWindow(layers)
  const result: Template = { version: t.version, aspect: t.aspect, background: t.background, layers }
  if (Array.isArray(t.types)) {
    result.types = t.types.filter((v: string) => typeof v === 'string' && v.length <= 16).slice(0, 12)
  }
  return result
}

export function containPhoto(w: number, h: number, width: number, height: number): Box {
  const scale = Math.min(width / w, height / h)
  return { x: (width - w * scale) / 2, y: (height - h * scale) / 2, width: w * scale, height: h * scale }
}

export function resolveText(text: string, data: Metadata): string {
  const fields: Record<string, string> = {
    'model': data.model ?? '', 'iso': data.iso ?? '', 'date': data.date ?? '',
    'aperture': data.aperture ?? '', 'exposure': data.exposure ?? '', 'focal': data.focal ?? ''
  }
  for (const key of Object.keys(fields)) {
    const token = '{' + key + '}'
    if (text.includes(token) && !fields[key]) {
      return ''
    }
    text = text.split(token).join(fields[key])
  }
  return text
}

export function sample(shape: string): Template {
  const photo: Layer = {
    shape: shape === 'ellipse' ? 'ovalPhoto' : 'photo', x: 0.05, y: 0.04, width: 0.90, height: 0.8,
    color: '#222222', opacity: 1, radius: 0.01, text: '', align: 'center', size: 0.04, bold: false
  }
  const caption: Layer = {
    shape: 'text', x: 0.05, y: 0.84, width: 0.9, height: 0.16, color: '#203B36',
    opacity: 1, radius: 0, text: 'MOMENTS', align: 'center', size: 0.045, bold: true
  }
  return { version: 1, aspect: 0.8, background: '#FAF8F1', layers: [photo, caption] }
}



export function styleLabel(l: Layer, shortEdge: number): string {
  const family = l.family === 'serif' ? '衬线' : (l.family === 'monospace' ? '等宽' : '无衬线')
  const align = l.align === 'left' ? '左对齐' : (l.align === 'right' ? '右对齐' : '居中')
  return '估计 ' + l.color + ' · ' + Math.round(l.size * shortEdge) + ' px · ' + family +
    (l.bold ? '粗体' : '常规') + (l.italic ? '斜体' : '') + ' · ' + align +
    ' · 字距 ' + (l.tracking ?? 0).toFixed(2) + ' em · 不透明度 ' + Math.round(l.opacity * 100) + '%'
}

export function positionLabel(l: Layer): string {
  const percent = (n: number): string => (100 * n).toFixed(1) + '%'
  return '左 ' + percent(l.x) + ' · 上 ' + percent(l.y) + ' · 宽 ' + percent(l.width) + ' · 高 ' + percent(l.height)
}


export interface Pivot {
  x: number
  y: number
}

// Keep the original typography and box as the reference for every slider event.
export function resizeText(layer: Layer, size: number): void {
  if (layer.anchorSize === undefined) {
    layer.anchorSize = layer.size
  }
  layer.size = size
}

// Metrics use left alignment and the middle baseline. Account for fillText's maxWidth.
export function textPivot(align: string, width: number, height: number, advance: number,
  left: number, right: number, ascent: number, descent: number): Pivot {
  const run = Math.min(width, advance)
  const offset = align === 'left' ? 0 : (align === 'right' ? width - run : (width - run) / 2)
  const inkX = advance > 0 && left + right > 0 ? (right - left) * run / (2 * advance) : run / 2
  const inkY = ascent + descent > 0 ? (descent - ascent) / 2 : 0
  return { x: offset + inkX, y: height / 2 + inkY }
}

export function conflictingFooter(template: Template): Layer | undefined {
  return template.layers.find((band: Layer) => band.shape === 'rect' && band.width >= 0.8 &&
    band.y >= 0.55 && band.opacity === 1 && template.layers.some((l: Layer) =>
      l.shape === 'text' && l.text.length > 0 && l.color.toLowerCase() === band.color.toLowerCase() &&
      l.x + l.width / 2 >= band.x && l.x + l.width / 2 <= band.x + band.width &&
      l.y + l.height / 2 >= band.y && l.y + l.height / 2 <= band.y + band.height))
}

// Use only a strongly dominant colour. Ignore antialiasing and JPEG noise.
export function solidColor(pixels: Uint8ClampedArray): string | undefined {
  const bins = new Map<number, number>()
  let peak = 0
  let best = 0
  for (let i = 0; i < pixels.length; i += 4) {
    const key = (pixels[i] >> 4) * 256 + (pixels[i + 1] >> 4) * 16 + (pixels[i + 2] >> 4)
    const count = (bins.get(key) ?? 0) + 1
    bins.set(key, count)
    if (count > peak) {
      peak = count
      best = i
    }
  }
  if (!peak || peak < pixels.length / 4 * 0.6) {
    return undefined
  }
  const rgb = pixels[best] * 65536 + pixels[best + 1] * 256 + pixels[best + 2]
  return '#' + rgb.toString(16).padStart(6, '0').toUpperCase()
}
