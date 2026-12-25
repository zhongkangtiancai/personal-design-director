// Project-local OpenMotion bridge. Only explicitly listed, approved files are packed.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [root,action,source,target,...names]=process.argv.slice(2);
if(!root||!['check','pack','verify'].includes(action))throw Error('Expected runtime directory and check | pack SOURCE ZIP FILES... | verify ZIP');
const load=file=>import(pathToFileURL(path.resolve(root,file)).href);
const {readProjectZip}=await load('shared/project-zip.ts');
const {portableProjectFile}=await load('project-archive.ts');
const {zip}=await load('scripts/zip.mjs');
function validate(buf){
 const files=readProjectZip(buf);
 if(!files.get('index.html')?.length)throw Error('Missing index.html');
 return files;
}
if(action==='check'){
 const {rpc}=await load('mcp.ts');
 const list=(await rpc({jsonrpc:'2.0',id:1,method:'tools/list'},{})).result.tools.map(t=>t.name);
 const sample=[{name:'index.html',data:Buffer.from('<main>验证</main>')}];
 if(!validate(zip(sample)).get('index.html').equals(sample[0].data))throw Error('ZIP failed');
 console.log('ZIP OK. Available tools:',list.length,list.join(' '));
}else if(action==='verify'){
 console.log([...validate(await fs.readFile(source)).keys()]);
}else{
 const dir=await fs.realpath(source);
 const entries=[];
 const seen=new Set();
 for(const name of names){
  if(!portableProjectFile(name)||name.split('/').some(s=>!s||s==='..'||s==='.')||/[\\:]/.test(name)||seen.has(name.toLowerCase()))throw Error('Invalid input '+name);
  seen.add(name.toLowerCase());
  const file=await fs.realpath(path.resolve(dir,name));
  const rel=path.relative(dir,file);
  if(rel.startsWith('..')||path.isAbsolute(rel))throw Error('Outside source');
  entries.push({name,data:await fs.readFile(file)});
 }
 const buf=zip(entries),files=validate(buf);
 for(const e of entries)if(!files.get(e.name)?.equals(e.data))throw Error('Roundtrip mismatch');
 await fs.writeFile(target,buf,{flag:'wx'});
 console.log('Verified files:',files.size);
}
