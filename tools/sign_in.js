// What a page with a sign-in does at Okta (WE-2460 design k173ki1198, D-6). tools/build.py writes this into the Ask page and into the
// dashboard's page (WE-2500), each of which has the constants issuer, client and here. A page has no secret, so it names itself by client_id in
// the body (guide k173ki1200, C1). The sign-in goes back to the page's own memory and is kept nowhere else
const base64url=bytes=>btoa(String.fromCharCode(...new Uint8Array(bytes))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const random=()=>base64url(crypto.getRandomValues(new Uint8Array(32)));
const sha256=async text=>base64url(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text)));
async function token(ask){          // a sign-in, or null when Okta refuses
 const r=await fetch(issuer+'/v1/token',{method:'POST',body:new URLSearchParams({...ask,client_id:client})});
 if(r.status===400||r.status===401)return null;
 if(!r.ok)throw new Error('Okta answered '+r.status);
 const t=await r.json();
 return {access:t.access_token,refresh:t.refresh_token||ask.refresh_token,ends:Date.now()+t.expires_in*1000};
}
function takeBack(refresh){         // at Okta, which ends the access token with it
 fetch(issuer+'/v1/revoke',{method:'POST',keepalive:true,body:new URLSearchParams({token:refresh,token_type_hint:'refresh_token',client_id:client})}).catch(()=>{});
}
async function toOkta(){            // and back to this page with a code
 const verifier=random(),state=random(),code_challenge=await sha256(verifier);
 sessionStorage.setItem('asked',JSON.stringify({verifier,state}));   // of no use without Okta's answer
 location.assign(issuer+'/v1/authorize?'+new URLSearchParams({client_id:client,response_type:'code',redirect_uri:here,scope:'openid profile offline_access',
  state,code_challenge,code_challenge_method:'S256',prompt:'login'}));   // the next person always types their own password (G-6)
}
function codeFromOkta(){            // undefined for a page opened as any other, null for a strange answer
 const got=new URLSearchParams(location.search);let asked=null;
 try{asked=JSON.parse(sessionStorage.getItem('asked'));sessionStorage.removeItem('asked');}catch(e){}
 if(!['code','state','error'].some(k=>got.has(k)))return undefined;
 window.history.replaceState(null,'',here);
 return asked&&got.get('state')===asked.state&&got.get('code')?{code:got.get('code'),verifier:asked.verifier}:null;
}
async function personFor({code,verifier}){   // the sign-in with the person's name (G-9), or null
 try{
  const it=await token({grant_type:'authorization_code',code,redirect_uri:here,code_verifier:verifier});
  if(!it)return null;
  const who=await fetch(issuer+'/v1/userinfo',{headers:{Authorization:'Bearer '+it.access}}).then(r=>r.ok?r.json():{}).catch(()=>({}));
  return {...it,name:who.name};
 }catch(e){return null;}
}
