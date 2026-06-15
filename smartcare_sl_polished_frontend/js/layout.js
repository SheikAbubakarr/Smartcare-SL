
function navItem(file, ico, name, active) {
  const key = name.toLowerCase().replaceAll(" ", "-");
  return `<a href="${file}" class="${active === key ? "active" : ""}"><span class="ico">${ico}</span><span>${name}</span></a>`;
}

function layout(active, html) {
  document.body.innerHTML = `
    <div class="app">
      <aside class="sidebar">
        <div class="brand"><div class="logo">✚</div><div><h2>SmartCare SL</h2><p>Hospital Management System</p></div></div>
        <nav class="nav">
          ${navItem("dashboard.html","🏠","Dashboard",active)}
          ${navItem("patients.html","👤","Patients",active)}
          ${navItem("doctors.html","🩺","Doctors",active)}
          ${navItem("services.html","🏥","Clinic Services",active)}
          ${navItem("appointments.html","📅","Appointments",active)}
          ${navItem("medical-records.html","📋","Medical Records",active)}
          ${navItem("prescriptions.html","💉","Prescriptions",active)}
          ${navItem("laboratory.html","🧪","Laboratory",active)}
          ${navItem("pharmacy.html","💊","Pharmacy",active)}
          ${navItem("billing.html","💳","Billing",active)}
          ${navItem("notifications.html","🔔","Notifications",active)}
          ${navItem("emergency.html","🚨","Emergency Queue",active)}
          ${navItem("ai.html","🤖","AI Symptom Checker",active)}
          ${navItem("audit-logs.html","🛡️","Audit Logs",active)}
          ${navItem("reports.html","📄","Reports",active)}
          ${navItem("settings.html","⚙️","Settings",active)}
        </nav>
        <div class="admin" onclick="location.href='settings.html'" style="cursor:pointer">
          <div class="ava">AD</div><div><b>Admin User</b><br><small>System Administrator</small></div>
        </div>
      </aside>
      <main class="main">
        <header class="top">
          <div class="menu-btn" onclick="toggleSidebar()">☰</div>
          <div class="search"><span>🔎</span><input id="globalSearch" placeholder="Search patients, doctors, appointments..." onkeydown="globalSearch(event)"></div>
          <button class="logout" onclick="logout()">↪ Logout</button>
        </header>
        <section class="content">${html}</section>
      </main>
    </div>
    <div class="toast"></div>`;
  if (localStorage.getItem("smartcare_theme") === "dark") document.body.classList.add("dark-mode");
}

function toggleSidebar() { document.body.classList.toggle("sidebar-collapsed"); }

function globalSearch(event) {
  if (event.key !== "Enter") return;
  const value = event.target.value.trim();
  if (!value) return;
  localStorage.setItem("global_search", value);
  const menu = prompt("Search where?\n1 = Patients\n2 = Doctors\n3 = Appointments\n4 = Pharmacy\n5 = Audit Logs");
  if (menu === "1") location.href = "patients.html";
  else if (menu === "2") location.href = "doctors.html";
  else if (menu === "3") location.href = "appointments.html";
  else if (menu === "4") location.href = "pharmacy.html";
  else if (menu === "5") location.href = "audit-logs.html";
  else location.href = "patients.html";
}

function niceValue(value) {
  if (value === null || value === undefined || value === "") return "N/A";
  if (typeof value === "object") return JSON.stringify(value, null, 2);
  return value;
}

function detailCard(title, data, photoUrl = null) {
  const fields = Object.entries(data || {})
    .filter(([key]) => key !== "photo_url")
    .map(([key, value]) => `<div class="detail-item"><b>${key.replaceAll("_"," ").toUpperCase()}</b><span>${niceValue(value)}</span></div>`)
    .join("");
  const image = photoUrl
    ? fileUrl(photoUrl)
    : `https://ui-avatars.com/api/?name=${encodeURIComponent(title)}&background=eaf2ff&color=003399`;
  return `<div class="profile-hero"><img src="${image}" alt="Photo"><div style="flex:1"><h2>${title}</h2><div class="detail-grid">${fields}</div></div></div>`;
}
