"""Run: python -m tests.agent_smoke  (fake AI, throwaway database)"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import genie, agent
from app.main import app

engine = create_engine("sqlite:///./smoke_agent.db")
genie.Base.metadata.drop_all(engine); genie.Base.metadata.create_all(engine)
genie.Session = sessionmaker(bind=engine)
with genie.Session() as db:
    db.add(genie.Restaurant(id="R1", name="T", city="Pune", cuisine="Indian", rating=4, is_open=True, lat=18.5, lng=73.8, price_band="2"))
    db.add(genie.Dish(id="D1", restaurant_id="R1", name="Dosa", veg_type="veg", allergens=[], price=100, prep_minutes=10, jain_friendly=False))
    db.commit()
uid = genie.user_id_for(genie.new_user("veg", [], "Pune", 500))
def call(n, **a): return {"role": "model", "parts": [{"functionCall": {"name": n, "args": a}}]}
def say(t): return {"role": "model", "parts": [{"text": t}]}
def script(*steps):
    it = iter(steps); agent.ask_model = lambda contents, about: next(it)

script(call("add_to_cart", dish_id="D1"), call("place_order", confirmation_id="x"), call("preview_order"), say("ok"))
assert "Trust Receipt" in agent.chat_turn(uid, "order a dosa")["reply"]
script(say("sure")); agent.chat_turn(uid, "wait, what is in it?")
script(say("please preview again"))
assert "placed" not in agent.chat_turn(uid, "yes")["reply"].lower(), "stale yes"
script(call("preview_order"), say("ok")); agent.chat_turn(uid, "preview")
assert agent.chat_turn(uid, "yes")["reply"].startswith("Order placed")
print("AGENT CHECKS PASSED")
