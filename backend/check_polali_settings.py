import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.clinic import Clinic, ClinicSettings
from app.models.doctor import Doctor, DoctorSchedule, DoctorService
from app.models.service import Service

db = SessionLocal()
polali_id = "622e5ad7-b61a-4a72-ba79-ce57e4bf8714"

print("--- CLINIC SETTINGS ---")
cs = db.query(ClinicSettings).filter(ClinicSettings.clinic_id == polali_id).first()
if cs:
    for col in cs.__table__.columns:
        print(f"  {col.name}: {getattr(cs, col.name)}")

print("\n--- DOCTORS ---")
for d in db.query(Doctor).filter(Doctor.clinic_id == polali_id).all():
    print(f"Doctor: {d.full_name} ({d.id})")
    for s in db.query(DoctorSchedule).filter(DoctorSchedule.doctor_id == d.id).all():
        print(f"   Schedule: Day {s.day_of_week} | {s.start_time} - {s.end_time}")

print("\n--- SERVICES ---")
for s in db.query(Service).filter(Service.clinic_id == polali_id).all():
    print(f"Service: {s.name} ({s.id}) | Duration: {s.duration_minutes}m | Fee: {s.fee}")

db.close()
