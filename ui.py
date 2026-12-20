"""Mobile web UI for WingsPay (served by main.py). Dark navy + gold, Amharic/English."""
PAGE = r'''<!DOCTYPE html>
<html lang="am"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>WingsPay</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Noto+Sans+Ethiopic:wght@400;600;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;font-family:Inter,"Noto Sans Ethiopic",system-ui,sans-serif}
:root{--bg:#0B1B2E;--card:#14283F;--line:#23405F;--mut:#A9B8CB;--gold:#F2B705;--ok:#1FA85A;--bad:#FF8A80}
body{margin:0;background:#060f1a;color:#fff;display:flex;justify-content:center}
.shell{width:100%;max-width:450px;min-height:100vh;background:var(--bg);padding:0 18px 92px;position:relative}
.top{display:flex;justify-content:space-between;align-items:center;padding:20px 0 14px}
.brand{font-weight:700;font-size:19px}.brand b{color:var(--gold)}
.pill{font-size:10px;font-weight:700;color:#7be0a6;border:1px solid #1f6b46;border-radius:20px;padding:4px 9px}
.card{background:var(--card);border-radius:16px;padding:16px;margin-bottom:14px}
.mut{color:var(--mut);font-size:13px}.gold{color:var(--gold)}
h3{margin:0;font-size:16px}.row{display:flex;justify-content:space-between;align-items:center;gap:8px}
label{display:block;margin:12px 0 5px;font-size:12px;color:var(--mut);font-weight:600}
input,select{width:100%;min-height:48px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:#fff;padding:0 14px;font-size:16px}
input:focus,select:focus{outline:2px solid var(--gold)}
.btn{width:100%;min-height:52px;margin-top:16px;border:0;border-radius:14px;background:var(--gold);color:#0B1B2E;font-weight:700;font-size:16px;cursor:pointer}
.btn.alt{background:var(--card);color:#fff;border:1px solid var(--line)}.btn.bad{background:transparent;color:var(--bad);border:1px solid var(--bad)}
.bal{font-size:34px;font-weight:700;color:var(--gold);margin:6px 0}
.q{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:14px}
.q button{background:var(--card);border:1px solid var(--line);border-radius:14px;min-height:78px;color:#fff;font-size:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;cursor:pointer}
.ic{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.tx{display:flex;justify-content:space-between;gap:10px;background:var(--card);border-radius:12px;padding:12px;margin-bottom:9px}
.tx h4{margin:0 0 3px;font-size:14px}.tx p{margin:0;font-size:11px;color:var(--mut)}
.in{color:#5fe39a}.out{color:var(--bad)}.id{font-size:10px;color:var(--mut);font-family:monospace;text-align:right}
.chips{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.chip{min-height:44px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:#fff;font-size:12px;cursor:pointer}
.chip.on{border-color:var(--ok);background:#0f3a28;font-weight:700}
.msg{margin-top:12px;padding:10px;border-radius:10px;font-size:13px;display:none}
.msg.e{display:block;background:#3a1a1a;color:var(--bad)}.msg.s{display:block;background:#0f3a28;color:#7be0a6}
.tabs{display:flex;background:var(--bg);border-radius:10px;padding:4px;margin-bottom:8px}
.tabs button{flex:1;min-height:44px;border:0;border-radius:8px;background:none;color:var(--mut);font-weight:700;cursor:pointer}
.tabs .on{background:var(--gold);color:#0B1B2E}
.nav{position:fixed;bottom:0;width:100%;max-width:450px;height:72px;background:#102238;border-top:1px solid var(--line);display:flex;justify-content:space-around;align-items:center;padding-bottom:env(safe-area-inset-bottom)}
.nav button{background:none;border:0;color:var(--mut);font-size:11px;display:flex;flex-direction:column;align-items:center;gap:4px;min-width:60px;min-height:48px;cursor:pointer}
.nav .on{color:var(--gold)}.hidden{display:none!important}
.key{font-family:monospace;font-size:12px;color:var(--gold);word-break:break-all;background:var(--bg);padding:10px;border-radius:8px;margin-top:6px}
</style></head><body>
<svg style="display:none"><defs>
<symbol id="i-home" viewBox="0 0 24 24"><path d="M3 11l9-8 9 8v10H3z"/></symbol>
<symbol id="i-plane" viewBox="0 0 24 24"><path d="M2 14l20-9-7 15-3-6z"/></symbol>
<symbol id="i-send" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
<symbol id="i-hist" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></symbol>
<symbol id="i-set" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></symbol>
<symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
<symbol id="i-bank" viewBox="0 0 24 24"><path d="M3 10l9-6 9 6M5 10v9M19 10v9M3 20h18"/></symbol>
</defs></svg>
<div class="shell">
<div class="top"><div class="brand">Wings<b>Pay</b></div><div class="pill">EAG CONTINENTAL RAILS</div></div>

<section id="auth"><div class="card">
 <div class="tabs"><button id="tLogin" class="on" onclick="authTab('l')">መግቢያ / Sign In</button><button id="tReg" onclick="authTab('r')">ምዝገባ / Sign Up</button></div>
 <div id="fReg" class="hidden"><label for="rName">ሙሉ ስም / Full name</label><input id="rName" autocomplete="name">
 <label for="rUser">የተጠቃሚ ስም / Username</label><input id="rUser" autocomplete="username">
 <label for="rContact">ስልክ ወይም ኢሜይል / Phone or email</label><input id="rContact"></div>
 <div id="fLog"><label for="lUser">የተጠቃሚ ስም / Username</label><input id="lUser" autocomplete="username"></div>
 <label for="pass">የይለፍ ቃል / Password (8+)</label><input id="pass" type="password" autocomplete="current-password">
 <button class="btn" id="authBtn" onclick="doAuth()">ግባ / Sign In</button><div id="authMsg" class="msg"></div>
</div></section>

<main id="app" class="hidden">
 <section id="v-home">
  <div class="card"><div class="row"><span class="mut" id="greet"></span><button class="btn alt" style="width:auto;min-height:36px;margin:0;padding:0 12px;font-size:12px" onclick="toggleBal()" id="eye">Hide Balance</button></div>
   <div class="bal" id="balE"></div><div class="mut" id="balU"></div><div class="mut" style="margin-top:10px" id="wid"></div></div>
  <div class="q">
   <button onclick="go('transfer')"><svg class="ic"><use href="#i-send"/></svg>ላክ</button>
   <button onclick="go('topup')"><svg class="ic"><use href="#i-plus"/></svg>አስገባ</button>
   <button onclick="go('tickets')"><svg class="ic"><use href="#i-plane"/></svg>ትኬት</button>
   <button onclick="go('transfer')"><svg class="ic"><use href="#i-bank"/></svg>ባንክ</button></div>
  <div class="card" style="border:1px solid var(--gold)"><h3>Ethiopian Airlines</h3><p class="mut">የአፍሪካ በረራ ትኬትዎን በዋሕድ Pay ይክፈሉ</p><button class="btn" style="margin-top:0" onclick="go('tickets')">ትኬት ይክፈሉ</button></div>
  <div class="row" style="margin-bottom:10px"><h3>የቅርብ ጊዜ ግብይቶች</h3><a class="gold" href="#" onclick="go('history');return false" style="font-size:13px">ሁሉም</a></div><div id="recent"></div>
 </section>

 <section id="v-topup" class="hidden"><div class="card"><h3>ገንዘብ አስገባ / Add money <span class="mut">(sandbox)</span></h3>
  <label for="tuCur">Currency</label><select id="tuCur"><option>ETB</option><option>USD</option></select>
  <label for="tuAmt">Amount</label><input id="tuAmt" type="number" inputmode="decimal" value="5000" min="1">
  <button class="btn" onclick="topup()">Confirm</button><div id="tuMsg" class="msg"></div></div></section>

 <section id="v-tickets" class="hidden"><div class="card"><h3>የትኬት ክፍያ / Ticket payment</h3><p class="mut">Ethiopian Airlines</p>
  <label for="pnr">የቦታ ማስያዣ ቁጥር / Booking ref (PNR)</label><input id="pnr" maxlength="8" autocapitalize="characters">
  <label for="tkCur">የሚከፍሉበት ገንዘብ / Pay with</label><select id="tkCur"><option>ETB</option><option>USD</option><option>KES</option><option>NGN</option><option>EUR</option></select>
  <button class="btn alt" onclick="quote()">ዋጋ አሳይ / Get quote</button>
  <div id="quote" class="hidden" style="margin-top:14px"></div><div id="tkMsg" class="msg"></div></div></section>

 <section id="v-transfer" class="hidden"><div class="card"><h3>ገንዘብ ላክ / Send money</h3>
  <p class="mut">Africa-wide provider directory · sandbox only</p>
  <label for="countryCode">Destination country</label><select id="countryCode" onchange="loadCountryProviders()"><option value="ET">Ethiopia</option><option value="KE">Kenya</option><option value="GH">Ghana</option><option value="NG">Nigeria</option><option value="UG">Uganda</option><option value="TZ">Tanzania</option><option value="RW">Rwanda</option><option value="ZA">South Africa</option><option value="ZM">Zambia</option><option value="SN">Senegal</option><option value="CI">Côte d’Ivoire</option><option value="CM">Cameroon</option></select>
  <div id="providerDirectory" class="mut" style="margin:10px 0;padding:10px;border:1px solid var(--line);border-radius:10px">Loading provider options…</div>
  <label>Destination rail (demo)</label><div class="chips" id="rails"></div>
  <label for="txWho">Recipient name / account / phone</label><input id="txWho">
  <label for="txFrom">Pay from</label><select id="txFrom"><option>ETB</option><option>USD</option><option>EUR</option><option>KES</option><option>NGN</option></select>
  <label for="txTo">Recipient gets</label><select id="txTo"><option>KES</option><option>ETB</option><option>NGN</option><option>USD</option><option>EUR</option></select>
  <label for="txAmt">Amount</label><input id="txAmt" type="number" inputmode="decimal" min="1">
  <label for="txRef">Reference</label><input id="txRef" maxlength="40">
  <button class="btn" onclick="sendMoney()">Send now</button><div id="txMsg" class="msg"></div></div></section>

 <section id="v-history" class="hidden"><h3 style="margin-bottom:10px">ታሪክ / History</h3><div id="all"></div></section>

 <section id="v-settings" class="hidden"><div class="card"><h3>መገለጫ / Profile</h3>
  <label for="pName">Full name</label><input id="pName"><label for="pContact">Phone / email</label><input id="pContact">
  <button class="btn alt" onclick="saveProfile()">Save</button><div id="pMsg" class="msg"></div></div>
  <div class="card"><h3>Developer API key</h3><div class="key" id="apiKey">••••••••••••</div>
  <button class="btn alt" onclick="showKey()">Show / hide key</button>
  <p class="mut">Send as header <code>X-API-Key</code>. Never share it.</p>
  <a class="gold" href="/docs" target="_blank" rel="noopener">API docs →</a>
  <button class="btn bad" onclick="logout()">ውጣ / Sign out</button></div></section>

 <nav class="nav" aria-label="Main">
  <button id="n-home" class="on" onclick="go('home')"><svg class="ic"><use href="#i-home"/></svg>ዋና</button>
  <button id="n-tickets" onclick="go('tickets')"><svg class="ic"><use href="#i-plane"/></svg>ትኬት</button>
  <button id="n-transfer" onclick="go('transfer')"><svg class="ic"><use href="#i-send"/></svg>ማስተላለፍ</button>
  <button id="n-history" onclick="go('history')"><svg class="ic"><use href="#i-hist"/></svg>ታሪክ</button>
  <button id="n-settings" onclick="go('settings')"><svg class="ic"><use href="#i-set"/></svg>ቅንብር</button></nav>
</main></div>
<script>
let T=sessionStorage.getItem('wt'),U=null,TX=[],hide=false,keyShown=false,mode='l',rail='M-Pesa Mobile Money (Kenya)',lastQ=null;
const $=i=>document.getElementById(i);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=n=>Number(n).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
async function api(p,m='GET',b){
 const r=await fetch(p,{method:m,headers:{'Content-Type':'application/json',...(T?{Authorization:'Bearer '+T}:{})},body:b?JSON.stringify(b):undefined});
 let d={};try{d=await r.json()}catch(e){}
 if(r.status===401&&T&&!p.includes('/auth/')){logout();throw new Error('Session expired')}
 if(!r.ok)throw new Error(Array.isArray(d.detail)?d.detail.map(x=>x.msg).join('; '):(d.detail||'Request failed'));
 return d}
function say(id,t,ok){const e=$(id);e.textContent=t;e.className='msg '+(ok?'s':'e')}
function authTab(m){mode=m;$('tLogin').className=m=='l'?'on':'';$('tReg').className=m=='r'?'on':'';
 $('fReg').classList.toggle('hidden',m=='l');$('fLog').classList.toggle('hidden',m=='r');
 $('authBtn').textContent=m=='l'?'ግባ / Sign In':'መዝግብ / Create wallet'}
async function doAuth(){try{
 const d=mode=='l'?await api('/api/v1/auth/login','POST',{username:$('lUser').value,password:$('pass').value})
  :await api('/api/v1/auth/register','POST',{full_name:$('rName').value,username:$('rUser').value,phone_or_email:$('rContact').value,password:$('pass').value});
 T=d.token;sessionStorage.setItem('wt',T);$('pass').value='';boot()}catch(e){say('authMsg',e.message)}}
function logout(){if(T)fetch('/api/v1/auth/logout',{method:'POST',headers:{Authorization:'Bearer '+T}}).catch(()=>{});
 T=null;U=null;sessionStorage.removeItem('wt');boot()}
async function load(){const d=await api('/api/v1/me');U=d.user;TX=d.transactions;draw()}
function boot(){$('auth').classList.toggle('hidden',!!T);$('app').classList.toggle('hidden',!T);if(T)load().then(()=>go('home')).catch(()=>{})}
function go(v){['home','topup','tickets','transfer','history','settings'].forEach(x=>{$('v-'+x).classList.toggle('hidden',x!=v);const n=$('n-'+x);if(n)n.className=x==v?'on':''});
 if(v=='home'||v=='history')load().catch(()=>{});scrollTo(0,0)}
function toggleBal(){hide=!hide;draw()}
function row(t){const dep=t.tx_type=='DEPOSIT',lab=dep?'Wallet Top-Up':t.tx_type=='TICKET'?'Ticket '+esc(t.reference):esc(t.recipient_name);
 return `<div class="tx"><div><h4>${lab}</h4><p>${esc(t.destination_rail)} • ${esc(t.timestamp)}</p></div><div><div class="${dep?'in':'out'}">${dep?'+':'-'}${esc(t.amount)} ${esc(t.sender_currency)}</div><div class="id">${esc(t.transaction_id)}</div></div></div>`}
function draw(){if(!U)return;$('greet').textContent='ሰላም, '+U.full_name;$('wid').textContent='Verified account · ID: '+U.user_id;
 $('balE').textContent=hide?'•••••• ETB':fmt(U.balance_etb)+' ETB';$('balU').textContent=hide?'Global: ••••• USD':'Global: $'+fmt(U.balance_usd)+' USD';
 $('eye').textContent=hide?'Show Balance':'Hide Balance';
 $('recent').innerHTML=TX.slice(0,4).map(row).join('')||'<p class="mut">No transactions yet.</p>';
 $('all').innerHTML=TX.map(row).join('')||'<p class="mut">No records.</p>';
 $('pName').value=U.full_name;$('pContact').value=U.phone_or_email||'';$('apiKey').textContent=keyShown?U.api_key:'••••••••••••'}
function showKey(){keyShown=!keyShown;draw()}
async function topup(){try{const d=await api('/api/v1/wallet/topup','POST',{currency:$('tuCur').value,amount:$('tuAmt').value});U=d.user;say('tuMsg','Done ✓',1);load()}catch(e){say('tuMsg',e.message)}}
async function quote(){try{const p=$('pnr').value.trim(),c=$('tkCur').value;
 lastQ=await api('/api/v1/tickets/quote?pnr='+encodeURIComponent(p)+'&currency='+c);
 $('quote').innerHTML=`<div class="row mut"><span>በረራ / Route</span><b style="color:#fff">${esc(lastQ.route)}</b></div>
 <div class="row mut" style="margin-top:8px"><span>ዋጋ / Fare</span><span>${esc(lastQ.fare)} ${c}</span></div>
 <div class="row mut" style="margin-top:8px"><span>ክፍያ / Fee</span><span>${esc(lastQ.fee)} ${c}</span></div>
 <div class="row" style="margin-top:12px;border-top:1px solid var(--line);padding-top:12px;font-weight:700"><span>ጠቅላላ / Total</span><span class="gold">${esc(lastQ.total)} ${c}</span></div>
 <button class="btn" onclick="payTicket()">ክፍያ ፈጽም / Pay now</button>`;$('quote').classList.remove('hidden');$('tkMsg').className='msg'}
 catch(e){$('quote').classList.add('hidden');say('tkMsg',e.message)}}
async function payTicket(){try{const d=await api('/api/v1/tickets/pay','POST',{pnr:lastQ.pnr,currency:lastQ.currency});
 U=d.updated_user;draw();$('quote').classList.add('hidden');say('tkMsg','ክፍያው ተሳክቷል ✓ '+d.paid+' · '+d.transaction_id,1)}catch(e){say('tkMsg',e.message)}}
const RAILS=['M-Pesa Mobile Money (Kenya)','Commercial Bank of Ethiopia (CBE)','Telebirr Wallet (Ethiopia)','MTN MoMo / Nigerian Bank','Visa / USD Global','SEPA / Euro Bank'];
function drawRails(){$('rails').innerHTML=RAILS.map((r,i)=>`<button class="chip ${r==rail?'on':''}" onclick="rail=RAILS[${i}];drawRails()">${esc(r)}</button>`).join('')}
async function loadCountryProviders(){try{const c=$('countryCode').value,d=await api('/api/v1/payment/capabilities/'+encodeURIComponent(c));
 const rows=d.providers.map(p=>`<div style="padding:7px 0;border-bottom:1px solid var(--line)"><b style="color:#fff">${esc(p.name)}</b><div>${esc((p.methods||[]).join(', '))}</div><small>${esc(p.integration_status)} · ${esc(p.notes||'')}</small></div>`).join('');
 $('providerDirectory').innerHTML=(rows||'No specifically listed direct provider for this country.')+'<small style="display:block;margin-top:8px;color:var(--bad)">Catalogue only: provider availability and merchant approval must be confirmed. No live transfer is enabled.</small>';
 }catch(e){$('providerDirectory').textContent=e.message}}
async function sendMoney(){try{const d=await api('/api/v1/transfer','POST',{recipient_name:$('txWho').value||'Partner Merchant',destination_rail:rail,sender_currency:$('txFrom').value,receiver_currency:$('txTo').value,amount:$('txAmt').value,merchant_reference:$('txRef').value||'DIRECT-TRANSFER'});
 U=d.updated_user;draw();say('txMsg','DEMO ONLY — no external payment sent · '+d.transaction_id+' · Indicative amount '+d.delivered_amount+' · Fee '+d.total_fee,1)}catch(e){say('txMsg',e.message)}}
async function saveProfile(){try{const d=await api('/api/v1/me/profile','POST',{full_name:$('pName').value,phone_or_email:$('pContact').value});U=d.user;draw();say('pMsg','Saved ✓',1)}catch(e){say('pMsg',e.message)}}
drawRails();boot();if(T)loadCountryProviders();
</script></body></html>'''
