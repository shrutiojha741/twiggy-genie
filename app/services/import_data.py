
import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Restaurant, Dish


# Locate the dataset folder
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = (
    BASE_DIR
    / "data"
    / "1797832421911-twiggy_genie_v1 (1)"
    / "twiggy_genie_v1"
)


def load_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def import_restaurants(db: Session):
    restaurants_data = load_json("restaurants.json")

    for item in restaurants_data:
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == item["id"]
        ).first()

        if restaurant:
            continue

        db.add(Restaurant(**item))

    db.commit()
    print(f"Imported {len(restaurants_data)} restaurant records.")


def import_dishes(db: Session):
    dishes_data = load_json("dishes.json")

    for item in dishes_data:
        dish = db.query(Dish).filter(
            Dish.id == item["id"]
        ).first()

        if dish:
            continue

        db.add(Dish(**item))

    db.commit()
    print(f"Imported {len(dishes_data)} dish records.")


def main():
    db = SessionLocal()

    try:
        import_restaurants(db)
        import_dishes(db)

        print("Dataset import completed successfully!")

    except Exception as error:
        db.rollback()
        print(f"Import failed: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
