import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.clinic import Clinic, ClinicAdmin, ClinicWidget
from app.models.doctor import Doctor, DoctorService, DoctorSchedule
from app.models.service import Service
from app.models.appointment import Appointment

db = SessionLocal()
polali = db.query(Clinic).filter(Clinic.name.ilike('%Polali%')).first()
if polali:
    print(f"Clinic: {polali.name} (ID: {polali.id})")
    widget = db.query(ClinicWidget).filter(ClinicWidget.clinic_id == polali.id).first()
    if widget:
        print(f"Widget Key: {widget.widget_key} | Theme: {widget.theme_color}")
    docs = db.query(Doctor).filter(Doctor.clinic_id == polali.id).all()
    print("Doctors:")
    for d in docs:
        print(f" - {d.full_name} ({d.id}) | Spec: {d.specialization}")
        links = db.query(DoctorService).filter(DoctorService.doctor_id == d.id).all()
        print(f"   Linked service IDs: {[l.service_id for l in links]}")
        schedules = db.query(DoctorSchedule).filter(DoctorSchedule.doctor_id == d.id).all()
        print(f"   Schedules: {len(schedules)} days")
    svcs = db.query(Service).filter(Service.clinic_id == polali.id).all()
    print("Services:")
    for s in svcs:
        print(f" - {s.name} ({s.id}) | Duration: {s.duration_minutes}m | Fee: {s.fee}")
    appts = db.query(Appointment).filter(Appointment.clinic_id == polali.id).all()
    print(f"Appointments ({len(appts)}):")
    for a in appts:
        print(f" - Ref: {a.reference_number} | Patient: {a.patient_id} | Status: {a.status} | Start: {a.start_time}")
else:
    print("No Polali clinic found")
db.close()
