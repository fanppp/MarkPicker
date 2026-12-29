import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'
import assert from 'node:assert/strict'
const code = readFileSync(new URL('../entry/src/main/ets/domain/Workflow.ets', import.meta.url),'utf8').replace(/^import .*$/gm,'')
const { latestFor, move, fit, hit, textHit } = await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(code)).toString('base64'))
const older = {key:'a', reference:'1', mode:'cloud_vlm', time:10}
const other = {key:'b', reference:'2', mode:'cloud_vlm', time:30}
const newer = {...older,key:'c', time:20}
const mock = {...older,key:'d',mode:'device_vlm',time:40}
assert.equal(latestFor([older,other,newer,mock],'1','cloud_vlm'),newer)
assert.equal(latestFor([older,other],'1','device_vlm'),undefined)
assert.equal(latestFor([], '1','cloud_vlm'),undefined)
const frame=fit(400,400,2)
assert.deepEqual(frame,{x:0,y:100,width:400,height:200})
const photo={x:0,y:0,width:1,height:1}
const label={x:0.2,y:0.8,width:0.5,height:0.1}
assert.equal(hit([photo,label],frame,160,270),1)
assert.equal(hit([photo,label],frame,160,80),-1)
move(label,1,-1)
assert.equal(label.x,0.5)
assert.equal(label.y,0)
console.log('History reuse, canvas hit testing and movement passed')
const layers=[{shape:'photo'}, {shape:'text'}, {shape:'text',opacity:0}]
const boxes=[photo,{...label,x:0.2,y:0.8},photo]
assert.equal(textHit(layers,boxes,frame,160,270,6),1)
assert.equal(textHit(layers,boxes,frame,160,255,6),1)
assert.equal(textHit(layers,boxes,frame,160,130,6),-1)
assert.equal(textHit(layers,boxes,frame,160,90,6),-1)
assert.equal(textHit(layers,boxes,frame,330,262,6),-1)
console.log('Text selection and background deselection checks passed')
