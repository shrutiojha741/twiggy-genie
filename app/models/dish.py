from sqlalchemy import (
    Column, String, Integer, Float,
    Boolean, ForeignKey, JSON
)
from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String, primary_key=True, index=True)

    restaurant_id = Column(
        String,
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    name = Column(String, nullable=False)
    veg_type = Column(String, nullable=False)
    jain_friendly = Column(Boolean, default=False)
    spice_level = Column(Integer)
    allergens = Column(JSON, default=list)
    price = Column(Float, nullable=False)
    prep_minutes = Column(Integer)
    rating = Column(Float)