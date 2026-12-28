
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4
from datetime import datetime, timedelta, timezone

from app.database import SessionLocal
from app.models import Cart, CartItem, Dish, Order

router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/preview/{user_id}")
def preview_order(
    user_id: str,
    db: Session = Depends(get_db)
):
    cart = db.query(Cart).filter(
        Cart.user_id == user_id
    ).first()

    if not cart or not cart.items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    order_items = []
    subtotal = 0

    for item in cart.items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish:
            raise HTTPException(
                status_code=404,
                detail=f"Dish {item.dish_id} not found"
            )

        item_total = dish.price * item.quantity
        subtotal += item_total

        order_items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": item.quantity,
            "unit_price": dish.price,
            "item_total": item_total
        })

    delivery_fee = 30
    total_amount = subtotal + delivery_fee

    confirmation_id = str(uuid4())
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

    order = Order(
        id=str(uuid4()),
        user_id=user_id,
        restaurant_id=cart.restaurant_id,
        items=order_items,
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        total_amount=total_amount,
        status="PENDING_CONFIRMATION",
        confirmation_id=confirmation_id,
        confirmation_expires_at=expires_at
    )

    db.add(order)
    db.commit()

    return {
        "message": "Order preview generated. Confirmation required.",
        "order_id": order.id,
        "confirmation_id": confirmation_id,
        "expires_at": expires_at.isoformat(),
        "items": order_items,
        "subtotal": round(subtotal, 2),
        "delivery_fee": delivery_fee,
        "total_amount": round(total_amount, 2),
        "status": order.status,
        "requires_confirmation": True
    }

@router.post("/place")
def place_order(confirmation_id: str, db: Session = Depends(get_db)):
    # Find the order using its confirmation ID
    order = (
        db.query(Order)
        .filter(Order.confirmation_id == confirmation_id)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Invalid confirmation ID"
        )

    # Prevent placing the same order twice
    if order.status != "PENDING_CONFIRMATION":
        raise HTTPException(
            status_code=400,
            detail="Order is not awaiting confirmation"
        )

    # Check whether confirmation has expired
    expires_at = order.confirmation_expires_at

    # SQLite may return a timezone-naive datetime
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if datetime.now(timezone.utc) > expires_at:
        raise HTTPException(
            status_code=400,
            detail="Confirmation has expired. Please preview your order again."
        )

    # Confirm the order
    order.status = "PLACED"

    # Clear the user's cart after successful placement
    cart = (
        db.query(Cart)
        .filter(Cart.user_id == order.user_id)
        .first()
    )

    if cart:
        db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).delete()
        db.delete(cart)

    db.commit()
    db.refresh(order)

    return {
        "message": "Order placed successfully!",
        "order_id": order.id,
        "status": order.status,
        "total_amount": order.total_amount
    }
