import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'
import assert from 'node:assert/strict'

const source = readFileSync(new URL('../entry/src/main/ets/media/Photos.ets', import.meta.url), 'utf8')
const sizes = [750000, 620000, 420000]
let releases = 0
const qualities = []
globalThis.packer = {
  async packToData(_, options) {
    assert.equal(options.needsPackProperties, false)
    assert.equal(options.format, 'image/jpeg')
    qualities.push(options.quality)
    return new ArrayBuffer(sizes.shift() ?? 600000)
  },
  async release() { releases++ }
}
const code = source.replace(/^import .*$/gm, '') + `
const image = {createImagePacker: () => globalThis.packer}
const util = {Base64Helper: class { encodeToString(b) {return Buffer.from(b).toString('base64')} }}
`
const { encodeReference } = await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(code)).toString('base64'))
const result = await encodeReference({})
assert.equal(result.bytes, 420000)
assert.equal(Buffer.from(result.base64,'base64').length,result.bytes)
assert.deepEqual(qualities,[80,65,48])
await assert.rejects(encodeReference({}),/512 KiB/)
assert.equal(releases,2)
console.log('Upload size and retry checks passed')
