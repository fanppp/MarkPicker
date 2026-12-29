import { photoAccessHelper } from '@kit.MediaLibraryKit'
import { image } from '@kit.ImageKit'
import { fileIo as fs } from '@kit.CoreFileKit'
import { common } from '@kit.AbilityKit'
import { util } from '@kit.ArkTS'
import { Metadata } from '../domain/Template'

const REFERENCE_EDGE = 1280
export const EXPORT_EDGE = 3072
const JPEG_QUALITY = 90
const UPLOAD_QUALITIES = [80, 65, 48, 32]
const MAX_UPLOAD_BYTES = 512 * 1024

export interface Upload {
  base64: string
  bytes: number
}

export interface Photo {
  pixels: image.PixelMap
  data: Metadata
}

async function field(source: image.ImageSource, key: image.PropertyKey): Promise<string> {
  try {
    return (await source.getImageProperty(key)) || ''
  } catch {
    return ''
  }
}

export async function pick(reference: boolean): Promise<Photo | undefined> {
  const selected = await new photoAccessHelper.PhotoViewPicker().select({
    MIMEType: photoAccessHelper.PhotoViewMIMETypes.IMAGE_TYPE,
    maxSelectNumber: 1,
    singleSelectionMode: photoAccessHelper.SingleSelectionMode.BROWSER_MODE
  })
  if (!selected.photoUris.length) {
    return undefined
  }
  const file = await fs.open(selected.photoUris[0], fs.OpenMode.READ_ONLY)
  try {
    const source = image.createImageSource(file.fd)
    try {
      const size = (await source.getImageInfo()).size
      const scale = Math.min(1, (reference ? REFERENCE_EDGE : EXPORT_EDGE) / Math.max(size.width, size.height))
      const data: Metadata = {}
      if (!reference) {
        data.iso = await field(source, image.PropertyKey.ISO_SPEED_RATINGS)
        data.model = await field(source, image.PropertyKey.MODEL)
        data.date = (await field(source, image.PropertyKey.DATE_TIME_ORIGINAL)).split(' ')[0].replace(/:/g, '.')
        data.aperture = await field(source, image.PropertyKey.F_NUMBER)
        data.exposure = await field(source, image.PropertyKey.EXPOSURE_TIME)
        data.focal = await field(source, image.PropertyKey.FOCAL_LENGTH)
      }
      const pixels = await source.createPixelMap({ desiredSize: {
        width: Math.max(1, Math.round(size.width * scale)), height: Math.max(1, Math.round(size.height * scale))
      } })
      return { pixels, data }
    } finally {
      await source.release()
    }
  } finally {
    await fs.close(file)
  }
}

export async function encodeReference(pixels: image.PixelMap): Promise<Upload> {
  const packer = image.createImagePacker()
  try {
    for (const quality of UPLOAD_QUALITIES) {
      const buffer = await packer.packToData(pixels, {
        format: 'image/jpeg', quality: quality, needsPackProperties: false
      })
      if (buffer.byteLength <= MAX_UPLOAD_BYTES) {
        const base64 = await new util.Base64Helper().encodeToString(new Uint8Array(buffer))
        return { base64, bytes: buffer.byteLength }
      }
    }
    throw new Error('压缩后仍超过 512 KiB，请先裁剪参考图。')
  } finally {
    await packer.release()
  }
}

export async function save(context: common.Context, pixels: image.PixelMap): Promise<void> {
  const gallery = photoAccessHelper.getPhotoAccessHelper(context)
  const uri = await gallery.createAsset(photoAccessHelper.PhotoType.IMAGE, 'jpg')
  const file = await fs.open(uri, fs.OpenMode.READ_WRITE)
  const packer = image.createImagePacker()
  try {
    await packer.packToFile(pixels, file.fd, { format: 'image/jpeg', quality: JPEG_QUALITY })
  } finally {
    await fs.close(file)
    await packer.release()
  }
}
