import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.clinic import Clinic, ClinicAdmin
from app.models.doctor import Doctor, DoctorSchedule
from app.models.service import Service

db = SessionLocal()

print("--- CLINICS & ADMINS ---")
for a in db.query(ClinicAdmin).all():
    c = db.query(Clinic).filter(Clinic.id == a.clinic_id).first()
    print(f"Clinic: {c.name if c else a.clinic_id} | Email: {a.email} | Name: {a.full_name} | Role: {a.role}")

print("\n--- DOCTORS ---")
for d in db.query(Doctor).all():
    print(f"Doctor: {d.full_name} | Spec: {d.specialization} | Active: {d.is_active} | ClinicID: {d.clinic_id}")
    for col in d.__table__.columns:
        print(f"   {col.name}: {getattr(d, col.name)}")

print("\n--- DOCTOR SCHEDULES ---")
for s in db.query(DoctorSchedule).all():
    print(f"Schedule DocID: {s.doctor_id} | Day: {s.day_of_week} | {s.start_time} - {s.end_time} | Active: {s.is_active}")

print("\n--- SERVICES ---")
for svc in db.query(Service).all():
    print(f"Service: {svc.name} | Fee: {svc.fee} | Duration: {svc.duration_minutes} mins | Active: {svc.is_active} | ClinicID: {svc.clinic_id}")

db.close()
