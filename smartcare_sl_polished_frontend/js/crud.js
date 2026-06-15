
function crudPage(active, title, endpoint, fields, casts = {}) {
  let rows = [];

  document.addEventListener("DOMContentLoaded", async () => {
    protect();
    layout(active, `
      <div class="title"><div><h1>${title}</h1><p>Create, view, update and delete ${title.toLowerCase()}.</p></div><button class="btn" onclick="openC()">+ Create</button></div>
      <div class="card"><div class="tools"><input id="q" oninput="renderC()" placeholder="Search..."><button class="btn sec" onclick="loadC()">Refresh</button></div><table><thead><tr><th>ID</th>${fields.slice(0,4).map(f=>`<th>${f.label}</th>`).join("")}<th>Actions</th></tr></thead><tbody id="body"></tbody></table></div>
      <div id="modal" class="modal hide"><div class="card"><div class="title"><h2>${title}</h2><button class="btn red" onclick="modal.classList.add('hide')">Close</button></div><div class="form"><input id="rid" type="hidden">${fields.map(f=>`<input id="${f.name}" placeholder="${f.label}">`).join("")}<button class="btn" onclick="saveC()">Save</button></div></div></div>
      <div id="viewModal" class="modal hide"><div class="card"><div class="title"><h2 id="viewTitle">${title} Details</h2><button class="btn red" onclick="viewModal.classList.add('hide')">Close</button></div><div id="viewBody"></div></div></div>
    `);
    await loadC();
    const gs = localStorage.getItem("global_search");
    if (gs && document.getElementById("q")) { q.value = gs; localStorage.removeItem("global_search"); renderC(); }
  });

  async function loadC() {
    try { rows = await api(endpoint + "/"); renderC(); }
    catch { toast("Could not load " + title); }
  }

  function renderC() {
    const s = (q?.value || "").toLowerCase();
    body.innerHTML = (Array.isArray(rows) ? rows : [])
      .filter(r => !s || JSON.stringify(r).toLowerCase().includes(s))
      .map(r => `<tr><td>${r.id}</td>${fields.slice(0,4).map(f=>`<td>${r[f.name] ?? ""}</td>`).join("")}<td><div class="actions"><button class="btn sec" onclick="viewC(${r.id})">View</button><button class="btn sec" onclick="openC(${r.id})">Edit</button><button class="btn red" onclick="delC(${r.id})">Delete</button></div></td></tr>`)
      .join("") || `<tr><td colspan="6">No records.</td></tr>`;
  }

  function openC(id = null) {
    modal.classList.remove("hide"); rid.value = "";
    fields.forEach(f => document.getElementById(f.name).value = "");
    if (id) { const r = rows.find(x => x.id === id); rid.value = id; fields.forEach(f => document.getElementById(f.name).value = r?.[f.name] ?? ""); }
  }

  function buildPayload() {
    const payload = {};
    fields.forEach(f => {
      let v = document.getElementById(f.name).value;
      if (v === "") return;
      if (casts[f.name] === "number") v = Number(v);
      if (casts[f.name] === "boolean") v = v === "true" || v === true;
      payload[f.name] = v;
    });
    return payload;
  }

  async function saveC() {
    try {
      if (rid.value) await api(endpoint + "/" + rid.value, {method:"PUT", body:JSON.stringify(buildPayload())});
      else await api(endpoint + "/", {method:"POST", body:JSON.stringify(buildPayload())});
      toast("Saved"); modal.classList.add("hide"); loadC();
    } catch { toast("Save failed"); }
  }

  async function viewC(id) {
    try { const row = rows.find(x => x.id === id) || await api(endpoint + "/" + id); viewModal.classList.remove("hide"); viewTitle.textContent = title + " Details"; viewBody.innerHTML = detailCard(title + " #" + id, row); }
    catch { toast("View failed"); }
  }

  async function delC(id) {
    if (confirm("Delete record?")) try { await api(endpoint + "/" + id, {method:"DELETE"}); toast("Deleted"); loadC(); } catch { toast("Delete failed"); }
  }

  window.loadC=loadC; window.renderC=renderC; window.openC=openC; window.saveC=saveC; window.viewC=viewC; window.delC=delC;
}
