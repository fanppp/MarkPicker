import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'

const read = name => readFileSync(new URL('../entry/src/main/ets/' + name + '.ets', import.meta.url), 'utf8')
const moduleUrl = source => 'data:text/javascript;base64,' + Buffer.from(stripTypeScriptTypes(source)).toString('base64')
const { Session } = await import(moduleUrl(read('analysis/Session').replace(/^import .*$/m, '')))
const session = new Session()
let aborted = 0
const old = session.start()
session.attach({ cancel() { aborted++ } })
const next = session.start()
assert.equal(aborted, 1)
assert.ok(!session.owns(old) && session.owns(next))
session.cancel()
assert.ok(!session.owns(next))

// Substitute only the platform transport. Exercise the real prompt, payload and response parser.
let requests = 0
let destroyed = 0
let status = 200
let payload
globalThis.transport = {
  RequestMethod: { POST: 'POST' }, HttpDataType: { STRING: 'string' },
  createHttp() {
    return {
      on(event, fn) {
        assert.equal(event, 'dataSendProgress')
        this.send = fn
      },
      async request(url, options) {
        this.send?.({sendSize: 0, totalSize: 0})
        this.send?.({sendSize: 2, totalSize: 4})
        this.send?.({sendSize: 4, totalSize: 4})
        requests++
        payload = JSON.parse(options.extraData)
        assert.equal(options.header.Authorization, 'Bearer test')
        return { responseCode: status, result: JSON.stringify({choices:[{message:{content:'{"empty":true}'}}]}) }
      },
      destroy() { destroyed++ }
    }
  }
}
const rules = read('analysis/Recognition')
  .replace(/^import .*$/m, "import { parseTemplate, MAX_LAYERS } from '../domain/Template'")
  .replace('../domain/Template', moduleUrl(read('domain/Template')))
const code = read('analysis/Analyzer')
  .replace("import { http } from '@kit.NetworkKit'", 'const http = globalThis.transport')
  .replace('sample, Template', 'sample')
  .replace('./Recognition', moduleUrl(rules))
  .replace('../domain/Template', moduleUrl(read('domain/Template')))
const { analyzer, CLOUD, DEVICE, SMALL, decode, SCENARIOS } = await import(moduleUrl(code))
const config = { endpoint: 'https://example.org/v1/chat/completions', model:'fixture', token:'test', delay:1, scenario:0 }
for (const mode of [DEVICE, SMALL]) {
  for (const [scenario, name] of SCENARIOS.entries()) {
    const task = analyzer(mode, {...config,scenario})
    const run = async () => decode(await task.analyze(''))
    if (['非法输出','无水印','超时'].includes(name)) await assert.rejects(run)
    else assert.equal((await run()).layers[0].shape, name === '椭圆窗口' ? 'ovalPhoto' : 'photo')
  }
  const task = analyzer(mode,config)
  const pending = task.analyze('')
  task.cancel()
  await assert.rejects(pending,/已取消/)
}
assert.equal(requests,0)
assert.throws(() => analyzer(CLOUD,{...config, endpoint:'http://example.org'}))
const gateway = analyzer(CLOUD, config)
const progress = []
const raw = await gateway.analyze('REFERENCE', value => progress.push(value))
assert.deepEqual(progress,[50,100])
assert.throws(() => decode(raw),/未识别/)
assert.equal(payload.messages[0].content[1].image_url.url,'data:image/jpeg;base64,REFERENCE')
assert.equal(payload.thinking,undefined)
const originalMessages=payload.messages
await analyzer(CLOUD,{...config,model:'volcengine/deepseek-v4.1-flash'}).analyze('REFERENCE')
assert.deepEqual(payload.thinking,{type:'disabled'})
assert.deepEqual(payload.messages,originalMessages)
status = 429
await assert.rejects(gateway.analyze('REFERENCE'),/429/)
assert.equal(requests,3)
assert.equal(destroyed,3)
console.log('Session, Mock and cloud contract checks passed')



const cloudTemplate = await analyzer(DEVICE,config).analyze('')
assert.throws(() => decode(cloudTemplate.replace('MOMENTS','{model}')), /动态机型/)
assert.equal(decode(cloudTemplate.replace('MOMENTS','HUAWEI')).layers[1].text, 'HUAWEI')
const footer = {types:['品牌','参数'],layers:[
  {shape:'photo', x:0,y:0,width:1,height:0.9},
  {shape:'text', x:0.03,y:0.91,width:0.97,height:0.091,text:'HUAWEI',size:0.038,color:'#123',bold:true}
]}
const decoded = decode(JSON.stringify(footer), 0.75)
assert.equal(decoded.aspect,0.75)
assert.equal(decoded.layers[1].color,'#112233')
assert.equal(decoded.layers[1].text,'HUAWEI')
assert.deepEqual(decoded.types,['品牌','参数'])
const overlay = decode(JSON.stringify({layers:[footer.layers[1]]}),1)
assert.equal(overlay.layers[0].shape,'photo')
assert.throws(()=>decode('{"layers":[]}'))
assert.throws(()=>decode(JSON.stringify({layers:[{...footer.layers[1],x:3}]}),1))
console.log('Recognition normalization checks passed')
