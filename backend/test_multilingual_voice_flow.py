import time
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
BASE = "/api/v1/public"
WIDGET_KEY = "mwk_abcdentaldemo1234567890abcdef"

print("==================================================")
print("  MULTILINGUAL SCRIPT & VOICE FLOW VERIFICATION   ")
print("==================================================")

# 1. Kannada Script Auto-Detection Test
sess_kn = client.post(f"{BASE}/chat/sessions", json={"widget_key": WIDGET_KEY, "language": "kn"}).json()
tok_kn = sess_kn["session_token"]
print(f"[OK] Kannada Session Welcome: {sess_kn['welcome_message']}")
assert "ನಮಸ್ಕಾರ" in sess_kn["welcome_message"] or "ಸುಸ್ವಾಗತ" in sess_kn["welcome_message"]

# User speaks Kannada (transcribed by SpeechRecognition as Kannada unicode) even if client language param was "en"
r_auto_kn = client.post(f"{BASE}/chat/messages", json={
    "session_token": tok_kn,
    "message": "ವೈದ್ಯರು ಯಾರು?",
    "language": "en" # test auto-detection from script!
}).json()
print("\n--- Kannada Auto-Detection Test ---")
print(f"Server detected language: {r_auto_kn.get('language')}")
print(f"Reply: {r_auto_kn.get('reply')[:80]}...")
assert r_auto_kn.get("language") == "kn", f"Expected language 'kn', got {r_auto_kn.get('language')}"
assert "ವೈದ್ಯರು" in r_auto_kn.get("reply") or "ಡಾ." in r_auto_kn.get("reply") or "Dr." in r_auto_kn.get("reply")
print("--> [PASS] Kannada script successfully auto-detected!")

# 2. Complete Kannada Booking Flow
r_hold_kn = client.post(f"{BASE}/chat/messages", json={
    "session_token": tok_kn,
    "message": "09:00 AM ಸ್ಲಾಟ್ ನನಗಾಗಿ ಕಾಯ್ದಿರಿಸಿ",
    "language": "kn"
}).json()
print("\n--- Kannada Hold Slot ---")
print(r_hold_kn.get("reply"))
assert "ಕಾಯ್ದಿರಿಸಲಾಗಿದೆ" in r_hold_kn.get("reply")
assert r_hold_kn.get("data", {}).get("card_type") == "patient_form"
print("--> [PASS] Kannada Slot Hold Card Verified!")

r_phone_kn = client.post(f"{BASE}/chat/messages", json={
    "session_token": tok_kn,
    "message": "ರೋಗಿ: ರಮೇಶ್ ಕುಮಾರ್, ಫೋನ್: +91 98765 43210",
    "language": "kn"
}).json()
print("\n--- Kannada Phone Submission ---")
print(r_phone_kn.get("reply"))
assert "ಪರಿಶೀಲನಾ ಕೋಡ್" in r_phone_kn.get("reply")
assert r_phone_kn.get("data", {}).get("card_type") == "otp_verification"
print("--> [PASS] Kannada OTP Verification Card Verified!")

r_otp_kn = client.post(f"{BASE}/chat/messages", json={
    "session_token": tok_kn,
    "message": "123456",
    "language": "kn"
}).json()
print("\n--- Kannada OTP Verification & Payment Order ---")
print(r_otp_kn.get("reply"))
assert "ಪರಿಶೀಲನೆ ಯಶಸ್ವಿಯಾಗಿದೆ" in r_otp_kn.get("reply") or "ಸಮಾಲೋಚನೆ ಶುಲ್ಕ" in r_otp_kn.get("reply")
assert r_otp_kn.get("data", {}).get("card_type") == "payment"
print("--> [PASS] Kannada Payment Card Verified!")

r_pay_kn = client.post(f"{BASE}/chat/messages", json={
    "session_token": tok_kn,
    "message": "Payment completed successfully via Razorpay (Payment ID: pay_kn_123, Order ID: order_kn_456)",
    "language": "kn"
}).json()
print("\n--- Kannada Confirmation Ticket ---")
print(r_pay_kn.get("reply"))
assert "ದೃಢೀಕರಿಸಲಾಗಿದೆ" in r_pay_kn.get("reply")
assert r_pay_kn.get("data", {}).get("card_type") == "booking_confirmed"
print("--> [PASS] Kannada Grand Booking Ticket Verified!")

# 3. Hindi Script Auto-Detection & Flow Test
sess_hi = client.post(f"{BASE}/chat/sessions", json={"widget_key": WIDGET_KEY, "language": "hi"}).json()
tok_hi = sess_hi["session_token"]
print(f"\n[OK] Hindi Session Welcome: {sess_hi['welcome_message']}")
assert "नमस्ते" in sess_hi["welcome_message"]

r_auto_hi = client.post(f"{BASE}/chat/messages", json={
    "session_token": tok_hi,
    "message": "डॉक्टर कौन हैं?",
    "language": "en" # test auto-detection from script!
}).json()
print("\n--- Hindi Auto-Detection Test ---")
print(f"Server detected language: {r_auto_hi.get('language')}")
print(f"Reply: {r_auto_hi.get('reply')[:80]}...")
assert r_auto_hi.get("language") == "hi", f"Expected language 'hi', got {r_auto_hi.get('language')}"
assert "डॉक्टर" in r_auto_hi.get("reply")
print("--> [PASS] Hindi script successfully auto-detected!")

r_hold_hi = client.post(f"{BASE}/chat/messages", json={
    "session_token": tok_hi,
    "message": "09:00 AM का स्लॉट मेरे लिए सुरक्षित करें",
    "language": "hi"
}).json()
print("\n--- Hindi Hold Slot ---")
print(r_hold_hi.get("reply"))
assert "सुरक्षित" in r_hold_hi.get("reply")
assert r_hold_hi.get("data", {}).get("card_type") == "patient_form"
print("--> [PASS] Hindi Slot Hold Card Verified!")

print("\n==================================================")
print("  ALL MULTILINGUAL TESTS PASSED WITH 100% SUCCESS ")
print("==================================================")
