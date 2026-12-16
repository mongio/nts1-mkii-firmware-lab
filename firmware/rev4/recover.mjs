// Offline only. Reverse the XOR patches, then replay all original forward paths.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import * as b from '../rev4b/src/patch.mjs';
import * as c from '../rev4c/src/patch.mjs';
const hash=x=>createHash('sha256').update(x).digest('hex');
function reverse(src,delta,target){
  const d=Buffer.from(delta,'base64'), out=Buffer.from(src);
  let end=256+0x20000;
  for(let i=0;i<d.length;){
    const p=d.readUInt32LE(i), n=d.readUInt16LE(i+4);
    i+=6;
    assert(n && p>=end && p+n<=256+0x60000 && i+n<=d.length);
    for(let j=0;j<n;j++) out[p+j]^=d[i++];
    end=p+n;
  }
  assert.equal(hash(out),target);
  return out;
}
const [, ,input,dir]=process.argv;
assert(input && dir,'node recover.mjs input.vsb new-directory');
const src=readFileSync(input);
assert([b.INPUT,b.OUTPUT,c.OUTPUT].includes(hash(src)),'Unknown VSB');
const v4c=hash(src)===c.OUTPUT?src:await c.applyRevision4c(src);
const v4b=reverse(v4c,c.PATCHES[b.OUTPUT],b.OUTPUT);
const v4=reverse(v4b,b.DATA,b.INPUT);
assert.equal(hash(await b.applyRevision4b(v4)),b.OUTPUT);
for(const img of [v4,v4b]) assert.equal(hash(await c.applyRevision4c(img)),c.OUTPUT);
mkdirSync(dir);
for(const [rev,img] of Object.entries({v4,v4b,v4c})){
  writeFileSync(join(dir,rev+'.vsb'),img,{flag:'wx'});
  console.log(rev,hash(img));
}
