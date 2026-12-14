(function(){
 'use strict';
 const P=window.MathProgress,C=window.MathSyncCore,$=id=>document.getElementById(id);
 const config=window.MathSupabaseConfig||{};
 let client,user=null,engine=null,busy=false,timer=null,generation=0,suppress=false,needsSync=false;
 const message=text=>{$('account-status').textContent=text;};
 function refreshed(){window.dispatchEvent(new Event('math-progress-updated'));}
 function replace(state){suppress=true;try{P.save(localStorage,state);}finally{suppress=false;}refreshed();}
 function conflicts(){
  const box=$('account-conflicts');box.replaceChildren();if(!engine)return;
  const s=engine.read();
  for(const [path,c] of Object.entries(s.conflicts)){
   const edit=s.queue[path];if(!edit)continue;
   const article=document.createElement('article'),title=document.createElement('p');
   title.textContent='Conflicting edits: '+JSON.parse(path).join(' / ');article.append(title);
   for(const [label,value] of [['This device',edit.deleted?'(cleared)':edit.value],['Account',c.deleted?'(cleared)':c.value]]){const pre=document.createElement('pre');pre.textContent=label+': '+JSON.stringify(value,null,2);article.append(pre);}
   for(const [label,local] of [['Keep this device’s version',true],['Use account version',false]]){
    const button=document.createElement('button');button.type='button';button.textContent=label;
    button.onclick=()=>{const chosen=engine.resolve(path,local);if(!local){const state=P.read(localStorage);C.apply(state,path,chosen.value,chosen.deleted);replace(state);}conflicts();schedule();};article.append(button);
   }box.append(article);
  }
 }
 function schedule(){clearTimeout(timer);needsSync=true;timer=setTimeout(sync,700);}
 async function sync(){
  if(busy||!user||!engine)return;
  if(!navigator.onLine){message('Saved on this device. Changes waiting for a connection.');return;}
  busy=true;needsSync=false;const token=generation,owner=user.id,active=engine;
  message('Syncing your study progress…');
  try{
   await active.run({
    async list(){let from=0,rows=[];for(;;){const {data,error}=await client.from('math_progress_entries').select('path,value,deleted,revision').eq('user_id',owner).order('path').range(from,from+499);if(error)throw error;rows.push(...data);if(data.length<500)return rows;from+=500;}},
    async commit(edit){const {data,error}=await client.rpc('math_progress_commit',{p_path:edit.path,p_value:edit.value,p_deleted:edit.deleted,p_expected:edit.expected});if(error)throw error;return data;}
   },()=>P.read(localStorage),replace,()=>generation===token);
   if(generation!==token)return;
   const s=active.read();conflicts();
   message(Object.keys(s.conflicts).length?'Saved locally. Review conflicting edits below.':Object.keys(s.queue).length?'Changes waiting to sync.':'Saved to your account · '+new Date().toLocaleTimeString());
  }catch(_){if(generation===token)message('Saved on this device. Cloud sync unavailable; changes will retry.');}
  finally{busy=false;if(needsSync)schedule();}
 }
 P.subscribe((after,before)=>{if(suppress||!engine||!user)return;try{engine.enqueue(C.changes(before,after));schedule();}catch(_){message('Saved on this device, but the sync queue could not be saved. Keep this tab open and free browser storage before continuing.');}});
 async function sessionChanged(session){
  const next=session?.user||null;if(next?.id===user?.id)return;
  generation++;clearTimeout(timer);user=next;engine=null;P.setAccount(user?.id||null);
  $('account-login').hidden=!!user;$('account-logout').hidden=!user;$('account-sync').hidden=!user;
  $('account-migration').hidden=true;$('account-conflicts').replaceChildren();refreshed();
  if(!user){message('Signed out. Guest progress is saved separately in this browser.');return;}
  engine=new C.Engine(localStorage,P.KEY+':outbox:'+user.id);
  const cached=P.read(localStorage);engine.enqueue(C.changes({schemaVersion:2,version:2,completedMilestones:{}},cached).filter(c=>!engine.read().revisions[c.path]&&!engine.read().queue[c.path]));
  const guest=localStorage.getItem(P.KEY),decision=P.KEY+':guest-decision:'+user.id;
  if(guest&&!localStorage.getItem(decision))$('account-migration').hidden=false;
  await sync();schedule();
 }
 $('account-adopt').onclick=()=>{
  try{const guest=JSON.parse(localStorage.getItem(P.KEY)||'{"completedMilestones":{}}');P.read({getItem:()=>JSON.stringify(guest)});
   const edits=Object.entries(C.flatten(guest)).filter(([path])=>!['schemaVersion','version'].includes(JSON.parse(path)[0])).map(([path,value])=>({path,value,deleted:false}));
   // Expected revision zero makes differing existing cloud entries explicit conflicts.
   const s=engine.read();for(const edit of edits)s.queue[edit.path]={...edit,expected:0,nonce:crypto.randomUUID()};engine.save(s);
   const state=P.read(localStorage);for(const edit of edits)C.apply(state,edit.path,edit.value);replace(state);
   localStorage.setItem(P.KEY+':guest-decision:'+user.id,'adopted');$('account-migration').hidden=true;schedule();
  }catch(_){message('Could not add guest progress. Your original browser data is unchanged.');}
 };
 $('account-skip').onclick=()=>{localStorage.setItem(P.KEY+':guest-decision:'+user.id,'skipped');$('account-migration').hidden=true;};
 $('account-sync').onclick=sync;
 $('account-logout').onclick=async()=>{try{const {error}=await client.auth.signOut({scope:'local'});if(error)throw error;await sessionChanged(null);}catch(_){message('Sign-out failed. Please retry.');}};
 $('account-login').onclick=async()=>{try{const {error}=await client.auth.signInWithOAuth({provider:'github',options:{redirectTo:location.origin+location.pathname,scopes:'read:user user:email'}});if(error)throw error;}catch(_){message('Could not start GitHub sign-in. Please retry.');}};
 window.addEventListener('online',schedule);window.addEventListener('focus',()=>{if(user)schedule();});
 window.addEventListener('storage',event=>{if(user&&(event.key===P.KEY+':account:'+user.id||event.key===engine?.key)){refreshed();schedule();}});
 if(!config.url||!config.publishableKey){$('account-login').disabled=true;message('Saved in this browser. Account sync is not connected yet.');return;}
 try{if(config.publishableKey.split('.').length===3&&JSON.parse(atob(config.publishableKey.split('.')[1].replace(/-/g,'+').replace(/_/g,'/'))).role==='service_role')throw Error();const u=new URL(config.url);if(u.protocol!=='https:'||!u.hostname.endsWith('.supabase.co')||config.publishableKey.startsWith('sb_secret_'))throw Error();}catch(_){$('account-login').disabled=true;message('Account configuration needs attention. Local saving still works.');return;}
 $('account-login').disabled=true;
 const sdk=document.createElement('script');sdk.src='../assets/vendor/supabase/supabase.js';
 sdk.onerror=()=>message('Sign-in could not load. Local saving still works; reload to retry.');
 sdk.onload=async()=>{
  try{client=window.supabase.createClient(config.url,config.publishableKey,{auth:{flowType:'pkce',persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}});
   client.auth.onAuthStateChange((_event,session)=>{setTimeout(()=>sessionChanged(session).catch(()=>message('Account data could not load. Local data has been retained.')),0);});
   const {data,error}=await client.auth.getSession();if(error)throw error;await sessionChanged(data.session);$('account-login').disabled=false;
   const url=new URL(location.href);if(url.searchParams.has('code')||url.searchParams.has('error')){if(url.searchParams.has('error'))message('GitHub sign-in was not completed. Local saving still works.');['code','error','error_code','error_description'].forEach(key=>url.searchParams.delete(key));history.replaceState(null,'',url);}
   setInterval(()=>{if(user&&!document.hidden)sync();},30000);
  }catch(_){message('Account sign-in could not initialize. Local saving still works.');}
 };document.head.append(sdk);
})();
