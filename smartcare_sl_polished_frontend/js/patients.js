
let cache = [];

document.addEventListener("DOMContentLoaded", async () => {
  protect();
  layout("patients", `
    <div class="title"><div><h1>Patients</h1><p>Create, search, update, delete, history, reports, QR, photo ID cards.</p></div><button class="btn" onclick="openPatient()">+ Add Patient</button></div>
    <div class="card">
      <div class="tools"><input id="q" oninput="render()" placeholder="Search name or patient number"><button class="btn sec" onclick="searchPatient()">API Search</button><button class="btn sec" onclick="load()">Reset</button></div>
      <table><thead><tr><th>ID</th><th>Photo</th><th>Patient No</th><th>Name</th><th>Phone</th><th>Blood</th><th>Actions</th></tr></thead><tbody id="body"></tbody></table>
    </div>
    <div id="modal" class="modal hide"><div class="card">
      <div class="title"><h2 id="mt">Patient</h2><button class="btn red" onclick="modal.classList.add('hide')">Close</button></div>
      <div class="form">
        <input id="pid" type="hidden">
        <div class="formrow"><input id="full_name" placeholder="Full name"><select id="gender"><option>Male</option><option>Female</option></select></div>
        <div class="formrow"><input id="date_of_birth" placeholder="YYYY-MM-DD"><input id="phone" placeholder="Phone"></div>
        <div class="formrow"><input id="address" placeholder="Address"><input id="blood_group" placeholder="Blood group"></div>
        <div class="formrow"><input id="allergies" placeholder="Allergies"><input id="chronic_diseases" placeholder="Chronic diseases"></div>
        <input id="emergency_contact" placeholder="Emergency contact"><button class="btn" onclick="savePatient()">Save</button>
      </div></div></div>
    <div id="details" class="modal hide"><div class="card"><div class="title"><h2 id="detailsTitle">Patient Result</h2><button class="btn red" onclick="details.classList.add('hide')">Close</button></div><div id="detailsText"></div></div></div>
  `);
  await load();
  const gs = localStorage.getItem("global_search");
  if (gs) { q.value = gs; localStorage.removeItem("global_search"); render(); }
});

async function load() {
  try { const data = await api("/patients/"); cache = Array.isArray(data) ? data : (data.results || []); render(); }
  catch { toast("Could not load patients"); }
}

function render() {
  const search = (q.value || "").toLowerCase();
  body.innerHTML = cache.filter(p => !search || String(p.full_name || "").toLowerCase().includes(search) || String(p.patient_number || "").toLowerCase().includes(search))
    .map(p => `<tr>
      <td>${p.id}</td><td><img class="photo" src="${fileUrl(p.photo_url)}"></td><td>${p.patient_number || ""}</td><td><b>${p.full_name || ""}</b></td><td>${p.phone || ""}</td><td>${p.blood_group || ""}</td>
      <td><div class="actions">
        <button class="btn sec" onclick="viewOne(${p.id})">View</button><button class="btn sec" onclick="hist(${p.id})">History</button><button class="btn sec" onclick="openPatient(${p.id})">Edit</button><button class="btn sec" onclick="upPhoto(${p.id})">Photo</button>
        <button class="btn sec" onclick="download('/patients/${p.id}/id-card','patient_${p.id}_card.png')">ID Card</button><button class="btn sec" onclick="download('/patients/${p.id}/qr-card','patient_${p.id}_qr.png')">QR</button><button class="btn sec" onclick="download('/patients/${p.id}/report','patient_${p.id}_report.pdf')">PDF</button><button class="btn red" onclick="del(${p.id})">Delete</button>
      </div></td></tr>`).join("");
}

async function searchPatient() {
  try { const data = await api("/patients/search/?query=" + encodeURIComponent(q.value)); cache = data.results || data || []; render(); }
  catch { toast("Search failed"); }
}

function openPatient(id = null) {
  modal.classList.remove("hide"); mt.textContent = id ? "Update Patient" : "Register Patient"; pid.value = "";
  ["full_name","gender","date_of_birth","phone","address","blood_group","allergies","chronic_diseases","emergency_contact"].forEach(f => document.getElementById(f).value = "");
  if (id) { const p = cache.find(x => x.id === id); pid.value = id; Object.keys(p || {}).forEach(k => { if (document.getElementById(k)) document.getElementById(k).value = p[k] || ""; }); }
}

async function savePatient() {
  const payload = clean({full_name:val("full_name"),gender:val("gender"),date_of_birth:val("date_of_birth"),phone:val("phone"),address:val("address"),blood_group:val("blood_group"),allergies:val("allergies"),chronic_diseases:val("chronic_diseases"),emergency_contact:val("emergency_contact")});
  try {
    if (pid.value) await api("/patients/" + pid.value, {method:"PUT", body:JSON.stringify(payload)});
    else await api("/patients/", {method:"POST", body:JSON.stringify(payload)});
    toast("Patient saved"); modal.classList.add("hide"); load();
  } catch { toast("Save failed"); }
}

async function viewOne(id) {
  try { const p = await api("/patients/" + id); details.classList.remove("hide"); detailsTitle.textContent = "Patient Profile"; detailsText.innerHTML = detailCard(p.full_name || "Patient", p, p.photo_url); }
  catch { toast("View failed"); }
}

async function hist(id) {
  try {
    const h = await api("/patients/" + id + "/history");
    details.classList.remove("hide"); detailsTitle.textContent = "Patient Medical History";
    detailsText.innerHTML = `<div class="detail-grid"><div class="detail-item"><b>Patient ID</b><span>${h.patient_id}</span></div><div class="detail-item"><b>Total Appointments</b><span>${(h.appointments||[]).length}</span></div><div class="detail-item"><b>Total Medical Records</b><span>${(h.medical_records||[]).length}</span></div><div class="detail-item"><b>Total Prescriptions</b><span>${(h.prescriptions||[]).length}</span></div></div>${historyBlock("Appointments", h.appointments)}${historyBlock("Medical Records", h.medical_records)}${historyBlock("Prescriptions", h.prescriptions)}`;
  } catch { toast("History failed"); }
}

function historyBlock(title, items) {
  return `<div class="history-section"><h3>${title}</h3><div class="history-list">${(items || []).map(item => `<div class="history-card">${Object.entries(item).map(([k,v]) => `<p><b>${k.replaceAll("_"," ")}:</b> ${niceValue(v)}</p>`).join("")}</div>`).join("") || "<p class='small'>No records found.</p>"}</div></div>`;
}

async function del(id) { if (confirm("Delete patient?")) try { await api("/patients/" + id, {method:"DELETE"}); toast("Deleted"); load(); } catch { toast("Delete failed"); } }

function upPhoto(id) {
  const input = document.createElement("input"); input.type = "file"; input.accept = "image/*";
  input.onchange = async () => { const fd = new FormData(); fd.append("file", input.files[0]); try { await api(`/patients/${id}/upload-photo`, {method:"POST", body:fd}); toast("Photo uploaded"); load(); } catch { toast("Upload failed"); } };
  input.click();
}
