
const API_BASE="http://127.0.0.1:8000", TOKEN="smartcare_token";
const getToken=()=>localStorage.getItem(TOKEN);
const setToken=t=>localStorage.setItem(TOKEN,t);
function logout(){localStorage.removeItem(TOKEN);location.href="login.html"}
function toast(m){let t=document.querySelector(".toast");if(!t){t=document.createElement("div");t.className="toast";document.body.appendChild(t)}t.textContent=m;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),3300)}
function fileUrl(p){return p?API_BASE+"/"+String(p).replaceAll("\\","/"):"https://ui-avatars.com/api/?name=SmartCare&background=eaf2ff&color=003399"}
function val(id){return document.getElementById(id)?.value || ""}
function num(id){let v=val(id); return v===""?null:Number(v)}
function bool(id){return val(id)==="true"||val(id)===true}
function clean(obj){Object.keys(obj).forEach(k=>{if(obj[k]===null || obj[k]==="" || Number.isNaN(obj[k])) delete obj[k]});return obj}
async function api(path,opt={}){let h=opt.headers||{},b=opt.body;if(!(b instanceof FormData))h["Content-Type"]="application/json";let tok=getToken();if(tok)h.Authorization="Bearer "+tok;let r=await fetch(API_BASE+path,{...opt,headers:h});if(!r.ok)throw new Error(await r.text());let ct=r.headers.get("content-type")||"";return ct.includes("json")?r.json():r.blob()}
async function download(path,name){let blob=await api(path),u=URL.createObjectURL(blob),a=document.createElement("a");a.href=u;a.download=name;a.click();URL.revokeObjectURL(u)}
function protect(){if(!getToken()&&!location.pathname.endsWith("login.html")&&!location.pathname.endsWith("index.html")&&!location.pathname.endsWith("register.html"))location.href="login.html"}
