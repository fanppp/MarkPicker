import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'
import assert from 'node:assert/strict'
const read = name => readFileSync(new URL('../entry/src/main/ets/domain/' + name + '.ets',import.meta.url),'utf8')
const code = read('Template') + '\n' + read('PhotoLayout').replace(/^import .*$/m,'')
const {layoutPhoto,parseTemplate} = await import('data:text/javascript,' + encodeURIComponent(stripTypeScriptTypes(code)))
const layer = (shape,x,y,width,height) => ({shape,x,y,width,height,size:0.04,color:'#112233',text:'Test',align:'left',bold:false,opacity:1,radius:0})
const make = (aspect,...layers) => JSON.stringify({version:1,background:'#FFFFFF',aspect,layers})
const close = (a,b) => assert.ok(Math.abs(a-b)<1e-8, a+' != '+b)
const full = layer('photo',0,0,1,1)
const caption = layer('text',0.04,0.9,0.45,0.1)
const strip = layer('rect',0,0.9,1,0.1)
const framed = make(1,layer('photo',0.05,0.05,0.9,0.9))
for (const [w,h] of [[4000,3000],[3000,4000],[1080,1920],[1920,1080],[640,640],[4000,1000],[1000,4000]]) {
  const check = raw => {
    const t = layoutPhoto(raw,w,h)
    parseTemplate(JSON.stringify(t))
    const p = t.layers[0]
    close(t.aspect*p.width/p.height,w/h)
    assert.deepEqual(t,layoutPhoto(raw,w*2,h*2))
    return t
  }
  const frame = check(framed)
  const p = frame.layers[0]
  close(p.x*frame.aspect,p.y)
  close(p.x,1-p.x-p.width)
  close(p.y,1-p.y-p.height)
  const overlay = check(make(1,full,caption))
  close(overlay.aspect,w/h)
  close(overlay.layers[0].height,1)
  for (const photo of [full,{...full,height:0.9}]) {
    const t = check(make(1.6,photo,strip,caption))
    const [window,band,text] = t.layers
    close(window.height,band.y)
    close(band.height+band.y,1)
    close(text.y+text.height/2,band.y+band.height/2)
    close(band.width,1)
  }
}
console.log('Photo layout: aspect, resolution independence, margins, overlay, strip and caption passed')
