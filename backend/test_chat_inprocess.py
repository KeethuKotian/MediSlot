from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
BASE = "/api/v1/public"
WIDGET_KEY = "mwk_abcdentaldemo1234567890abcdef"

print("--- STEP 1: Create Session ---")
r = client.post(f"{BASE}/chat/sessions", json={"widget_key": WIDGET_KEY})
assert r.status_code == 200, r.text
data = r.json()
session_token = data["session_token"]
print(f"Session token: {session_token[:16]}...")
print(f"Welcome message:\n{data['welcome_message']}")

def send(msg):
    print(f"\n==========================================")
    print(f"USER: {msg}")
    res = client.post(f"{BASE}/chat/messages", json={
        "session_token": session_token,
        "message": msg
    }).json()
    print(f"ASSISTANT [{res.get('booking_state')}]:")
    print(res.get("reply"))
    actions = [a.get("tool") for a in res.get("actions", [])]
    print(f"ACTIONS: {actions}")
    return res

r1 = send("What services do you offer?")
r2 = send("Book a dental checkup next Monday morning")
r3 = send("Hold the 09:00 AM slot for me")
r4 = send("+91 98765 43210")
r5 = send("123456")
r6 = send("I have completed the payment. Please confirm my appointment.")
print("\n--- ALL SEQUENCE STEPS COMPLETED! ---")
