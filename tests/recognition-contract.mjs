import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'
const read = name => readFileSync(new URL('../entry/src/main/ets/' + name + '.ets', import.meta.url),'utf8')
const url = code => 'data:text/javascript;base64,' + Buffer.from(stripTypeScriptTypes(code)).toString('base64')
const moduleCode = read('analysis/Recognition')
  .replace(/^import .*$/m, "import { parseTemplate, MAX_LAYERS } from '../domain/Template'")
  .replace('../domain/Template', url(read('domain/Template')))
const { recognize, RECOGNITION_PROMPT } = await import(url(moduleCode))
if (process.argv.includes('--prompt')) {
  console.log(RECOGNITION_PROMPT)
} else {
  const result = recognize(readFileSync(0,'utf8'),0.8)
  console.log(JSON.stringify(result))
  if (!result.layers.some(l => l.text.includes('HUAWEI')) ||
    result.layers.some(l => /iphone/i.test(l.text))) process.exitCode = 1
}
