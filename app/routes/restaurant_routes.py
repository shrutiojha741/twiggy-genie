
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import SessionLocal
from app.models import Restaurant

router = APIRouter(
    prefix="/api/restaurants",
    tags=["Restaurants"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/search")
def search_restaurants(
    city: str,
    cuisine: Optional[str] = None,
    min_rating: Optional[float] = Query(default=None, ge=0, le=5),
    is_open: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Restaurant)

    query = query.filter(
        Restaurant.city.ilike(city)
    )

    if cuisine:
        query = query.filter(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    if min_rating is not None:
        query = query.filter(
            Restaurant.rating >= min_rating
        )

    if is_open is not None:
        query = query.filter(
            Restaurant.is_open == is_open
        )

    restaurants = query.all()

    return {
        "total": len(restaurants),
        "restaurants": [
            {
                "id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "cuisine": restaurant.cuisine,
                "rating": restaurant.rating,
                "is_open": restaurant.is_open,
                "price_band": restaurant.price_band
            }
            for restaurant in restaurants
        ]
    }
