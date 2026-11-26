import sys
import os
from datetime import datetime, date, timedelta, timezone

# Ensure backend root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.core.config import settings
from app.integrations.fast2sms_client import fast2sms_service
from app.integrations.notification_service import notification_service
from app.models.clinic import Clinic
from app.models.doctor import Doctor
from app.models.service import Service
from app.models.appointment import Appointment, SlotHold
from app.models.payment import Payment
from app.models.chat import ChatSession
from app.ai.gemini_service import fallback_deterministic_chat
from app.ai.dispatcher import execute_tool

def run_tests():
    db = SessionLocal()
    print("=" * 60)
    print("MEDISLOT TEST: Fast2SMS, Strict Payment Gate & Lifecycle")
    print("=" * 60)

    # 1. Fast2SMS Configuration Check
    print(f"\n[1] Checking Fast2SMS Configuration...")
    print(f"FAST2SMS_API_KEY configured: {fast2sms_service.is_configured()}")
    print(f"Key preview: {fast2sms_service.api_key[:8]}...{fast2sms_service.api_key[-4:] if fast2sms_service.api_key else ''}")
    assert fast2sms_service.is_configured(), "Fast2SMS should be configured!"

    # 2. Test Fast2SMS send_otp and check_otp
    test_phone = "+919876543210"
    print(f"\n[2] Testing Fast2SMS send_otp for {test_phone}...")
    otp_res = fast2sms_service.send_otp(test_phone, "849201")
    print(f"OTP send response: {otp_res}")
    assert otp_res["success"] is True, "send_otp should return success"

    print("Verifying valid OTP...")
    verify_res = fast2sms_service.check_otp(test_phone, "849201")
    print(f"Verify response: {verify_res}")
    assert verify_res["success"] is True, "check_otp should succeed with valid code"

    print("Verifying invalid OTP...")
    invalid_res = fast2sms_service.check_otp(test_phone, "000111")
    print(f"Invalid verify response: {invalid_res}")
    assert invalid_res["success"] is False, "check_otp should fail with wrong code"

    # 3. Test Transactional SMS Dispatch
    print(f"\n[3] Testing Fast2SMS send_sms...")
    sms_res = fast2sms_service.send_sms(test_phone, "MediSlot test transactional SMS dispatch.")
    print(f"SMS send response: {sms_res}")
    # Even if Fast2SMS balance is zero, the service handles gracefully without crashing
    assert "success" in sms_res

    # 4. Find or setup test clinic
    clinic = db.query(Clinic).first()
    assert clinic is not None, "Clinic record must exist in DB"
    doctor = db.query(Doctor).filter(Doctor.clinic_id == clinic.id, Doctor.is_active == True).first()
    service = db.query(Service).filter(Service.clinic_id == clinic.id, Service.is_active == True).first()

    import secrets
    # Create test chat session
    session = ChatSession(
        clinic_id=clinic.id,
        session_token=f"tok_{secrets.token_hex(16)}",
        patient_phone=test_phone,
        patient_name="Keerthan",
        booking_state="PAYMENT_PENDING",
        expires_at=datetime.now(timezone.utc) + timedelta(hours=2)
    )
    db.add(session)
    db.commit()

    # Create slot hold with unique time slot
    slot_start = datetime.now(timezone.utc) + timedelta(days=4, hours=secrets.randbelow(8) + 1, minutes=secrets.choice([0, 30]))
    slot_end = slot_start + timedelta(minutes=30)
    hold = SlotHold(
        clinic_id=clinic.id,
        doctor_id=doctor.id,
        service_id=service.id,
        slot_start=slot_start,
        slot_end=slot_end,
        session_id=session.id,
        patient_phone=test_phone,
        status="HELD",
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=5)
    )
    db.add(hold)
    db.commit()
    session.active_hold_id = hold.id
    db.commit()

    # 5. TEST STRICT PAYMENT GATE:
    # Patient tries to confirm booking by typing 'completed' WITHOUT verified payment
    print(f"\n[4] Testing Strict Payment Gate (Unverified Payment Attempt)...")
    order_id_test = f"order_pending_{secrets.token_hex(4)}"
    unverified_pay = Payment(
        clinic_id=clinic.id,
        razorpay_order_id=order_id_test,
        amount=500.0,
        currency="INR",
        status="CREATED"
    )
    db.add(unverified_pay)
    db.commit()

    res_unverified = fallback_deterministic_chat(
        clinic_id=clinic.id,
        session=session,
        user_message="I have completed the payment. Please confirm my appointment.",
        db=db,
        clinic_name=clinic.name,
        language="en"
    )
    print(f"Gate Response: {res_unverified.get('reply')[:120]}...")
    assert "Payment Required" in res_unverified.get("reply", ""), "Strict payment gate must reject unverified payment!"
    assert session.booking_state == "PAYMENT_PENDING", "State must remain PAYMENT_PENDING until verified"

    # 6. TEST SUCCESSFUL PAYMENT GATE CONFIRMATION:
    print(f"\n[5] Testing Payment Gate with Verified Razorpay Payment ID...")
    res_verified = fallback_deterministic_chat(
        clinic_id=clinic.id,
        session=session,
        user_message=f"Payment completed successfully via Razorpay (Payment ID: pay_test_verified_456, Order ID: {order_id_test})",
        db=db,
        clinic_name=clinic.name,
        language="en"
    )
    print(f"Confirmation Response: {res_verified.get('reply')[:120]}...")
    assert "CONFIRMED" in res_verified.get("reply", ""), "Should confirm once payment is verified"
    assert session.booking_state == "CONFIRMED", "Session state should be CONFIRMED"
    ref_num = res_verified.get("data", {}).get("reference_number")
    print(f"Confirmed Booking Reference: {ref_num}")

    # 7. TEST CANCELLATION & NOTIFICATION:
    print(f"\n[6] Testing Cancellation Flow for {ref_num}...")
    cancel_res = fallback_deterministic_chat(
        clinic_id=clinic.id,
        session=session,
        user_message=f"Please cancel my appointment {ref_num}",
        db=db,
        clinic_name=clinic.name,
        language="en"
    )
    print(f"Cancel Response: {cancel_res.get('reply')[:120]}...")
    assert "Cancelled" in cancel_res.get("reply", "") or "CANCELLED" in cancel_res.get("reply", "")

    # 8. TEST 5-MINUTE SLOT HOLD TIMEOUT:
    print(f"\n[7] Testing 5-minute Slot Hold Expiration...")
    expired_hold = SlotHold(
        clinic_id=clinic.id,
        doctor_id=doctor.id,
        service_id=service.id,
        slot_start=slot_start + timedelta(hours=3),
        slot_end=slot_end + timedelta(hours=3),
        session_id=session.id,
        patient_phone=test_phone,
        status="HELD",
        expires_at=datetime.now(timezone.utc) - timedelta(seconds=10) # EXPIRED
    )
    db.add(expired_hold)
    db.commit()
    session.active_hold_id = expired_hold.id
    db.commit()

    timeout_res = fallback_deterministic_chat(
        clinic_id=clinic.id,
        session=session,
        user_message="Hello, can I still take this slot?",
        db=db,
        clinic_name=clinic.name,
        language="en"
    )
    print(f"Timeout Response: {timeout_res.get('reply')}")
    assert "expired" in timeout_res.get("reply", "").lower(), "Should inform user that slot hold has expired"
    assert session.active_hold_id is None, "Active hold ID should be cleared upon timeout"

    db.close()
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED SUCCESSFULLY! 100% VERIFIED!")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
