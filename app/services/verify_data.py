
from app.database import SessionLocal
from app.models import Restaurant, Dish


def verify_database():
    db = SessionLocal()

    try:
        restaurant_count = db.query(Restaurant).count()
        dish_count = db.query(Dish).count()

        print("\n===== TWIGGY GENIE DATABASE VERIFICATION =====")

        print(f"Total Restaurants: {restaurant_count}")
        print(f"Total Dishes: {dish_count}")

        print("\n===== SAMPLE RESTAURANT =====")

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == "R001"
        ).first()

        if restaurant:
            print(f"ID: {restaurant.id}")
            print(f"Name: {restaurant.name}")
            print(f"City: {restaurant.city}")
            print(f"Cuisine: {restaurant.cuisine}")

        print("\n===== SAMPLE DISH =====")

        dish = db.query(Dish).filter(
            Dish.id == "D0001"
        ).first()

        if dish:
            print(f"ID: {dish.id}")
            print(f"Name: {dish.name}")
            print(f"Restaurant ID: {dish.restaurant_id}")
            print(f"Price: Rs. {dish.price}")
            print(f"Vegetarian Type: {dish.veg_type}")

        print("\n===== VERIFICATION STATUS =====")

        if restaurant_count == 120 and dish_count == 3000:
            print("SUCCESS: All dataset records verified!")
        else:
            print("WARNING: Dataset record counts do not match.")

    finally:
        db.close()


if __name__ == "__main__":
    verify_database()
