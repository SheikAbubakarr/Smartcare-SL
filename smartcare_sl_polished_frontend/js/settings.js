
document.addEventListener("DOMContentLoaded", async () => {
  protect();
  layout("settings", `<div class="title"><div><h1>Settings / Profile</h1><p>Manage your account view and system appearance.</p></div></div><div class="grid two"><div class="card"><h3>My Profile</h3><div id="profileBox">Loading...</div></div><div class="card"><h3>Appearance</h3><p class="muted">Choose how SmartCare SL should look during your presentation.</p><div class="theme-options"><button class="theme-chip" onclick="setTheme('light')">☀️ Light Mode</button><button class="theme-chip" onclick="setTheme('dark')">🌙 Dark Mode</button><button class="theme-chip" onclick="setTheme('animated')">✨ Animated Medical Theme</button></div><hr style="border:0;border-top:1px solid var(--line);margin:18px 0"><h3>System Connection</h3><p><b>API Base URL:</b> http://127.0.0.1:8000</p><p class="warn">If frontend pages fail, confirm FastAPI is running and CORS is enabled.</p></div></div>`);
  try { const me = await api("/users/me"); profileBox.innerHTML = detailCard(me.full_name || me.email || "User Profile", me); }
  catch { profileBox.innerHTML = "<p>Could not load profile.</p>"; }
});
function setTheme(mode){if(mode==="dark"){document.body.classList.add("dark-mode");localStorage.setItem("smartcare_theme","dark");toast("Dark mode activated")}else{document.body.classList.remove("dark-mode");localStorage.setItem("smartcare_theme","light");toast(mode==="animated"?"Animated medical theme active":"Light mode activated")}}
