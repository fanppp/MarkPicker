import {fileURLToPath} from 'node:url';
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
if (!fs.existsSync('build-profile.json5')) {
  fs.copyFileSync('build-profile.example.json5','build-profile.json5',fs.constants.COPYFILE_EXCL);
}
for (const test of fs.readdirSync('tests').filter(t=>t.endsWith('.mjs'))) {
  const fd = test === 'recognition-contract.mjs' ? fs.openSync('tests/reference.json','r') : null;
  const result = spawnSync(process.execPath,['--no-warnings','tests/'+test],{stdio:[fd ?? 'inherit','inherit','inherit']});
  if (fd !== null) fs.closeSync(fd);
  if (result.error) throw result.error;
  if (result.status !== 0) process.exit(result.status ?? 1);
}
