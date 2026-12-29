let token=localStorage.getItem("dad_token")||"";
const $=id=>document.getElementById(id);
async function api(path,method="GET",body=null){
 const h={"Content-Type":"application/json"};if(token)h.Authorization="Bearer "+token;
 const r=await fetch("/api"+path,{method,headers:h,body:body?JSON.stringify(body):null});
 const d=await r.json();if(!r.ok)throw Error(d.detail||"خطا");return d;
}
async function account(kind){try{let d=await api("/"+kind,"POST",{username:$("username").value,password:$("password").value});token=d.token;localStorage.setItem("dad_token",token);$("accountMsg").textContent="ورود موفق بود";}
catch(e){$("accountMsg").textContent=e.message}}
async function joinWorld(){try{let d=await api("/world/join","POST",{server:+$("server").value,country:$("country").value});$("me").textContent=d.message;await loadMe()}catch(e){$("me").textContent=e.message}}
async function loadMe(){try{$("me").textContent=JSON.stringify(await api("/me/"+$("server").value),null,2)}catch(e){$("me").textContent=e.message}}
async function loadMarket(){try{let a=await api("/market");$("market").innerHTML=a.map(x=>`<div class="item">${x.name} — ${x.cost} پول <button onclick="buyItem('${x.item_key}')">خرید ۱ عدد</button></div>`).join("")}catch(e){$("market").textContent=e.message}}
async function buyItem(key){try{await api("/market/buy","POST",{server:+$("server").value,item_key:key,quantity:1});alert("خرید شد");loadMe()}catch(e){alert(e.message)}}
async function loadBuildings(){try{let a=await api("/buildings");$("buildings").innerHTML=Object.entries(a).map(([k,v])=>`<div class="item">${v.name} — ${v.money} پول و ${v.industry} صنعت <button onclick="buildIt('${k}')">ساخت</button></div>`).join("")}catch(e){$("buildings").textContent=e.message}}
async function buildIt(kind){try{let d=await api("/build","POST",{server:+$("server").value,kind});alert(d.message);loadMe()}catch(e){alert(e.message)}}
async function loadPlayers(){try{let a=await api("/players/"+$("server").value);$("players").innerHTML=a.map(x=>`<div class="item">${x.country} — ${x.username}</div>`).join("")}catch(e){$("players").textContent=e.message}}
async function declareWar(){try{let d=await api("/war/declare","POST",{server:+$("server").value,defender:$("enemy").value});$("warMsg").textContent=d.message}catch(e){$("warMsg").textContent=e.message}}
async function init(){try{let s=await api("/status");$("status").textContent=`آنلاین | حساب‌ها: ${s.accounts} | بازیکنان: ${s.players} | سرورها: ${s.servers}`;let c=await api("/creator");$("creator").textContent="سازنده: "+c.creator}catch(e){$("status").textContent="خطا در اتصال"}}
init();
