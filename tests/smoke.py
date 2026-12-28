"""Run: python -m tests.smoke  (uses a throwaway database, not twiggy.db)"""
import asyncio, threading, time, httpx, uvicorn
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from app import genie
from app.main import app

engine = create_engine("sqlite:///./smoke.db", connect_args={"check_same_thread": False})
genie.Base.metadata.drop_all(engine); genie.Base.metadata.create_all(engine)
genie.Session = sessionmaker(bind=engine)
with genie.Session() as db:
    db.add(genie.Restaurant(id="R1", name="Test", city="Pune", cuisine="Indian", rating=4.5, is_open=True, lat=18.5, lng=73.8, price_band="2"))
    for i, veg, al, price in [("D1","veg",[],300), ("D2","nonveg",[],300), ("D3","veg",["peanuts"],100), ("D4","veg",[],2500)]:
        db.add(genie.Dish(id=i, restaurant_id="R1", name=i, veg_type=veg, allergens=al, price=price, prep_minutes=10, jain_friendly=False))
    db.commit()

def blocked(fn, *a):
    try: fn(*a)
    except ValueError: return True
    return False

a = genie.user_id_for(genie.new_user("veg", ["peanut"], "Pune", 5000))
b = genie.user_id_for(genie.new_user("veg", [], "Pune", 500))
assert blocked(genie.add_to_cart, a, "D2"), "diet"
assert blocked(genie.add_to_cart, a, "D3"), "allergen"
genie.add_to_cart(a, "D1")
old = genie.preview_order(a)["confirmation_id"]
p = genie.preview_order(a)
assert blocked(genie.place_order, a, old), "old preview"
assert blocked(genie.place_order, b, p["confirmation_id"]), "cross user"
genie.add_to_cart(a, "D1", 2)
assert blocked(genie.place_order, a, p["confirmation_id"]), "changed cart"
p = genie.preview_order(a)
o = genie.place_order(a, p["confirmation_id"])
assert blocked(genie.place_order, a, p["confirmation_id"]), "replay"
assert blocked(genie.track_order, b, o["order_id"]), "isolation"
assert genie.cancel_order(a, o["order_id"])["status"] == "CANCELLED"
genie.add_to_cart(a, "D4")
first = genie.place_order(a, genie.preview_order(a)["confirmation_id"])
assert first["status"] == "NEEDS_SECOND_CONFIRMATION"
assert genie.place_order(a, first["confirmation_id"])["status"] == "PLACED"
genie.add_to_cart(b, "D4")
assert blocked(genie.preview_order, b), "budget"
token = genie.new_user("veg", [], "Pune", 500)
assert genie.words('["gluten", "tree_nut"]') & genie.words(["nuts"]), "stored string + alias"
assert blocked(genie.new_user, "veg", ["mustard"], "Pune", 500), "unknown allergen"

server = uvicorn.Server(uvicorn.Config(app, port=8765, log_level="error"))
threading.Thread(target=server.run, daemon=True).start()
while not server.started: time.sleep(0.1)

async def mcp_check():
    url = "http://127.0.0.1:8765/mcp"
    assert httpx.post(url, json={}).status_code == 401
    async with streamablehttp_client(url, headers={"Authorization": f"Bearer {token}"}) as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            print([t.name for t in (await s.list_tools()).tools])
            res = await s.call_tool("add_to_cart", {"dish_id": "D1"})
            assert not res.isError, res.content
            assert (await s.call_tool("add_to_cart", {"dish_id": "D2"})).isError

asyncio.run(mcp_check()); server.should_exit = True
print("ALL CHECKS PASSED")
