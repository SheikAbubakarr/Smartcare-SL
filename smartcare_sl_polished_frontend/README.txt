SMARTCARE SL EXACT FRONTEND

Built from your uploaded current app.zip backend.

Run:
1. Start backend:
   uvicorn app.main:app --reload
2. Open this folder with VS Code Live Server.
3. Open login.html.
4. Login using email as username.

Included:
Register/Login, Users Me, Dashboard, Patients, Patient Search, Patient History,
Patient PDF Report, QR Card, ID Card, Patient Photo Upload, Doctors Public/Profile/
Available/Specialization Search/Photo Upload, Services CRUD, Appointments CRUD + Confirm/
Complete/Cancel, Medical Records CRUD, Prescriptions CRUD, Laboratory CRUD, Pharmacy CRUD
+ Low Stock, Billing + Payment Status, Notifications, Emergency CRUD + Queue,
AI Symptom Checker, Audit Logs, Reports page.

If browser requests fail because of CORS, add CORSMiddleware in app/main.py.
