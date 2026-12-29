import {readFileSync} from 'node:fs'
import {stripTypeScriptTypes} from 'node:module'
import assert from 'node:assert/strict'

const read = path => readFileSync(new URL('../entry/src/main/ets/'+path+'.ets',import.meta.url),'utf8')
const domain = read('domain/Workflow').replace(/^import .*$/gm,'')
const editor = read('pages/LiveEditor')
const logic = editor.slice(editor.indexOf('const HOLD_MS'),editor.indexOf('  @Builder'))
  .replace('@Component','').replace('export struct LiveEditor','export class LiveEditor')
  .replace(/@(Link|State|Watch\('\w+'\)) /g,'')

const code = domain+'\nconst TouchType={Down:0,Move:1,Up:2,Cancel:3}\n'+logic+
  '}'
const {LiveEditor} = await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(code)).toString('base64'))
const e = new LiveEditor()
e.areaWidth = e.areaHeight = 400
e.draft={aspect:1,layers:[{shape:'photo',x:0,y:0,width:1,height:1},
  {shape:'text',x:0.2,y:0.75,width:0.4,height:0.1}]}
e.boxes=structuredClone(e.draft.layers)
e.aboutToAppear()
assert.equal(e.selected,-1)
assert.equal(e.active,undefined)
const touch=(type,x,y)=>e.handleTouch({type,changedTouches:[{id:1,x,y}],touches:[{}]})
touch(0,30,30);touch(2,30,30)
assert.equal(e.selected,-1)
touch(0,120,320);touch(2,120,320)
assert.equal(e.selected,1)
touch(0,120,320);touch(1,160,280);touch(2,160,280)
assert.equal(e.active.y,0.75)
touch(0,120,320)
await new Promise(ok=>setTimeout(ok,420))
assert.equal(e.dragging,true)
touch(1,160,280);touch(2,160,280)
assert.equal(e.active.y,0.65)
assert.equal(e.dragging,false)
const before=JSON.stringify(e.draft)
e.original='target'
e.preview='watermarked'
e.reference='reference'
assert.equal(e.displayedImage(),'watermarked')
e.compare({type:0},true)
assert.equal(e.displayedImage(),'reference')
e.compare({type:2},true)
assert.equal(e.displayedImage(),'watermarked')
e.compare({type:0},false);assert.equal(e.comparing,true)
assert.equal(e.displayedImage(),'target')
e.compare({type:2});assert.equal(e.comparing,false)
e.compare({type:0});e.compare({type:3});assert.equal(e.comparing,false)
assert.equal(e.selected,1)
assert.equal(JSON.stringify(e.draft),before)
e.onPhotoChange()
assert.equal(e.selected,-1)
assert.equal(e.active,undefined)
console.log('Tap, deselect, quick swipe, long-press drag, compare release and cancel passed')
