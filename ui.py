"""Mobile web UI for WingsPay (served by main.py). Dark navy + gold, Amharic/English."""
PAGE = r'''<!DOCTYPE html>
<html lang="am"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>WingsPay</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Noto+Sans+Ethiopic:wght@400;600;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;font-family:Inter,"Noto Sans Ethiopic",system-ui,sans-serif}
:root{--bg:#F5F6F7;--card:#FFFFFF;--line:#DCE2E8;--mut:#667487;--gold:#B69A62;--navy:#102438;--navy2:#1B3045;--ok:#287A57;--bad:#A84444;--ink:#253449}
body{margin:0;background:#E9EDF1;color:var(--ink);display:flex;justify-content:center}
.shell{width:100%;max-width:480px;min-height:100vh;background:var(--bg);padding:0 18px 92px;position:relative}
.top{display:flex;justify-content:space-between;align-items:center;padding:20px 0 14px}
.brand{display:flex;align-items:center;gap:9px;font-weight:700;font-size:20px;letter-spacing:-.7px;color:var(--navy)}.brand b{color:var(--gold)}
.brandmark{width:40px;height:32px;flex:none}.brandmark path{fill:none;stroke:var(--gold);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.footer{border-top:1px solid var(--line);padding:18px 4px 22px;margin-top:20px;text-align:center;color:var(--mut);font-size:11px;letter-spacing:.2px}.footer strong{color:var(--navy);font-size:13px;letter-spacing:.5px}
.pill{font-size:10px;font-weight:700;color:var(--navy);border:1px solid var(--line);border-radius:20px;padding:4px 9px}
.card{background:var(--card);border-radius:12px;padding:16px;margin-bottom:14px}
.mut{color:var(--mut);font-size:13px}.gold{color:var(--navy)}
h3{margin:0;font-size:16px}.row{display:flex;justify-content:space-between;align-items:center;gap:8px}
label{display:block;margin:12px 0 5px;font-size:12px;color:var(--mut);font-weight:600}
input,select{width:100%;min-height:48px;border-radius:12px;border:1px solid var(--line);background:#fff;color:var(--ink);padding:0 14px;font-size:16px}
input:focus,select:focus{outline:2px solid var(--navy)}
.btn{width:100%;min-height:52px;margin-top:16px;border:0;border-radius:14px;background:var(--navy);color:#fff;font-weight:700;font-size:16px;cursor:pointer}
.btn.alt{background:#fff;color:var(--navy);border:1px solid var(--line)}.btn.bad{background:transparent;color:var(--bad);border:1px solid var(--bad)}
.bal{font-size:34px;font-weight:700;color:var(--navy);margin:6px 0}
.q{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:14px}
.q button{background:var(--card);border:1px solid var(--line);border-radius:12px;min-height:78px;color:var(--ink);font-size:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;cursor:pointer}
.ic{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.tx{display:flex;justify-content:space-between;gap:10px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:9px}
.tx h4{margin:0 0 3px;font-size:14px}.tx p{margin:0;font-size:11px;color:var(--mut)}
.in{color:#5fe39a}.out{color:var(--bad)}.id{font-size:10px;color:var(--mut);font-family:monospace;text-align:right}
.chips{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.chip{min-height:44px;border-radius:10px;border:1px solid var(--line);background:#fff;color:var(--ink);font-size:12px;cursor:pointer}
.chip.on{border-color:var(--gold);background:#F5F0E6;color:var(--ink);font-weight:700}
.msg{margin-top:12px;padding:10px;border-radius:10px;font-size:13px;display:none}
.msg.e{display:block;background:#F8EAEA;color:var(--bad)}.msg.s{display:block;background:#E8F2EC;color:var(--ok)}
.tabs{display:flex;background:#EEF1F4;border-radius:10px;padding:4px;margin-bottom:8px}
.tabs button{flex:1;min-height:44px;border:0;border-radius:8px;background:none;color:var(--mut);font-weight:700;cursor:pointer}
.tabs .on{background:var(--navy);color:#fff}
.nav{position:fixed;bottom:0;width:100%;max-width:480px;height:72px;background:#fff;border-top:1px solid var(--line);display:flex;justify-content:space-around;align-items:center;padding-bottom:env(safe-area-inset-bottom)}
.nav button{background:none;border:0;color:var(--mut);font-size:11px;display:flex;flex-direction:column;align-items:center;gap:4px;min-width:60px;min-height:48px;cursor:pointer}
.nav .on{color:var(--navy)}.hidden{display:none!important}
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
<div class="top"><div class="brand" aria-label="WingsPay"><svg class="brandmark" viewBox="0 0 100 64" role="img" aria-label="Wings"><path d="M48 31C34 15 17 9 3 8c12 10 20 20 26 29-9-5-18-7-27-7 13 8 24 17 34 26 4-8 8-16 12-25 4 9 8 17 12 25 10-9 21-18 34-26-9 0-18 2-27 7 6-9 14-19 26-29-14 1-31 7-45 23Z"/></svg><span>Wings<b>Pay</b></span></div><div class="pill">EAG CONTINENTAL RAILS</div></div>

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
   <button onclick="go('transfer')"><svg class="ic"><use href="#i-send"/></svg>Transfer</button>
   <button onclick="go('receive')"><svg class="ic"><use href="#i-plus"/></svg>ተቀበል</button>
   <button onclick="go('tickets')"><svg class="ic"><use href="#i-plane"/></svg>Airline</button>
   <button onclick="go('airline-services')"><svg class="ic"><use href="#i-bank"/></svg>Services</button></div>
  <div class="card" style="border:1px solid var(--gold)"><h3>Ethiopian Airlines</h3><p class="mut">Sandbox booking demonstration · Official airline API not connected</p><button class="btn" style="margin-top:0" onclick="go('tickets')">ትኬት ይክፈሉ</button></div>
  <div class="row" style="margin-bottom:10px"><h3>የቅርብ ጊዜ ግብይቶች</h3><a class="gold" href="#" onclick="go('history');return false" style="font-size:13px">ሁሉም</a></div><div id="recent"></div>
 </section>

 <section id="v-receive" class="hidden"><div class="card"><h3>ገንዘብ ጨምር / Add money</h3>
  <p class="mut">SantimPay hosted checkout · Sandbox mode. Use an Ethiopian phone number in +251 format. Your wallet is credited only after the provider confirms payment.</p>
  <label for="spAmount">Amount (ETB, minimum 5)</label><input id="spAmount" type="number" min="5" step="0.01" inputmode="decimal" value="100">
  <label for="spPhone">Phone number (+2519XXXXXXXX)</label><input id="spPhone" type="tel" placeholder="+251911111111" autocomplete="tel">
  <label for="spReason">Payment reason</label><input id="spReason" value="WingsPay wallet deposit" maxlength="120">
  <button class="btn" onclick="startSantimPayCheckout()">Continue to SantimPay</button><div id="spMsg" class="msg"></div>
  <div style="border-top:1px solid var(--line);margin-top:16px;padding-top:14px"><h3 style="font-size:14px">Check payment status</h3>
  <label for="spOrderId">WingsPay order ID</label><input id="spOrderId" placeholder="WPG-…">
  <button class="btn alt" onclick="checkSantimPayOrder()">Check status</button><div id="spStatusMsg" class="msg"></div></div>
  <div class="key" style="color:var(--navy)">Wallet ID: <span id="receiveId"></span></div>
 </div></section>

 <section id="v-tickets" class="hidden"><div class="card"><h3>የትኬት ክፍያ / Ticket payment</h3><p class="mut">Ethiopian Airlines</p>
  <label for="pnr">የቦታ ማስያዣ ቁጥር / Booking ref (PNR)</label><input id="pnr" maxlength="8" autocapitalize="characters">
  <label for="tkCur">የሚከፍሉበት ገንዘብ / Pay with</label><select id="tkCur"><option>ETB</option><option>USD</option><option>KES</option><option>NGN</option><option>EUR</option></select>
  <button class="btn alt" onclick="quote()">ዋጋ አሳይ / Get quote</button>
  <div id="quote" class="hidden" style="margin-top:14px"></div><div id="tkMsg" class="msg"></div></div></section>

 <section id="v-airline-services" class="hidden"><div class="card"><h3>Ethiopian Airlines · Service payments</h3>
  <p class="mut">Choose an airline service, enter flight and passenger details, then pay from your WingsPay balance. Sandbox only; service fulfilment requires official airline integration.</p>
  <label for="airService">Service</label><select id="airService"><option>In-flight Food & Beverage</option><option>Extra Baggage Payment</option><option>In-flight Wi-Fi</option><option>Airport Services / Partner Merchant</option><option>Lounge Payment</option><option>Travel Packages</option><option>QR Scan & Pay — Onboard Cashier</option></select>
  <label for="airPassenger">Passenger name</label><input id="airPassenger">
  <label for="airFlight">Flight number</label><input id="airFlight" placeholder="e.g. ET302">
  <label for="airAmount">Amount</label><input id="airAmount" type="number" min="1" inputmode="decimal">
  <label for="airCurrency">Pay with</label><select id="airCurrency"><option>ETB</option><option>USD</option><option>KES</option><option>NGN</option><option>EUR</option></select>
  <button class="btn" onclick="payAirlineService()">Pay for service</button><div id="airMsg" class="msg"></div></div></section>

 <section id="v-transfer" class="hidden"><div class="card"><h3>Transfer / ማስተላለፍ</h3><p class="mut">Choose a destination category and provider. Sandbox simulation only; no external funds are sent.</p>
  <label for="transferType">Destination category</label><select id="transferType" onchange="updateProviders()"><option value="Wallet">Wallet</option><option value="Bank">Bank</option></select>
  <label for="provider">Select provider / network</label><select id="provider"></select>
  <label for="countryCode">Check provider directory by destination country</label><select id="countryCode" onchange="loadProviderDirectory()"><option value="ET">Ethiopia</option><option value="KE">Kenya</option><option value="GH">Ghana</option><option value="NG">Nigeria</option><option value="RW">Rwanda</option><option value="UG">Uganda</option><option value="TZ">Tanzania</option><option value="ZM">Zambia</option><option value="SN">Senegal</option><option value="CI">Côte d’Ivoire</option></select>
  <div id="providerDirectory" class="mut" style="margin:10px 0;padding:12px;border:1px solid var(--line);border-radius:10px">Loading provider directory…</div>
  <label for="txWho">Recipient name / account / phone</label><input id="txWho">
  <label for="txFrom">Pay from</label><select id="txFrom"><option>ETB</option><option>USD</option><option>EUR</option><option>KES</option><option>NGN</option></select>
  <label for="txTo">Recipient gets</label><select id="txTo"><option>KES</option><option>ETB</option><option>NGN</option><option>USD</option><option>EUR</option></select>
  <label for="txAmt">Amount</label><input id="txAmt" type="number" inputmode="decimal" min="1">
  <p class="mut">Transaction reference is generated automatically after the payment request is processed.</p>
  <button class="btn" onclick="sendMoney()">Continue transfer</button><div id="txMsg" class="msg"></div></div></section>

 <section id="v-history" class="hidden"><h3 style="margin-bottom:10px">ታሪክ / History</h3><div id="all"></div></section>

 <section id="v-settings" class="hidden"><div class="card"><h3>መገለጫ / Profile</h3>
  <label for="pName">Full name</label><input id="pName"><label for="pContact">Phone / email</label><input id="pContact">
  <button class="btn alt" onclick="saveProfile()">Save</button><div id="pMsg" class="msg"></div></div>
  <div class="card"><h3>Developer resources</h3><p class="mut">SantimPay sandbox checkout is supported when test credentials are configured. Cross-border transfer rails and the official airline API are not connected.</p>
  <a class="gold" href="/docs" target="_blank" rel="noopener">Open API docs</a>
  <button class="btn bad" onclick="logout()">ውጣ / Sign out</button></div></section>

 <nav class="nav" aria-label="Main">
  <button id="n-home" class="on" onclick="go('home')"><svg class="ic"><use href="#i-home"/></svg>ዋና</button>
  <button id="n-tickets" onclick="go('tickets')"><svg class="ic"><use href="#i-plane"/></svg>ትኬት</button>
  <button id="n-transfer" onclick="go('transfer')"><svg class="ic"><use href="#i-send"/></svg>ማስተላለፍ</button>
  <button id="n-history" onclick="go('history')"><svg class="ic"><use href="#i-hist"/></svg>ታሪክ</button>
  <button id="n-settings" onclick="go('settings')"><svg class="ic"><use href="#i-set"/></svg>ቅንብር</button></nav>
</main><footer class="footer"><strong>WingsPay</strong><div>Fly Further. Pay Smarter.</div><div>© 2026 WingsPay · Secure payment experience</div></footer></div>
<script>
let T=sessionStorage.getItem('wt'),U=null,TX=[],hide=false,mode='l',rail='M-Pesa Mobile Money (Kenya)',lastQ=null;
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
function boot(){$('auth').classList.toggle('hidden',!!T);$('app').classList.toggle('hidden',!T);if(T)load().then(()=>{go('home');loadProviderDirectory();checkSantimPayReturn()}).catch(()=>{})}
function go(v){['home','receive','tickets','airline-services','transfer','history','settings'].forEach(x=>{$('v-'+x).classList.toggle('hidden',x!=v);const n=$('n-'+x);if(n)n.className=x==v?'on':''});
 if(v=='home'||v=='history')load().catch(()=>{});scrollTo(0,0)}
function toggleBal(){hide=!hide;draw()}
function row(t){const dep=t.tx_type=='DEPOSIT',lab=dep?'Sandbox Deposit':t.tx_type=='TICKET'?'Ticket '+esc(t.reference):esc(t.recipient_name);
 return `<div class="tx"><div><h4>${lab}</h4><p>${esc(t.destination_rail)} • ${esc(t.timestamp)} · ${esc(t.status)}</p></div><div><div class="${dep?'in':'out'}">${dep?'+':'-'}${esc(t.amount)} ${esc(t.sender_currency)}</div><div class="id">${esc(t.reference||t.transaction_id)}</div><div class="id">${esc(t.transaction_id)}</div></div></div>`}
function draw(){if(!U)return;$('greet').textContent='ሰላም, '+U.full_name;$('wid').textContent='Sandbox wallet · ID: '+U.user_id;
 $('balE').textContent=hide?'•••••• ETB':fmt(U.balance_etb)+' ETB';$('balU').textContent=hide?'Global: ••••• USD':'Global: $'+fmt(U.balance_usd)+' USD';
 $('eye').textContent=hide?'Show Balance':'Hide Balance';
 $('recent').innerHTML=TX.slice(0,4).map(row).join('')||'<p class="mut">No transactions yet.</p>';
 $('all').innerHTML=TX.map(row).join('')||'<p class="mut">No records.</p>';
 $('pName').value=U.full_name;$('pContact').value=U.phone_or_email||'';$('receiveId').textContent=U.user_id}
async function quote(){try{const p=$('pnr').value.trim(),c=$('tkCur').value;
 lastQ=await api('/api/v1/tickets/quote?pnr='+encodeURIComponent(p)+'&currency='+c);
 $('quote').innerHTML=`<div class="row mut"><span>በረራ / Route</span><b style="color:var(--ink)">${esc(lastQ.route)}</b></div>
 <div class="row mut" style="margin-top:8px"><span>ዋጋ / Fare</span><span>${esc(lastQ.fare)} ${c}</span></div>
 <div class="row mut" style="margin-top:8px"><span>ክፍያ / Fee</span><span>${esc(lastQ.fee)} ${c}</span></div>
 <div class="row" style="margin-top:12px;border-top:1px solid var(--line);padding-top:12px;font-weight:700"><span>ጠቅላላ / Total</span><span class="gold">${esc(lastQ.total)} ${c}</span></div>
 <button class="btn" onclick="payTicket()">ክፍያ ፈጽም / Pay now</button>`;$('quote').classList.remove('hidden');$('tkMsg').className='msg'}
 catch(e){$('quote').classList.add('hidden');say('tkMsg',e.message)}}
async function payTicket(){try{const d=await api('/api/v1/tickets/pay','POST',{pnr:lastQ.pnr,currency:lastQ.currency});
 U=d.updated_user;draw();$('quote').classList.add('hidden');say('tkMsg','SANDBOX ONLY · Demo payment recorded: '+d.paid+' · No airline ticket was issued. Reference: '+d.transaction_id,1)}catch(e){say('tkMsg',e.message)}}
const PROVIDERS={Wallet:['Telebirr Wallet (Ethiopia)','M-Pesa Mobile Money (Kenya)','MTN MoMo (Africa)'],Bank:['Commercial Bank of Ethiopia (CBE)','Nigerian Bank Transfer','Visa / USD Global','SEPA / Euro Bank']};
function updateProviders(){const type=$('transferType').value;$('provider').innerHTML=PROVIDERS[type].map(x=>`<option>${esc(x)}</option>`).join('')}
async function loadProviderDirectory(){try{
 const country=$('countryCode').value;
 const [all,local]=await Promise.all([api('/api/v1/payment/providers'),api('/api/v1/payment/capabilities/'+encodeURIComponent(country))]);
 const cards=all.providers.map(p=>`<div style="padding:8px 0;border-bottom:1px solid var(--line)"><b style="color:var(--navy)">${esc(p.name)}</b><div>${esc((p.methods||[]).join(', '))} · ${esc((p.directions||[]).join(', '))}</div><small>${esc(p.integration_status)} — ${esc(p.notes||'')}</small></div>`).join('');
 const localNames=local.providers.map(p=>p.name).join(', ')||'No direct country listing in this catalogue';
 $('providerDirectory').innerHTML=`<b>Country check: ${esc(country)}</b><div>${esc(localNames)}</div><div style="margin-top:8px"><b>Provider directory</b>${cards}</div><small style="display:block;margin-top:8px;color:var(--bad)">Directory only: no provider is connected. Country listing does not mean WingsPay has merchant approval or live payout access.</small>`;
 }catch(e){$('providerDirectory').textContent='Provider directory unavailable: '+e.message}}

async function startSantimPayCheckout(){try{
 const origin=window.location.origin;
 const d=await api('/api/v1/payment/santimpay/checkout','POST',{amount:$('spAmount').value,phone_number:$('spPhone').value.trim(),reason:$('spReason').value.trim(),success_url:origin+'/?sp_return=success',failure_url:origin+'/?sp_return=failure',cancel_url:origin+'/?sp_return=cancel',notify_url:origin+'/api/v1/payment/santimpay/callback'});
 $('spOrderId').value=d.order_id;say('spMsg','Payment request created. Opening secure SantimPay checkout. Order: '+d.order_id,1);window.location.assign(d.checkout_url);
 }catch(e){say('spMsg',e.message)}}
async function checkSantimPayOrder(){try{const id=$('spOrderId').value.trim();if(!id)throw new Error('Enter the WingsPay order ID.');const d=await api('/api/v1/payment/santimpay/orders/'+encodeURIComponent(id));say('spStatusMsg','SantimPay status: '+d.status+' · '+d.amount+(d.status==='COMPLETED'?' · Wallet credited after verification.':''),d.status==='COMPLETED')}catch(e){say('spStatusMsg',e.message)}}
async function checkSantimPayReturn(){const q=new URLSearchParams(window.location.search),id=q.get('order_id');if(!id)return;$('spOrderId').value=id;go('receive');await checkSantimPayOrder();history.replaceState({},document.title,window.location.pathname)}
async function sendMoney(){try{const d=await api('/api/v1/transfer','POST',{recipient_name:$('txWho').value||'Partner Merchant',destination_rail:$('provider').value,sender_currency:$('txFrom').value,receiver_currency:$('txTo').value,amount:$('txAmt').value});
 U=d.updated_user;draw();say('txMsg','SANDBOX ONLY · No money was sent. Estimated recipient amount: '+d.delivered_amount+' · Fee: '+d.total_fee+' · Generated reference: '+d.reference,1)}catch(e){say('txMsg',e.message)}}
async function payAirlineService(){try{const d=await api('/api/v1/airline/services/pay','POST',{service:$('airService').value,passenger_name:$('airPassenger').value,flight_number:$('airFlight').value,currency:$('airCurrency').value,amount:$('airAmount').value});U=d.updated_user;draw();say('airMsg','SANDBOX ONLY · '+d.paid+' · Generated reference: '+d.reference,1)}catch(e){say('airMsg',e.message)}}
async function saveProfile(){try{const d=await api('/api/v1/me/profile','POST',{full_name:$('pName').value,phone_or_email:$('pContact').value});U=d.user;draw();say('pMsg','Saved ✓',1)}catch(e){say('pMsg',e.message)}}
updateProviders();boot();
</script></body></html>'''
