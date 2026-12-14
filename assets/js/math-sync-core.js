/* Per-field optimistic sync. Explicit false/empty edits are changes, not imports. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.MathSyncCore=factory();})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';
 const unsafe=new Set(['__proto__','constructor','prototype']);
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function flatten(value,path=[],out={}){
  if(value&&typeof value==='object'&&!Array.isArray(value)){for(const key of Object.keys(value)){if(unsafe.has(key))throw Error('Unsafe progress key');flatten(value[key],[...path,key],out);}}
  else out[JSON.stringify(path)]=value;
  return out;
 }
 function apply(state,key,value,deleted=false){
  const path=JSON.parse(key);if(!Array.isArray(path)||!path.length||path.some(k=>typeof k!=='string'||unsafe.has(k)))throw Error('Invalid progress path');
  let node=state;
  for(const name of path.slice(0,-1)){if(!node[name]||typeof node[name]!=='object'||Array.isArray(node[name]))node[name]={};node=node[name];}
  if(deleted)delete node[path.at(-1)];else node[path.at(-1)]=value;
  return state;
 }
 function changes(before,after){
  const a=flatten(before),b=flatten(after),result=[];
  for(const key of new Set([...Object.keys(a),...Object.keys(b)])){
   // Empty containers do not need remote records; leaf edits carry the data.
   if(!Object.hasOwn(b,key)&&a[key]&&typeof a[key]==='object'&&!Array.isArray(a[key])&&Object.keys(a[key]).length===0)continue;
   if(!Object.hasOwn(a,key)||!Object.hasOwn(b,key)||!equal(a[key],b[key]))result.push({path:key,value:b[key]??null,deleted:!Object.hasOwn(b,key)});
  }
  return result;
 }
 class Engine{
  constructor(storage,key){this.storage=storage;this.key=key;}
  read(){return JSON.parse(this.storage.getItem(this.key)||'{"queue":{},"revisions":{},"conflicts":{}}');}
  save(s){this.storage.setItem(this.key,JSON.stringify(s));}
  enqueue(changes){const s=this.read();for(const c of changes){s.queue[c.path]={...c,expected:s.queue[c.path]?.expected??s.revisions[c.path]??0,nonce:crypto.randomUUID()};}this.save(s);}
  async run(remote,getState,replace,isCurrent=()=>true){
   const rows=await remote.list();if(!isCurrent())return;
   let s=this.read();const state=getState();
   for(const row of rows){if(!s.queue[row.path])apply(state,row.path,row.value,row.deleted);s.revisions[row.path]=row.revision;}
   this.save(s);replace(state);
   for(const edit of Object.values(this.read().queue)){
    const result=await remote.commit(edit);if(!isCurrent())return;
    s=this.read();const pending=s.queue[edit.path];if(!pending)continue;
    if(result.applied||equal([result.value,result.deleted],[edit.value,edit.deleted])){
     s.revisions[edit.path]=result.revision;delete s.conflicts[edit.path];
     if(pending.nonce===edit.nonce)delete s.queue[edit.path];else s.queue[edit.path].expected=result.revision;
    }else s.conflicts[edit.path]={...result,path:edit.path};
    this.save(s);
   }
  }
  resolve(path,local){const s=this.read(),c=s.conflicts[path];if(!c)return null;if(local){s.queue[path].expected=c.revision;s.queue[path].nonce=crypto.randomUUID();}else delete s.queue[path];delete s.conflicts[path];s.revisions[path]=c.revision;this.save(s);return c;}
 }
 return {flatten,apply,changes,Engine};
});
