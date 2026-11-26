"""Clinic booking app: book, view and update appointments in Azure SQL.

Logs in to the database with Microsoft Entra (Managed Identity in Azure),
so there is no database password anywhere in the code or settings.
"""
import os
import struct
import time
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pyodbc
from azure.identity import DefaultAzureCredential
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

SQL_SERVER = os.environ.get("SQL_SERVER", "sql-clinic-vyshak6420")
SQL_DATABASE = os.environ.get("SQL_DATABASE", "clinicdb")
CLINIC_TZ = ZoneInfo("Australia/Sydney")
STATUSES = ["Booked", "Completed", "Cancelled", "NoShow"]
TIME_SLOTS = [f"{h:02d}:{m:02d}" for h in range(9, 17) for m in (0, 15, 30, 45)]

CONN_STR = (
    "Driver={ODBC Driver 18 for SQL Server};"
    f"Server=tcp:{SQL_SERVER}.database.windows.net,1433;"
    f"Database={SQL_DATABASE};"
    "Encrypt=yes;TrustServerCertificate=no;Connection Timeout=60;"
)
SQL_COPT_SS_ACCESS_TOKEN = 1256  # tells the ODBC driver we're passing an Entra token

credential = DefaultAzureCredential(exclude_interactive_browser_credential=True)
app = FastAPI(title="Clinic Information System")
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))


def get_connection():
    """Connect with an Entra access token. Retries because the free serverless
    database auto-pauses when idle and takes about a minute to wake up."""
    token = credential.get_token("https://database.windows.net/.default").token
    raw = token.encode("utf-16-le")
    token_struct = struct.pack(f"<I{len(raw)}s", len(raw), raw)
    for attempt in range(4):
        try:
            return pyodbc.connect(CONN_STR, attrs_before={SQL_COPT_SS_ACCESS_TOKEN: token_struct})
        except pyodbc.Error:
            if attempt == 3:
                raise
            time.sleep(15)


def query(sql, *params):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, *params)
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]


def execute(sql, *params):
    with get_connection() as conn:
        conn.cursor().execute(sql, *params)
        conn.commit()


@app.get("/health")
def health():
    """Liveness check used by Azure Container Apps (doesn't touch the database)."""
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    query("SELECT 1 AS ok")
    return {"database": "ok"}


@app.get("/", response_class=HTMLResponse)
def appointments(request: Request, day: str | None = None, doctor_id: int | None = None):
    day = day or datetime.now(CLINIC_TZ).date().isoformat()
    selected = date.fromisoformat(day)
    doctors = query("SELECT DoctorId, FullName FROM dbo.Doctors WHERE IsActive = 1 ORDER BY FullName")
    sql = """
        SELECT a.AppointmentId, a.StartTime, a.Status, a.Reason,
               d.FullName AS Doctor, p.FirstName + ' ' + p.LastName AS Patient
        FROM dbo.Appointments a
        JOIN dbo.Doctors d ON d.DoctorId = a.DoctorId
        JOIN dbo.Patients p ON p.PatientId = a.PatientId
        WHERE a.StartTime >= ? AND a.StartTime < ?
          AND (? IS NULL OR a.DoctorId = ?)
        ORDER BY a.StartTime, d.FullName"""
    rows = query(sql, selected, selected + timedelta(days=1), doctor_id, doctor_id)
    return templates.TemplateResponse(request, "index.html", {
        "rows": rows, "doctors": doctors, "day": day, "doctor_id": doctor_id,
        "statuses": STATUSES,
        "prev_day": (selected - timedelta(days=1)).isoformat(),
        "next_day": (selected + timedelta(days=1)).isoformat(),
        "message": request.query_params.get("msg"),
    })


@app.get("/book", response_class=HTMLResponse)
def book_form(request: Request, error: str | None = None):
    return templates.TemplateResponse(request, "book.html", {
        "doctors": query("SELECT DoctorId, FullName FROM dbo.Doctors WHERE IsActive = 1 ORDER BY FullName"),
        "patients": query("SELECT PatientId, FirstName + ' ' + LastName AS Name FROM dbo.Patients ORDER BY LastName, FirstName"),
        "slots": TIME_SLOTS,
        "today": datetime.now(CLINIC_TZ).date().isoformat(),
        "error": error,
    })


@app.post("/book")
def book(patient_id: int = Form(...), doctor_id: int = Form(...),
         day: str = Form(...), slot: str = Form(...), reason: str = Form("")):
    start = datetime.fromisoformat(f"{day}T{slot}")
    try:
        execute("""INSERT INTO dbo.Appointments (PatientId, DoctorId, StartTime, Reason, Status)
                   VALUES (?, ?, ?, ?, 'Booked')""", patient_id, doctor_id, start, reason or None)
    except pyodbc.IntegrityError:
        # The database's unique index blocked a double booking (requirement FR2)
        return RedirectResponse(f"/book?error=That doctor is already booked at {slot} on {day}. Choose another time.", status_code=303)
    return RedirectResponse(f"/?day={day}&msg=Appointment booked for {slot}.", status_code=303)


@app.post("/appointments/{appointment_id}/status")
def update_status(appointment_id: int, status: str = Form(...), day: str = Form(...)):
    if status not in STATUSES:
        return RedirectResponse(f"/?day={day}&msg=Invalid status.", status_code=303)
    try:
        execute("UPDATE dbo.Appointments SET Status = ? WHERE AppointmentId = ?", status, appointment_id)
    except pyodbc.IntegrityError:
        return RedirectResponse(f"/?day={day}&msg=Can't restore: that slot has been rebooked.", status_code=303)
    return RedirectResponse(f"/?day={day}&msg=Appointment {appointment_id} marked {status}.", status_code=303)
