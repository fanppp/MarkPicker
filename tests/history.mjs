import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
const read = name => readFileSync(new URL('../entry/src/main/ets/'+name+'.ets',import.meta.url),'utf8')
const importSource = async code => import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(code)).toString('base64'))
const { sample, parseTemplate } = await importSource(read('domain/Template'))
const files = new Map()
const fs = {
  OpenMode:{}, mkdirSync(){}, accessSync:k=>files.has(k), openSync:k=>({fd:k}),
  writeSync:(k,v)=>files.set(k,v), closeSync(){},
  renameSync(a,b){ files.set(b,files.get(a)); files.delete(a) },
  unlinkSync:k=>files.delete(k), readTextSync:k=>files.get(k),
  listFileSync:path=>Array.from(files.keys()).map(k=>k.slice(path.length))
}
const image = {createImagePacker:()=>({packToData:v=>v,release(){}})}
const cryptoFramework = {createMd(){
  const hash=createHash('sha256')
  return {update:v=>hash.update(v.data),digest:()=>({data:hash.digest()})}
}}
globalThis.platform={fs,image,cryptoFramework,fileUri:{getUriFromPath:k=>k},parseTemplate}
const { History } = await importSource('const {fs,image,cryptoFramework,fileUri,parseTemplate}=globalThis.platform;\n'+read('media/History').replace(/^import .*$/gm,''))
const open = ()=>new History({filesDir:'sandbox'})
const pixels=Object.assign(new Uint8Array([2,3,4]),{getImageInfoSync:()=>({size:{width:4,height:3}})})
const store=open()
const id=await store.remember(pixels)
assert.equal(id,await store.remember(pixels))
assert.equal(store.list(false).length,1)
const draft=sample('rect')
store.add(id,'cloud_vlm','test',draft)
draft.layers[1].text='edit'
const afterRestart=open()
const record=afterRestart.list(true)[0]
assert.ok(record.thumbnail)
assert.equal(afterRestart.read(record).layers[1].text,'MOMENTS')
afterRestart.remove(afterRestart.list(false)[0])
assert.equal(afterRestart.list(true)[0].thumbnail,'')
assert.equal(afterRestart.read(record).layers.length,2)
afterRestart.remove(record)
assert.equal(files.size,0)
console.log('History persistence, deduplication, isolation and independent deletion passed')
