// What a page with a sign-in does at Okta (WE-2460 design k173ki1198, D-6). tools/build.py writes this into the Ask page and into the
// dashboard's page (WE-2500), each of which has the constants issuer, client and here. A page has no secret, so it names itself by client_id in
// the body (guide k173ki1200, C1). The sign-in goes back to the page's own memory and is kept nowhere else. One sign-in opens the whole site
// (WE-2500 design k181ki1238, D-22): Okta remembers the person, and the browser keeps only the mark that it is worth asking
const MARK='signed in',isKnown=()=>{try{return localStorage.getItem(MARK)!==null;}catch(e){return false;}};
const mark=()=>{try{localStorage.setItem(MARK,'yes');}catch(e){}},unmark=()=>{try{localStorage.removeItem(MARK);}catch(e){}};
const base64url=bytes=>btoa(String.fromCharCode(...new Uint8Array(bytes))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const random=()=>base64url(crypto.getRandomValues(new Uint8Array(32)));
const sha256=async text=>base64url(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text)));
let asking=Promise.resolve();       // ends with the last question for a sign-in
async function token(ask){          // a sign-in, or null when Okta refuses
 const question=fetch(issuer+'/v1/token',{method:'POST',body:new URLSearchParams({...ask,client_id:client})});
 asking=question.catch(()=>{});
 const r=await question;
 if(r.status===400||r.status===401)return null;
 if(!r.ok)throw new Error('Okta answered '+r.status);
 const t=await r.json();
 return {access:t.access_token,refresh:t.refresh_token||ask.refresh_token,...(t.id_token&&{proof:t.id_token}),ends:Date.now()+t.expires_in*1000};
}
function takeBack(refresh){         // at Okta, which ends the access token with it
 fetch(issuer+'/v1/revoke',{method:'POST',keepalive:true,body:new URLSearchParams({token:refresh,token_type_hint:'refresh_token',client_id:client})}).catch(()=>{});
}
async function signOut(leave){       // here, at Okta, and on every open page of the site. leave: what this page does
 const proof=me&&me.proof;
 leave();unmark();
 await Promise.race([asking,new Promise(go=>setTimeout(go,3000))]);     // a sign-in that is still on its way is taken back first
 await new Promise(go=>setTimeout(go));
 if(proof)location.assign(issuer+'/v1/logout?'+new URLSearchParams({id_token_hint:proof,post_logout_redirect_uri:here}));
}
function whenSignedOut(leave){      // on another page of the site, now or while this one lay in the browser's history
 const look=()=>{if(me&&!isKnown())leave();};
 window.addEventListener('storage',look);
 window.addEventListener('pageshow',e=>{if(e.persisted)look();});
}
async function toOkta(isQuiet){     // and back to this page with a code. Quiet: only when Okta knows the person already
 const verifier=random(),state=random(),code_challenge=await sha256(verifier);
 sessionStorage.setItem('asked',JSON.stringify({verifier,state,isQuiet,more:isQuiet?location.search+location.hash:''}));   // of no use without Okta's answer
 location.assign(issuer+'/v1/authorize?'+new URLSearchParams({client_id:client,response_type:'code',redirect_uri:here,scope:'openid profile offline_access',
  state,code_challenge,code_challenge_method:'S256',prompt:isQuiet?'none':'login'}));   // the next person always types their own password (G-6)
}
function codeFromOkta(){            // undefined for a page opened as any other or by somebody Okta does not know, null for a strange answer
 const got=new URLSearchParams(location.search);let asked=null;
 try{asked=JSON.parse(sessionStorage.getItem('asked'));sessionStorage.removeItem('asked');}catch(e){}
 if(!['code','state','error'].some(k=>got.has(k)))return undefined;
 const isOurs=asked&&got.get('state')===asked.state;
 window.history.replaceState(null,'',here+(isOurs&&asked.more||''));
 if(isOurs&&got.get('code'))return {code:got.get('code'),verifier:asked.verifier,isQuiet:asked.isQuiet};
 if(!isOurs||!asked.isQuiet)return null;
 unmark();return undefined;
}
async function personFor({code,verifier}){   // the sign-in with the person's name (G-9), or null
 try{
  const it=await token({grant_type:'authorization_code',code,redirect_uri:here,code_verifier:verifier});
  if(!it)return null;
  const who=await fetch(issuer+'/v1/userinfo',{headers:{Authorization:'Bearer '+it.access}}).then(r=>r.ok?r.json():{}).catch(()=>({}));
  mark();return {...it,name:who.name};
 }catch(e){return null;}
}
