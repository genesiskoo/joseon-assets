// npm ci 후 node build.mjs 로 뷰어의 실행 코드만 교체한다.
import { build } from 'esbuild';
import { readFile,writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const output = await build({
  absWorkingDir:process.cwd(),entryPoints:['viewer.js'],bundle:true,minify:true,write:false,legalComments:'inline',
  format:'iife',target:['es2020'],platform:'browser',charset:'utf8'
});
const parts = ['// 조선헌터스 도호 · 원화 검수 화면\n'];
for(const p of ['three/LICENSE','esbuild/LICENSE.md']){
  const license = await readFile('node_modules/'+p,'utf8');
  parts.push('/*! '+p+'\n'+license.replaceAll('*/','* /')+'\n*/\n');
}
parts.push(output.outputFiles[0].text);
await writeFile('viewer.bundle.js',parts.join(''),'utf8');
