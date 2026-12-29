import { Layer, Template, parseTemplate } from './Template'

// Measure margins in photo short edges. Only the interval inside the photo stretches.
class Axis {
  before: number
  span: number
  total: number
  output: number
  target: number

  constructor(start: number, length: number, total: number, target: number, marginScale: number) {
    this.before = start * total
    this.span = length * total
    this.total = total
    this.target = target
    this.output = target + (total - this.span) * marginScale
  }

  map(value: number): number {
    const offset = value * this.total - this.before
    const inside = Math.max(0, Math.min(this.span, offset))
    const margin = this.total - this.span
    const scale = margin > 0 ? (this.output - this.target) / margin : 1
    return ((this.before + offset - inside) * scale + inside * this.target / this.span) / this.output
  }
}

const MIN_EXTENT = 0.0001
const MIN_FONT = 0.001
const EDGE_ZONE = 0.25

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value))
}

// Edge-aligned captions keep their inset. Interior captions keep their relative center.
function anchor(axis: Axis, value: number, scale: number): number {
  const offset = value * axis.total - axis.before
  if (offset <= 0 || offset >= axis.span) {
    return axis.map(value)
  }
  if (offset < axis.span * EDGE_ZONE) {
    return axis.map(axis.before / axis.total) + offset * scale / axis.output
  }
  if (offset > axis.span * (1 - EDGE_ZONE)) {
    return axis.map((axis.before + axis.span) / axis.total) - (axis.span - offset) * scale / axis.output
  }
  return axis.map(value)
}

function place(l: Layer, x: Axis, y: Axis, footerScale: number): void {
  const left = x.map(l.x)
  const top = y.map(l.y)
  let width = x.map(l.x + l.width) - left
  let height = y.map(l.y + l.height) - top
  let px = left
  let py = top
  const cy = l.y + l.height / 2
  const outside = cy * y.total >= y.before + y.span || cy * y.total <= y.before
  const scale = outside ? footerScale : 1
  if (l.shape === 'text' || l.shape === 'ellipse') {
    height = l.height * y.total * scale / y.output
    py = anchor(y, cy, scale) - height / 2
    if (l.shape === 'ellipse') {
      width = l.width * x.total * scale / x.output
      px = anchor(x, l.x + l.width / 2, scale) - width / 2
    } else {
      const fontScale = Math.min(scale, x.target / x.span) *
        Math.min(x.total, y.total) / Math.min(x.output, y.output)
      l.size = clamp(l.size * fontScale, MIN_FONT, 1)
      if (l.anchorSize !== undefined) {
        l.anchorSize = clamp(l.anchorSize * fontScale, MIN_FONT, 1)
      }
    }
  }
  l.width = clamp(width, MIN_EXTENT, 1)
  l.height = clamp(height, MIN_EXTENT, 1)
  l.x = clamp(px, 0, 1 - l.width)
  l.y = clamp(py, 0, 1 - l.height)
}

export function layoutPhoto(raw: string, width: number, height: number): Template {
  const t = parseTemplate(raw)
  const windows = t.layers.filter((l: Layer) => l.shape === 'photo' || l.shape === 'ovalPhoto')
  if (windows.length !== 1 || width <= 0 || height <= 0) {
    return t
  }
  const p = windows[0]
  // Some recognizers return a full photo underneath a solid bottom strip.
  if (p.width === 1 && p.height === 1) {
    const band = t.layers.find((l: Layer, i: number) => i > t.layers.indexOf(p) &&
      l.shape === 'rect' && l.opacity === 1 && l.width === 1 && l.y > 0.5 &&
      l.y + l.height >= 1 - Number.EPSILON && l.radius === 0)
    if (band) {
      p.height = band.y
    }
  }
  const unit = Math.min(t.aspect * p.width, p.height)
  const short = Math.min(width, height)
  const x = new Axis(p.x, p.width, t.aspect / unit, width / short, 1)
  // A standalone caption strip shrinks on narrow photos. A frame keeps all four margins in one unit.
  const stripScale = p.width === 1 ? Math.min(1, x.target / x.span) : 1
  const y = new Axis(p.y, p.height, 1 / unit, height / short, stripScale)
  t.aspect = x.output / y.output
  t.layers.forEach((l: Layer) => place(l, x, y, stripScale))
  return t
}
