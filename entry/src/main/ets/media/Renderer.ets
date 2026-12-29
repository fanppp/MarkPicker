import { LengthMetricsUnit } from '@kit.ArkUI'
import { image } from '@kit.ImageKit'
import { Box, conflictingFooter, solidColor, containPhoto, Layer, resolveText, Template, textPivot } from '../domain/Template'
import { Photo } from './Photos'

const FULL_CIRCLE = 2 * Math.PI

function path(ctx: OffscreenCanvasRenderingContext2D, layer: Layer, w: number, h: number): void {
  const r = layer.radius * Math.min(w, h)
  ctx.beginPath()
  if (layer.shape === 'ellipse' || layer.shape === 'ovalPhoto') {
    ctx.ellipse(w / 2, h / 2, w / 2, h / 2, 0, 0, FULL_CIRCLE)
  } else if (r === 0) {
    ctx.rect(0, 0, w, h)
  } else {
    ctx.moveTo(r, 0)
    ctx.arcTo(w, 0, w, h, r)
    ctx.arcTo(w, h, 0, h, r)
    ctx.arcTo(0, h, 0, 0, r)
    ctx.arcTo(0, 0, w, 0, r)
  }
  ctx.closePath()
}

export function render(template: Template, photo: Photo, edge: number, boxes?: Box[]): image.PixelMap {
  const width = Math.round(edge * Math.min(1, template.aspect))
  const height = Math.round(edge * Math.min(1, 1 / template.aspect))
  const ctx = new OffscreenCanvasRenderingContext2D(width, height, new RenderingContextSettings(true),
    LengthMetricsUnit.PX)
  const source = photo.pixels.getImageInfoSync().size
  ctx.fillStyle = template.background
  ctx.fillRect(0, 0, width, height)
  for (const l of template.layers) {
    const w = width * l.width
    const h = height * l.height
    ctx.save()
    ctx.translate(width * l.x, height * l.y)
    ctx.globalAlpha = l.opacity
    ctx.fillStyle = l.color
    if (l.shape === 'text') {
      const base = l.anchorSize ?? l.size
      const size = Math.min(h, base * Math.min(width, height))
      const text = resolveText(l.text, photo.data)
      ctx.font = (l.italic ? 'italic ' : '') + (l.bold ? 'bold ' : '') + size + 'px ' + (l.family ?? 'sans-serif')
      ctx.letterSpacing = (l.tracking ?? 0) * size + 'px'
      ctx.textBaseline = 'middle'
      if (boxes || base !== l.size) {
        ctx.textAlign = 'left'
        const metrics = ctx.measureText(text)
        const center = textPivot(l.align, w, h, metrics.width, metrics.actualBoundingBoxLeft,
          metrics.actualBoundingBoxRight, metrics.actualBoundingBoxAscent, metrics.actualBoundingBoxDescent)
        const factor = l.size / base
        if (boxes) {
          const advance = metrics.width
          const inkW = metrics.actualBoundingBoxLeft + metrics.actualBoundingBoxRight
          const inkH = metrics.actualBoundingBoxAscent + metrics.actualBoundingBoxDescent
          const bw = (inkW > 0 ? inkW : advance) * Math.min(1, w / Math.max(advance, 1)) * factor
          const bh = (inkH > 0 ? inkH : size) * factor
          boxes.push({ x: l.x + (center.x - bw / 2) / width, y: l.y + (center.y - bh / 2) / height,
            width: bw / width, height: bh / height })
        }
        ctx.translate(center.x, center.y)
        ctx.scale(factor, factor)
        ctx.translate(-center.x, -center.y)
      }
      ctx.textAlign = l.align as CanvasTextAlign
      const x = l.align === 'left' ? 0 : (l.align === 'right' ? w : w / 2)
      ctx.fillText(text, x, h / 2, w)
    } else {
      boxes?.push({ x: l.x, y: l.y, width: l.width, height: l.height })
      path(ctx, l, w, h)
      if (l.shape === 'photo' || l.shape === 'ovalPhoto') {
        ctx.clip()
        const box = containPhoto(source.width, source.height, w, h)
        ctx.drawImage(photo.pixels, box.x, box.y, box.width, box.height)
      } else {
        ctx.fill()
      }
    }
    ctx.restore()
  }
  return ctx.getPixelMap(0, 0, width, height)
}





export function verifyFooter(template: Template, reference: image.PixelMap): void {
  const band = conflictingFooter(template)
  if (!band) {
    return
  }
  const cols = 96
  const rows = 12
  const size = reference.getImageInfoSync().size
  const ctx = new OffscreenCanvasRenderingContext2D(cols, rows, new RenderingContextSettings(false),
    LengthMetricsUnit.PX)
  ctx.drawImage(reference, band.x * size.width, band.y * size.height, band.width * size.width,
    band.height * size.height, 0, 0, cols, rows)
  const measured = solidColor(ctx.getImageData(0, 0, cols, rows).data)
  if (measured) {
    band.color = measured
  }
}
