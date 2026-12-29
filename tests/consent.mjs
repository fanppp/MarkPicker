import {readFileSync} from 'node:fs'
import {stripTypeScriptTypes} from 'node:module'
import assert from 'node:assert/strict'
const src=readFileSync(new URL('../entry/src/main/ets/analysis/Volcano.ets',import.meta.url),'utf8')
const data=new Map()
globalThis.mockSettings={getSync:(key,fallback)=>data.get(key)??fallback,putSync:(key,v)=>data.set(key,v),flush:async()=>{}}
const code="const preferences={getPreferencesSync:()=>globalThis.mockSettings}, VOLCANO_DEEPSEEK_FLASH='test';\n"+src.replace(/^import .*$/gm,'')
const {Volcano}=await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(code)).toString('base64'))
const api=new Volcano({cacheDir:'mock'})
const url='https://test.volceapi.com/v1/chat/completions'
assert.equal(api.hasConsent(url),false)
assert.equal(api.hasConsent(''),false)
await api.setConsent(url)
const again=new Volcano({cacheDir:'mock'})
assert.equal(again.hasConsent(url),true)
assert.equal(again.hasConsent(url+'/other'),false)
await again.setConsent('')
assert.equal(again.hasConsent(url),false)
console.log('First use, restart, endpoint change and revocation passed')
