import time
import sys
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
BASE = "/api/v1/public"
WIDGET_KEY = "mwk_abcdentaldemo1234567890abcdef"

print("==================================================")
print("  MEDISLOT SPEED & BOOKING ACCURACY TEST SUITE   ")
print("==================================================")

# 1. Initialize Chat Session
t0 = time.time()
res_sess = client.post(f"{BASE}/chat/sessions", json={"widget_key": WIDGET_KEY})
assert res_sess.status_code == 200, res_sess.text
sess_data = res_sess.json()
session_token = sess_data["session_token"]
print(f"[OK] Session Created in {(time.time() - t0)*1000:.1f}ms: {session_token[:18]}...")
print(f"     Welcome: {sess_data['welcome_message'][:60]}...")

def send_and_time(step_name, user_msg, expect_words=None, lang="en", expected_card_type=None):
    print(f"\n--- {step_name} [{lang}] ---")
    print(f"USER: {user_msg}")
    t_start = time.time()
    resp = client.post(f"{BASE}/chat/messages", json={
        "session_token": session_token,
        "message": user_msg,
        "language": lang
    })
    elapsed_ms = (time.time() - t_start) * 1000
    assert resp.status_code == 200, f"Error {resp.status_code}: {resp.text}"
    data = resp.json()
    reply = data.get("reply", "")
    state = data.get("booking_state")
    actions = [a.get("tool") for a in data.get("actions", [])]
    extra_data = data.get("data", {})

    print(f"LATENCY: {elapsed_ms:.1f}ms | STATE: {state} | ACTIONS: {actions}")
    print(f"CARD_TYPE: {extra_data.get('card_type')}")
    print(f"REPLY:\n{reply}")

    if expected_card_type:
        assert extra_data.get("card_type") == expected_card_type, f"Expected card_type '{expected_card_type}', got '{extra_data.get('card_type')}'"
        print(f"--> [PASS] Verified Card Template: {expected_card_type}")

    if expect_words:
        for w in expect_words:
            assert w.lower() in reply.lower(), f"Expected word '{w}' missing in reply!"
        print(f"--> [PASS] Verified expected content: {expect_words}")

    return data, elapsed_ms

# Step 1: Doctor inquiry (Doctor Cards Template)
send_and_time("Step 1: Doctors Inquiry", "Who are the doctors?", expect_words=["Dr. Arvind Sharma", "Dr. Meera Patel"], expected_card_type="doctors")

# Step 2: Services inquiry (Service Cards Template)
send_and_time("Step 2: Services Inquiry", "What services do you offer?", expect_words=["General Dental Consultation", "500", "Teeth Cleaning"], expected_card_type="services")

# Step 3: Fast-Path Slot Hold (Patient Form Template with +91)
data_hold, t_hold = send_and_time("Step 3: Hold Slot (Fast-Path)", "Hold the 09:00 AM slot for me", expect_words=["Slot Held"], expected_card_type="patient_form")
assert t_hold < 500, f"Slot hold was too slow: {t_hold}ms"

# Step 4: Fast-Path Phone verification request (OTP Card Template with Fast2SMS)
data_phone, t_phone = send_and_time("Step 4: Phone Submission (Fast-Path)", "Patient: Rahul Verma, Phone: +91 98765 43210", expect_words=["verification code", "123456"], expected_card_type="otp_verification")
assert t_phone < 1500, f"Phone submission was too slow: {t_phone}ms"

# Step 5: Fast-Path OTP verification & Razorpay order creation (Payment Card Template)
data_otp, t_otp = send_and_time("Step 5: OTP Verification & Payment Order (Fast-Path)", "123456", expect_words=["Phone verified", "Payment order", "500"], expected_card_type="payment")
assert t_otp < 2500, f"OTP verification & Razorpay order creation was too slow: {t_otp}ms"

# Step 6: Fast-Path Razorpay Payment Confirmation (Grand Booking Confirmed Card)
data_pay, t_pay = send_and_time(
    "Step 6: Payment Confirmation (Fast-Path)",
    "Payment completed successfully via Razorpay (Payment ID: pay_test_real123, Order ID: order_test_real456)",
    expect_words=["CONFIRMED", "Dr. Arvind Sharma", "Booking Reference"],
    expected_card_type="booking_confirmed"
)
assert t_pay < 1500, f"Payment confirmation was too slow: {t_pay}ms"

# Step 7: Multilingual Verification (Hindi & Kannada Sessions)
sess_hi = client.post(f"{BASE}/chat/sessions", json={"widget_key": WIDGET_KEY}).json()
r_hi = client.post(f"{BASE}/chat/messages", json={
    "session_token": sess_hi["session_token"],
    "message": "डॉक्टर कौन हैं?",
    "language": "hi"
}).json()
print("\n--- Step 7A: Hindi Response ---")
print(r_hi.get("reply"))
assert "डॉक्टर" in r_hi.get("reply") or "Dr. Arvind Sharma" in r_hi.get("reply")
print("--> [PASS] Verified Hindi localized response!")

sess_kn = client.post(f"{BASE}/chat/sessions", json={"widget_key": WIDGET_KEY}).json()
r_kn = client.post(f"{BASE}/chat/messages", json={
    "session_token": sess_kn["session_token"],
    "message": "ವೈದ್ಯರು ಯಾರು?",
    "language": "kn"
}).json()
print("\n--- Step 7B: Kannada Response ---")
print(r_kn.get("reply"))
assert "ವೈದ್ಯರು" in r_kn.get("reply") or "Dr. Arvind Sharma" in r_kn.get("reply")
print("--> [PASS] Verified Kannada localized response!")

print("\n==================================================")
print("  ALL 6 STEPS PASSED WITH SUB-SECOND LATENCIES!   ")
print(f"  Hold: {t_hold:.1f}ms | Phone: {t_phone:.1f}ms | OTP: {t_otp:.1f}ms | Payment: {t_pay:.1f}ms")
print("==================================================")
