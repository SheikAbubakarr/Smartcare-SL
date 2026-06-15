document.addEventListener("DOMContentLoaded", async () => {
  protect();
  layout(
    "dashboard",
    `<div class="title"><div><h1>Dashboard</h1><p>Live system overview from your FastAPI backend.</p></div></div><div class="grid stats"><div class="card stat"><div class="sico blue">👥</div><div><h4>Total Patients</h4><b id="p">--</b><small>Live</small></div></div><div class="card stat"><div class="sico green">🩺</div><div><h4>Total Doctors</h4><b id="d">--</b><small>Live</small></div></div><div class="card stat"><div class="sico purple">📅</div><div><h4>Appointments</h4><b id="a">--</b><small>Live</small></div></div><div class="card stat"><div class="sico red">🚨</div><div><h4>Pending</h4><b id="e">--</b><small>Live</small></div></div></div><div class="grid two"><div class="card"><h3>Appointments Overview</h3><div class="linechart"><div class="fakeline"></div></div></div><div class="card"><h3>Department Distribution</h3><div class="donutbox"><div class="donut"></div><div><div class="row"><span>Cardiology</span><b>30%</b></div><div class="row"><span>General Medicine</span><b>25%</b></div><div class="row"><span>Pediatrics</span><b>20%</b></div></div></div></div></div><div class="grid two"><div class="card"><h3>Upcoming Appointments</h3><div id="up"></div></div><div class="card"><h3>Presentation Demo Flow</h3><div class="announcement"><span>✅</span><div><b>Patients</b><p>Create, search, photo, ID card, QR, report, history.</p></div></div><div class="announcement"><span>✅</span><div><b>Doctors</b><p>Public doctors, profile, available, specialization search, upload photo.</p></div></div><div class="announcement"><span>✅</span><div><b>Clinical flow</b><p>Appointments, medical records, prescriptions, lab, pharmacy, billing, emergency and AI.</p></div></div></div></div><div class="grid quick"><a class="card stat" href="patients.html"><div class="sico blue">👤</div><div><b>Patients</b><br><small>Cards, QR, reports</small></div></a><a class="card stat" href="doctors.html"><div class="sico green">🩺</div><div><b>Doctors</b><br><small>Profiles, photos</small></div></a><a class="card stat" href="appointments.html"><div class="sico purple">📅</div><div><b>Appointments</b><br><small>Confirm, complete, cancel</small></div></a><a class="card stat" href="ai.html"><div class="sico orange">🤖</div><div><b>AI Assistant</b><br><small>Symptom checker</small></div></a></div>`,
  );
  try {
    let s = await api("/dashboard/summary");
    p.textContent = s.total_patients ?? 0;
    d.textContent = s.total_doctors ?? 0;
    a.textContent = s.total_appointments ?? 0;
    e.textContent = s.pending_appointments ?? 0;
  } catch {
    toast("Dashboard summary not loaded.");
  }
  try {
    let x = await api("/appointments/");
    up.innerHTML =
      (Array.isArray(x) ? x.slice(0, 4) : [])
        .map(
          (v) =>
            `<div class="announcement"><span>📅</span><div><b>Patient #${v.patient_id} with Doctor #${v.doctor_id}</b><p>${v.appointment_date} ${v.appointment_time} | ${v.reason || "Consultation"} | ${v.status || ""}</p></div></div>`,
        )
        .join("") || "No appointments yet.";
  } catch {
    up.innerHTML = "No appointments found.";
  }
});
