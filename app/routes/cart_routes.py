
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app.database import SessionLocal
from app.models import Cart, CartItem, Dish, Restaurant

router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/add")
def add_to_cart(
    user_id: str,
    dish_id: str,
    quantity: int = 1,
    db: Session = Depends(get_db)
):
    if quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1"
        )

    dish = db.query(Dish).filter(
        Dish.id == dish_id
    ).first()

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == dish.restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is currently closed"
        )

    cart = db.query(Cart).filter(
        Cart.user_id == user_id
    ).first()

    if cart and cart.restaurant_id != dish.restaurant_id:
        raise HTTPException(
            status_code=400,
            detail="Cart already contains items from another restaurant"
        )

    if not cart:
        cart = Cart(
            id=str(uuid4()),
            user_id=user_id,
            restaurant_id=dish.restaurant_id
        )
        db.add(cart)
        db.flush()

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish_id
    ).first()

    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            dish_id=dish_id,
            quantity=quantity
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart)

    return {
        "message": "Dish added to cart successfully",
        "cart_id": cart.id,
        "user_id": user_id,
        "restaurant_id": cart.restaurant_id,
        "dish_id": dish_id,
        "quantity": cart_item.quantity
    }

@router.get("/{user_id}")
def view_cart(
    user_id: str,
    db: Session = Depends(get_db)
):
    cart = db.query(Cart).filter(
        Cart.user_id == user_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    cart_items = []

    subtotal = 0

    for item in cart.items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if dish:
            item_total = dish.price * item.quantity
            subtotal += item_total

            cart_items.append({
                "dish_id": dish.id,
                "dish_name": dish.name,
                "quantity": item.quantity,
                "unit_price": dish.price,
                "item_total": item_total
            })

    return {
        "user_id": user_id,
        "cart_id": cart.id,
        "restaurant_id": cart.restaurant_id,
        "items": cart_items,
        "total_items": sum(
            item["quantity"] for item in cart_items
        ),
        "subtotal": round(subtotal, 2)
    }


@router.put("/update")
def update_cart_quantity(
    user_id: str,
    dish_id: str,
    quantity: int,
    db: Session = Depends(get_db)
):
    if quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1"
        )

    cart = db.query(Cart).filter(
        Cart.user_id == user_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish_id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Dish not found in cart"
        )

    cart_item.quantity = quantity

    db.commit()

    return {
        "message": "Cart quantity updated successfully",
        "user_id": user_id,
        "dish_id": dish_id,
        "updated_quantity": quantity
    }

@router.delete("/remove")
def remove_from_cart(
    user_id: str,
    dish_id: str,
    db: Session = Depends(get_db)
):
    cart = db.query(Cart).filter(
        Cart.user_id == user_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish_id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Dish not found in cart"
        )

    db.delete(cart_item)
    db.commit()

    return {
        "message": "Dish removed from cart successfully",
        "user_id": user_id,
        "dish_id": dish_id
    }
