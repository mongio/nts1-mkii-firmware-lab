// Offline functional tests with a small DOM substitute and two mock MIDI ports.
// Run with Node 22+ and the path to the original Korg .app as the argument.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import { webcrypto,createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const root=fileURLToPath(new URL('../',import.meta.url));
const app=process.argv[2];
if(!app)throw Error('node src/test_web.mjs /path/to/official.app [new-output-directory]');
const html=fs.readFileSync(path.join(root,'NTS1-Lab.html'),'utf8');
class Element {
  constructor(){this.value='';this.children=[];this.style={setProperty(){}};this.classList={toggle(){}}}
  append(el){this.children.push(el)}
  setAttribute(){}
  get firstChild(){return this.children[0]??new Element()}
  get lastChild(){return this.children.at(-1)??new Element()}
  replaceChildren(...children){this.children=children;this.value=children[0]?.value??''}
  add(opt){this.append(opt);if(this.children.length===1)this.value=opt.value}
  querySelector(){return new Element()}
}
const elements=new Map(),storage=new Map(),sent=[],blobs=new Map();
const inp={id:'in',state:'connected',close:async()=>{}};
const out={id:'out',state:'connected',send:m=>sent.push(Array.from(m)),close:async()=>{}};
const doc={getElementById(id){if(!elements.has(id))elements.set(id,new Element());return elements.get(id)},createElement(){return new Element()}};
const ctx=vm.createContext({
  document:doc,crypto:webcrypto,TextEncoder,Blob,atob,confirm:()=>true,
  Option:class{constructor(label,v){this.value=String(v)}},
  localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},
  URL:{createObjectURL:blob=>{const key=String(blobs.size);blobs.set(key,blob);return key},revokeObjectURL:k=>blobs.delete(k)},
  navigator:{requestMIDIAccess:async o=>{
    assert.equal(o.sysex,false);
    return {inputs:new Map([['in',inp]]),outputs:new Map([['out',out]])}
  }}
});
ctx.window=ctx;
const run=s=>vm.runInContext(s,ctx);
for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g))run(m[1]);
const el=id=>doc.getElementById(id);
assert.equal(run('controls.size'),23);
await el('connect').onclick();
el('channel').value='3';el('portIn').value='in';el('portOut').value='out';el('portOut').onchange();
assert.equal(sent.length,0);
run('set(54,49,true)');
assert.deepEqual(sent,[[178,54,49]]);
inp.onmidimessage({data:[178,54,60]});
inp.onmidimessage({data:[177,54,90]});
assert.equal(run('values[54]'),60);
el('save').onclick();run('set(54,52)');el('recall').onclick();
assert.equal(run('values[54]'),60);assert.equal(sent.length,1);
el('fwTab').onclick();
assert.ok(run('!enabled && !access'));
console.log('OK: 23 CC, mocked I/O and channel filtering, local recall, disconnection');
const manifest=run('assets.hashes');
const inputs=[];
for(const rel of Object.keys(manifest)){
  if(rel.endsWith('.gitkeep'))continue;
  const file=new Blob([fs.readFileSync(path.join(app,rel))]);
  file.webkitRelativePath='Stock.app/'+rel;
  inputs.push(file)
}
ctx.files=inputs;
const source=inputs.find(x=>x.webkitRelativePath.endsWith('.vsb'));
ctx.file=source;
await run('processVsb(file)');
const vsb=Buffer.from(await blobs.get('0').arrayBuffer());
const hash=b=>createHash('sha256').update(b).digest('hex');
assert.equal(hash(vsb),'31f34b3256f78819a916c5ba447c336c2ae52bfaaec185f08e94768b03ad5102');
await run('processApp(files)');
const zip=Buffer.from(await blobs.get('0').arrayBuffer());
assert.equal(hash(zip),run('assets.zipSha'));
assert.deepEqual(vsb,Buffer.from(await blobs.get('1').arrayBuffer()));
assert.equal(sent.length,1);
console.log('OK: VSB and Mac ZIP, no additional MIDI traffic');
const bad=Buffer.from(await source.arrayBuffer());bad[1200]^=1;
ctx.bad=new Blob([bad]);
await assert.rejects(run('processVsb(bad)'));
await assert.rejects(run('processApp(files.slice(1))'));
console.log('OK: changed input and incomplete bundle rejected');
if(process.argv[3]){
  fs.mkdirSync(process.argv[3]);
  fs.writeFileSync(path.join(process.argv[3],'web-out.vsb'),vsb,{flag:'wx'});
  fs.writeFileSync(path.join(process.argv[3],'web-out.zip'),zip,{flag:'wx'})
}
