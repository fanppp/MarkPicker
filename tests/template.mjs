import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'
import assert from 'node:assert/strict'
const source = readFileSync(new URL('../entry/src/main/ets/domain/Template.ets', import.meta.url), 'utf8')
const { parseTemplate, containPhoto, sample, resolveText, resizeText, textPivot, solidColor, conflictingFooter } = await import('data:text/javascript,' + encodeURIComponent(stripTypeScriptTypes(source)))
for (const shape of ['rect','ellipse']) {
  const template = sample(shape)
  assert.deepEqual(parseTemplate(JSON.stringify(template)), template)
  assert.deepEqual(parseTemplate(JSON.stringify({...template, extra:'ignored'})), template)
  for (const patch of [{width:0}, {x:1}, {shape:'script'}, {opacity:-1}, {color:'url(x)'}, {size:'1'}]) {
    assert.throws(() => parseTemplate(JSON.stringify({...template,layers:[{...template.layers[0],...patch}]})))
  }
  assert.throws(() => parseTemplate(JSON.stringify({...template,version:99})))
}
assert.deepEqual(containPhoto(400,200,100,100), {x:0,y:25,width:100,height:50})
assert.equal(resolveText('ISO {iso}',{}),'')
assert.equal(resolveText('ISO {iso}',{iso:'800'}),'ISO 800')
console.log('Template checks passed')

const [photo, text] = sample('rect').layers
const canvas = {...photo, x:0,y:0,width:1,height:1,radius:0}
const block = {...canvas,shape:'rect',height:0.93,color:'#000000'}
const caption = {...text, y:0.945,height:0.035}
const read = (rect, original=canvas) => parseTemplate(JSON.stringify({...sample('rect'),layers:[original,rect,caption]}))
const fixed = read(block)
assert.equal(fixed.layers.length,2)
assert.equal(fixed.layers[0].height,0.93)
assert.equal(fixed.layers[0].shape,'photo')
assert.deepEqual(parseTemplate(JSON.stringify(fixed)),fixed)
assert.equal(read({...block,opacity:0.5}).layers.length,3)
assert.equal(read({...block,height:0.07,y:0.93}).layers.length,3)
assert.equal(read(block,{...canvas,height:0.93}).layers[0].shape,'rect')
console.log('Occluding photo placeholder regression passed')
for (const align of ['left','center','right']) {
  const t=sample('rect')
  const layer=t.layers[1]
  layer.align=align
  const {x,y,width,height,size}=layer
  const pivot=textPivot(align,200,80,120,4,116,30,20)
  const expected=({left:0,center:40,right:80})[align]+56
  assert.equal(pivot.x,expected)
  assert.equal(pivot.y,35)
  for (const value of [0.07,0.12,0.01,size]) {
    resizeText(layer,value)
    assert.deepEqual([layer.x,layer.y,layer.width,layer.height],[x,y,width,height])
    assert.equal(layer.anchorSize,size)
    assert.equal(parseTemplate(JSON.stringify(t)).layers[1].anchorSize,size)
    const scale=layer.size/layer.anchorSize
    const transform=p=>pivot.x+(p-pivot.x)*scale
    assert.ok(Math.abs((transform(expected-60)+transform(expected+60))/2-expected)<1e-6)
  }
}
console.log('Text center and saved anchor checks passed')
const bad = read({...block,y:0.93,height:0.07})
bad.layers[2].color='#000000'
assert.equal(conflictingFooter(bad),bad.layers[1])
bad.layers[1].color='#FFFFFF'
assert.equal(conflictingFooter(bad),undefined)
assert.equal(solidColor(new Uint8ClampedArray([0,0,0,255,255,255,255,255,255,255,255,255])),'#FFFFFF')
assert.equal(solidColor(new Uint8ClampedArray([0,0,0,255,255,255,255,255])),undefined)
console.log('Footer contrast and sampling checks passed')
