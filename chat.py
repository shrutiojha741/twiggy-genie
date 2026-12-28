"""Terminal chat. Start the server first, then: python chat.py"""
import httpx
base = "http://127.0.0.1:8000"
profile = {"diet": "veg", "allergens": [], "city": "Bengaluru", "budget": 800}
token = httpx.post(f"{base}/api/eval/token", json=profile).json()["token"]
print("Twiggy Genie ready (type exit to stop)")
while (text := input("\nYou: ").strip()) != "exit":
    r = httpx.post(f"{base}/api/chat", json={"message": text},
                   headers={"Authorization": f"Bearer {token}"}, timeout=180)
    data = r.json()
    if r.is_success: print("Tools:", data["tools"], "\nGenie:", data["reply"])
    else: print("Error:", data.get("detail"))
