import { Box, Layer } from './Template'

export interface HistoryItem {
  key: string
  reference: string
  time: number
  mode: string
  title: string
  model: string
  thumbnail: string
}

export function latestFor(items: HistoryItem[], reference: string, mode: string): HistoryItem | undefined {
  let latest: HistoryItem | undefined
  for (const item of items) {
    if (item.reference === reference && item.mode === mode && (!latest || item.time > latest.time)) {
      latest = item
    }
  }
  return latest
}

export function fit(width: number, height: number, aspect: number): Box {
  const w = Math.min(width, height * aspect)
  const h = w / aspect
  return { x: (width - w) / 2, y: (height - h) / 2, width: w, height: h }
}

export function hit(layers: Box[], frame: Box, x: number, y: number): number {
  const u = (x - frame.x) / frame.width
  const v = (y - frame.y) / frame.height
  for (let i = layers.length - 1; i >= 0; i--) {
    const b = layers[i]
    if (u >= b.x && u <= b.x + b.width && v >= b.y && v <= b.y + b.height) {
      return i
    }
  }
  return -1
}

export function move(layer: Box, x: number, y: number): void {
  layer.x = Math.max(0, Math.min(1 - layer.width, x))
  layer.y = Math.max(0, Math.min(1 - layer.height, y))
}

// Resolve exact overlaps by paint order; for small text pick the closest visible ink.
export function textHit(layers: Layer[], boxes: Box[], frame: Box, x: number, y: number, padding: number): number {
  if (x < frame.x || y < frame.y || x > frame.x + frame.width || y > frame.y + frame.height) {
    return -1
  }
  let best = -1
  let distance = padding + 1
  for (let i = Math.min(layers.length, boxes.length) - 1; i >= 0; i--) {
    const b = boxes[i]
    if (layers[i].shape !== 'text' || layers[i].opacity === 0 || b.width <= 0 || b.height <= 0) {
      continue
    }
    const dx = x - frame.x - b.x * frame.width
    const dy = y - frame.y - b.y * frame.height
    const d = Math.hypot(Math.max(0, -dx, dx - b.width * frame.width),
      Math.max(0, -dy, dy - b.height * frame.height))
    if (d < distance && d <= padding) {
      best = i
      distance = d
    }
  }
  return best
}
